"""Safe, page-aware text extraction for PDFs and raster images."""
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

import pymupdf as fitz
from PIL import Image, UnidentifiedImageError
import pytesseract
from medluna.document_quality import assess_page

@dataclass
class PageText:
    page_number: int
    text: str
    method: str
    blocks: list[dict] = field(default_factory=list)

    @property
    def quality(self) -> dict:
        return assess_page(self.text, self.method)

@dataclass
class ExtractionResult:
    text: str
    pages: list[PageText] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    @property
    def page_count(self) -> int:
        return len(self.pages)
    @property
    def ocr_pages(self) -> int:
        return sum(page.method == "ocr" for page in self.pages)

def _ocr(image: Image.Image, language: str) -> str:
    return pytesseract.image_to_string(image, lang=language, config="--psm 3", timeout=15)

def extract_document_text(data: bytes, filename: str, ocr_language: str = "eng") -> ExtractionResult:
    suffix = Path(filename).suffix.lower()
    pages: list[PageText] = []
    warnings: list[str] = []
    if not data:
        return ExtractionResult("", warnings=["The uploaded file is empty."])
    if suffix == ".pdf":
        try:
            with fitz.open(stream=data, filetype="pdf") as doc:
                if doc.is_encrypted:
                    return ExtractionResult("", warnings=["Encrypted PDFs are not supported."])
                if len(doc) > 80:
                    return ExtractionResult("", warnings=["PDF exceeds the 80-page prototype limit."])
                for number, page in enumerate(doc, start=1):
                    text = page.get_text("text", sort=True).strip()
                    blocks = [{"bbox": list(b[:4]), "text": b[4].strip()} for b in page.get_text("blocks", sort=True) if b[6] == 0 and b[4].strip()]
                    method = "embedded text"
                    if not text:
                        try:
                            if page.rect.width * page.rect.height * 4 > 16000000 or max(page.rect.width,page.rect.height)>8000:
                                raise ValueError("render limit")
                            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                            image = Image.open(BytesIO(pix.tobytes("png"))).convert("RGB")
                            text = _ocr(image, ocr_language).strip()
                            method = "ocr"
                        except pytesseract.TesseractNotFoundError:
                            warnings.append(f"Page {number}: Tesseract is not installed; scanned page was skipped.")
                            method = "unavailable"
                        except Exception as exc:
                            warnings.append(f"Page {number}: OCR failed ({type(exc).__name__}).")
                            method = "failed"
                    pages.append(PageText(number, text, method, blocks if method == "embedded text" else []))
        except Exception as exc:
            return ExtractionResult("", warnings=[f"PDF could not be opened ({type(exc).__name__})"])
    elif suffix in {".png", ".jpg", ".jpeg"}:
        try:
            with Image.open(BytesIO(data)) as source:
                if source.width*source.height>16000000 or max(source.size)>16000:
                    return ExtractionResult("",warnings=["Image exceeds pixel limit."])
                image=source.convert("RGB")
            try:
                text = _ocr(image, ocr_language).strip()
                pages.append(PageText(1, text, "ocr"))
            except pytesseract.TesseractNotFoundError:
                warnings.append("Tesseract is not installed. Install the OCR engine to read image uploads.")
        except (UnidentifiedImageError, OSError):
            warnings.append("The uploaded image could not be decoded.")
        except Exception as exc:
            warnings.append(f"Image OCR failed ({type(exc).__name__}).")
    else:
        warnings.append("Unsupported file type. Upload PDF, PNG, JPG, or JPEG.")
    combined = "\n\n".join(f"[Page {p.page_number}]\n{p.text}" for p in pages if p.text)
    if not combined.strip():
        warnings.append("No readable text was extracted. The file may be scanned, handwritten, blurred, or unsupported.")
    return ExtractionResult(combined, pages, warnings)


def extract_pdf_tables(data: bytes) -> tuple[list[dict], list[str]]:
    """Best-effort extraction of digitally encoded PDF tables.

    Scanned-image table reconstruction is outside this prototype's current scope.
    """
    tables: list[dict] = []
    warnings: list[str] = []
    try:
        with fitz.open(stream=data, filetype="pdf") as doc:
            for page_number, page in enumerate(doc, start=1):
                if not hasattr(page, "find_tables"):
                    warnings.append("Installed PyMuPDF does not support digital table detection.")
                    break
                try:
                    finder = page.find_tables()
                    for table_number, table in enumerate(finder.tables, start=1):
                        rows = table.extract()
                        cleaned = [[(cell or "").strip() for cell in row] for row in rows if row]
                        if cleaned:
                            tables.append({"page": page_number, "table": table_number, "rows": cleaned})
                except Exception as exc:
                    warnings.append(f"Page {page_number}: table detection failed ({type(exc).__name__}).")
    except Exception as exc:
        warnings.append(f"Could not inspect PDF tables ({type(exc).__name__}).")
    return tables, warnings
