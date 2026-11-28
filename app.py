"""Local, human-review-first MEDLUNA workspace."""
import os
import json
import httpx
from medluna.ui_review import evidence_rows, highlight_source
from medluna.document_quality import compare_labs
from io import BytesIO
import pymupdf
from PIL import Image
import streamlit as st

st.set_page_config(page_title="MEDLUNA AI", page_icon="✚", layout="wide")
st.markdown("""<style>
[data-testid="stAppViewContainer"] .block-container {max-width: 1200px; padding-top: 2rem;}
[data-testid="stMetric"] {border: 1px solid #94a3b855; border-radius: 12px; padding: 16px;}
</style>""", unsafe_allow_html=True)
BASE=os.getenv("MEDLUNA_API_URL","http://127.0.0.1:8000").rstrip("/")
for key,default in {"token":"","result":None,"upload_epoch":0,"previous":None,"preview":None}.items():
    if key not in st.session_state: st.session_state[key]=default

def request(method,path,**kwargs):
    headers={"Authorization":"Bearer "+st.session_state.token} if st.session_state.token else {"X-API-Key":os.getenv("MEDLUNA_API_KEY","")}
    try:
        with httpx.Client(base_url=BASE,timeout=120,follow_redirects=False,trust_env=False) as client:
            response=client.request(method,path,headers=headers,**kwargs)
        if response.is_success: return response.json()
        st.error({401:"Authentication required or expired.",403:"Access denied.",413:"Document exceeds the size limit.",422:"Document could not be processed.",429:"Service busy or rate limited. Try later."}.get(response.status_code,"Request unsuccessful. Check input and service configuration."))
    except (httpx.HTTPError,ValueError):
        st.error("Backend unavailable or returned an invalid response.")
    return None

with st.sidebar:
    st.title("MEDLUNA AI")
    st.caption("DOCUMENT INTELLIGENCE / RESEARCH")
    page=st.radio("Workspace",["Overview","Analyze document","Document history","Privacy & access"])
    if st.button("Clear session / sign out"):
        st.session_state.previous=None
        st.session_state.preview=None
        st.session_state.token=""
        st.session_state.result=None
        st.session_state.upload_epoch+=1
        st.rerun()
    st.caption("Local academic prototype")
st.warning("Synthetic or approved de-identified documents only. Not for diagnosis, treatment, triage or patient care.")
if page=="Overview":
    st.title("Medical document intelligence")
    st.write("Turn approved documents into structured, traceable research data.")
    cols=st.columns(3)
    for col,label,value in zip(cols,["Document intake","Evidence","Human review"],["PDF / Image","Page & line","Required"]):
        col.metric(label,value)
    if st.button("Check backend connection"):
        if request("GET","/health"): st.success("Backend reachable")
    st.info("Open Analyze document to begin. Results remain in the active session; history stores metadata only.")
elif page=="Privacy & access":
    st.title("Privacy & access")
    st.write("Use a local API key configured by the operator, or sign in to a JWT-enabled backend.")
    with st.form("login",clear_on_submit=True):
        username=st.text_input("Username")
        password=st.text_input("Password",type="password")
        if st.form_submit_button("Sign in"):
            result=request("POST","/v1/auth/login",data={"username":username,"password":password})
            if result and result.get("access_token"):
                st.session_state.previous=None
                st.session_state.preview=None
                st.session_state.token=result["access_token"]
                st.session_state.result=None
                st.session_state.upload_epoch+=1
                st.success("Signed in")
    st.caption("Redaction is heuristic, not guaranteed de-identification. Do not upload identifiable records.")
elif page=="Document history":
    st.title("Document history")
    if st.button("Load metadata"):
        rows=request("GET","/v1/documents")
        if rows is not None:
            st.dataframe(rows,hide_index=True)
    st.caption("Original documents and extraction results are not retrievable from metadata history.")
