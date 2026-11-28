"""Controlled specialist agents for approved academic documents."""
from medluna.document_parser import extract_document_text
from medluna.classifier import classify_document_with_metadata
from medluna.extractor import extract_fields
from medluna.validator import review_fields
from medluna.rag import answer
from medluna.pipeline import evidence_answer

def intake(data, filename, approved):
    if not approved:
        raise ValueError("approval_required")
    if not isinstance(data, bytes) or not data or len(data)>20*1024*1024:
        raise ValueError("invalid_size")
    if not filename.lower().endswith((".pdf",".png",".jpg",".jpeg",".tif",".tiff",".webp")):
        raise ValueError("unsupported_format")
    return True

class Orchestrator:
    """Fixed allowlisted tools, no arbitrary commands or document-directed actions."""
    def __init__(self, *, parser=extract_document_text, classifier=classify_document_with_metadata,
                 extractor=extract_fields, validator=review_fields):
        self._tools={"intake":intake,"ocr":parser,"classification":classifier,
                     "extraction":extractor,"validation":validator}
    def run(self,data,filename,*,approved=False,question=None,encoder=None,generator=None):
        trace=[]
        output={"status":"needs_human_review","review_required":True,"trace":trace,
                "notice":"Academic prototype; not for patient care."}
        def invoke(name,*args):
            try:
                value=self._tools[name](*args)
                trace.append({"agent":name,"status":"completed"})
                return value
            except Exception as exc:
                trace.append({"agent":name,"status":"failed","error_type":type(exc).__name__})
                raise
        try:
            invoke("intake",data,filename,approved)
            parsed=invoke("ocr",data,filename)
            if not parsed.text.strip():
                output["status"]="extraction_failed"
                return output
            output["quality"]=[p.quality for p in parsed.pages]
            output["warnings"]=parsed.warnings
            output["classification"]=invoke("classification",parsed.text)
            output["fields"]=invoke("extraction",parsed.text)
            output["review_flags"]=invoke("validation",output["fields"])
            if question:
                try:
                    output["qa"]=answer(parsed.text,question,approved=True,encoder=encoder,generator=generator) if encoder is not None else evidence_answer(parsed.text,question)
                    trace.append({"agent":"retrieval","status":output["qa"]["status"]})
                except Exception as exc:
                    trace.append({"agent":"retrieval","status":"failed","error_type":type(exc).__name__})
            trace.append({"agent":"review","status":"human_review_required"})
            return output
        except Exception:
            output["status"]="processing_failed"
            return output
