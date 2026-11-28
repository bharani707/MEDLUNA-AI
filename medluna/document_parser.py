from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
import fitz
from PIL import Image
import pytesseract

@dataclass
class ExtractionResult:
    text: str
    warnings: list[str] = field(default_factory=list)

def extract_document_text(data: bytes, filename: str) -> ExtractionResult:
    suffix = Path(filename).suffix.lower()
    warnings: list[str] = []
    chunks: list[str] = []
    if suffix == ".pdf":
        try:
            doc = fitz.open(stream=data, filetype="pdf")
            for page_number, page in enumerate(doc, start=1):
                page_text = page.get_text("text").strip()
                if page_text:
                    chunks.append(page_text)
                else:
                    try:
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                        image = Image.open(BytesIO(pix.tobytes("png")))
                        chunks.append(pytesseract.image_to_string(image))
                    except Exception as exc:
                        warnings.append(f"Page {page_number}: OCR unavailable or failed ({type(exc).__name__}).")
            doc.close()
        except Exception as exc:
            return ExtractionResult("", [f"Could not read PDF: {type(exc).__name__}: {exc}"])
    elif suffix in {".png", ".jpg", ".jpeg"}:
        try:
            chunks.append(pytesseract.image_to_string(Image.open(BytesIO(data))))
        except Exception as exc:
            warnings.append(f"Image OCR failed. Check Tesseract installation ({type(exc).__name__}).")
    else:
        warnings.append("Unsupported file type.")
    text = "\n".join(part.strip() for part in chunks if part and part.strip())
    if not text.strip():
        warnings.append("No text was extracted. The file may be scanned, low quality, or unsupported.")
    return ExtractionResult(text, warnings)
