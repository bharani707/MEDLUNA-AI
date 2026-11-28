"""Controlled specialist agents for approved academic documents."""
from medluna.document_parser import extract_document_text
from medluna.classifier import classify_document_with_metadata
from medluna.extractor import extract_fields
from medluna.validator import review_fields
from medluna.rag import answer
from medluna.pipeline import evidence_answer
from medluna.security import redact, suspicious_instruction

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
    def run(self,data,filename,*,approved=False,question=None,encoder=None,generator=None,planner=None,interoperability=False,claims=False,privacy=False):
        trace=[]
        output={"status":"needs_human_review","review_required":True,"trace":trace,
                "notice":"Academic prototype; not for patient care."}
        def invoke(name,*args):
            for attempt in range(1,3):
                try:
                    value=self._tools[name](*args)
                    trace.append({"agent":name,"status":"completed","attempt":attempt})
                    return value
                except Exception as exc:
                    retry = name=="ocr" and isinstance(exc, TimeoutError) and attempt==1
                    trace.append({"agent":name,"status":"retry" if retry else "failed","error_type":type(exc).__name__,"attempt":attempt})
                    if not retry: raise
        try:
            invoke("intake",data,filename,approved)
            parsed=invoke("ocr",data,filename)
            if not parsed.text.strip():
                output["status"]="extraction_failed"
                return output
            text=redact(parsed.text) if privacy else parsed.text
            if suspicious_instruction(text) or (question and suspicious_instruction(question)):
                question=None
                trace.append({"agent":"security","status":"question_answering_blocked"})
            from medluna.extractor import extract_sections
            from medluna.document_parser import extract_pdf_tables
            output["source_text"]=text
            output["sections"]=extract_sections(text)
            if filename.lower().endswith(".pdf"):
                tables, table_warnings=extract_pdf_tables(data)
                # Redact complete rows to retain context for labelled identifiers.
                # Table cells cannot be reliably de-identified individually.
                output["pdf_tables"]=[{"page":t["page"],"table":t["table"],"rows":[redact(" | ".join(row)) if privacy else " | ".join(row) for row in t["rows"]]} for t in tables]
                output["table_warnings"]=table_warnings
            output["quality"]=[p.quality for p in parsed.pages]
            output["warnings"]=parsed.warnings
            output["classification"]=invoke("classification",text)
            output["fields"]=invoke("extraction",text)
            output["review_flags"]=invoke("validation",output["fields"])
            if question:
                try:
                    route="semantic" if encoder is not None else "lexical"
                    if planner is not None and encoder is not None:
                        try:
                            choice=planner("Choose lexical or semantic retrieval. Question: "+question[:500]).strip().lower()
                            if choice in {"lexical","semantic"}: route=choice
                            trace.append({"agent":"planner","status":"completed","route":route})
                        except Exception:
                            trace.append({"agent":"planner","status":"fallback","route":route})
                    output["qa"]=answer(text,question,approved=True,encoder=encoder,generator=generator) if route=="semantic" else evidence_answer(text,question)
                    trace.append({"agent":"retrieval","status":output["qa"]["status"]})
                except Exception as exc:
                    trace.append({"agent":"retrieval","status":"failed","error_type":type(exc).__name__})
            if interoperability:
                from medluna.interoperability import interoperability_report
                output["interoperability"]=interoperability_report(text,approved=True)
                trace.append({"agent":"interoperability","status":"completed"})
            if claims:
                from medluna.rcm import document_claim
                output["claims"]=document_claim(text,approved=True)
                trace.append({"agent":"claims","status":"completed"})
            trace.append({"agent":"review","status":"human_review_required"})
            return output
        except Exception:
            output["status"]="processing_failed"
            return output