else:
    st.title("Analyze document")
    upload=st.file_uploader("Approved document",type=["pdf","png","jpg","jpeg"],key="upload_"+str(st.session_state.upload_epoch))
    if upload is not None:
        st.caption("Ready to analyze: "+upload.name)
    with st.form("intake"):
        approved=st.checkbox("I confirm this is synthetic or approved de-identified data.")
        question=st.text_input("Optional evidence question",max_chars=500)
        c1,c2=st.columns(2)
        interoperability=c1.checkbox("FHIR research export")
        claims=c2.checkbox("Claim consistency checks")
        submit=st.form_submit_button("Analyze document",type="primary")
    if submit:
        old=st.session_state.result
        st.session_state.result=None
        st.session_state.preview=None
        st.session_state.previous=None
        if not approved or upload is None:
            st.error("Select a document and confirm approval.")
        elif not 0<upload.size<=20*1024*1024:
            st.error("Select a nonempty document up to 20 MiB.")
        else:
            with st.spinner("Processing approved document..."):
                st.session_state.result=request("POST","/v1/documents",files={"file":("document."+upload.name.rsplit(".",1)[-1].lower(),upload.getvalue())},data={"approved":"true","question":question,"interoperability":str(interoperability).lower(),"claims":str(claims).lower()})
            if st.session_state.result:
                if old: st.session_state.previous=old
                st.session_state.preview=(upload.name.rsplit(".",1)[-1].lower(),upload.getvalue())
    if st.session_state.result:
        payload=st.session_state.result
        result=payload["result"]
        fields=result.get("fields",{})
        st.warning("Human review required. Extracted values may be incorrect.")
        c1,c2,c3=st.columns(3)
        c1.metric("Document category",result.get("classification",{}).get("label","Unknown").replace("_"," ").title())
        c2.metric("Lab observations",len(fields.get("lab_observations",[])))
        c3.metric("Medication mentions",len(fields.get("medication_extractions",[])))
        overview,data,evidence,qa,trace,exchange,source,comparison=st.tabs(["Review","Extracted data","Evidence","Question answering","Processing timeline","FHIR / claims","Source & tables","Compare"])
        with overview:
            st.json(result.get("classification",{}))
            for flag in result.get("review_flags",[]): st.warning(str(flag))
            st.json(result.get("quality",[]))
            for warning in result.get("warnings",[]): st.info(str(warning))
        with data:
            for label,key in [("Laboratory observations","lab_observations"),("Medication details","medication_extractions")]:
                st.subheader(label)
                st.dataframe(fields.get(key,[]),hide_index=True)
            st.json({k:v for k,v in fields.items() if k not in {"lab_observations","medication_extractions","field_evidence"}})
        with evidence:
            rows=evidence_rows(fields)
            st.dataframe(rows,hide_index=True)
            st.caption("Select a source in Source & tables to locate a unique literal PDF match. OCR and ambiguous matches remain unhighlighted.")
        with qa:
            st.caption("Evidence only or constrained extractive candidate; verify against original.")
            st.json(result.get("qa",{"status":"No answer available"}))
        with trace:
            st.dataframe(result.get("trace",[]),hide_index=True)
        with exchange:
            st.caption("Illustrative research interoperability and claim checks, not certified coding or adjudication.")
            st.json(result.get("interoperability",{}))
            st.json(result.get("claims",{}))
        with source:
            st.caption("Original preview may contain identifiers. Use approved documents only.")
            if st.session_state.preview:
                kind,raw=st.session_state.preview
                try:
                    if kind=="pdf":
                        with pymupdf.open(stream=raw,filetype="pdf") as doc:
                            choices=evidence_rows(fields)
                            selection=st.radio("Highlight evidence",range(len(choices)+1),key="evidence_"+str(payload["id"]),format_func=lambda i: "No highlight" if i==0 else "Page "+str(choices[i-1]["page_number"])+": "+choices[i-1]["source"])
                            chosen=choices[selection-1] if selection else None
                            n=st.number_input("Preview page",min_value=1,max_value=len(doc),value=min(len(doc),max(1,int(chosen["page_number"]))) if chosen else 1,key="preview_page_"+str(payload["id"])+"_"+str(selection))
                            page=doc[int(n)-1]
                            if chosen:
                                if int(n)==chosen["page_number"] and highlight_source(page,chosen["source"]):
                                    st.success("Unique literal evidence match highlighted.")
                                else:
                                    st.info("No unique literal match on this page; review manually.")
                            scale=min(1.5,1200/max(page.rect.width,page.rect.height))
                            st.image(page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False).tobytes("png"),caption="Original PDF page")
                    else:
                        with Image.open(BytesIO(raw)) as im:
                            if im.width*im.height<=16000000:
                                im.thumbnail((1200,1200))
                                st.image(im.copy(),caption="Original image")
                except Exception:
                    st.warning("Preview unavailable.")
            st.text_area("Redacted source text",result.get("source_text",""),height=300,disabled=True,key="source_"+str(payload["id"]))
            st.json(result.get("sections",{}))
            st.caption("Digital PDF tables only; cells are redacted heuristically.")
            for table in result.get("pdf_tables",[]):
                st.write("Page",table["page"],"Table",table["table"])
                st.dataframe(table["rows"],hide_index=True)
        with comparison:
            st.caption("Compare reported values only; no clinical interpretation.")
            if st.session_state.previous:
                st.json(compare_labs(st.session_state.previous["result"]["fields"],fields))
            else:
                st.info("Analyze a second document in this session to compare with the previous result.")
        st.download_button("Export unverified JSON",json.dumps(payload,indent=2),file_name="medluna-review.json",mime="application/json",on_click="ignore")
