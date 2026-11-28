"""Local, human-review-first MEDLUNA workspace."""
import os
import json
import httpx
import streamlit as st

st.set_page_config(page_title="MEDLUNA AI", page_icon="✚", layout="wide")
st.markdown("""<style>
[data-testid="stAppViewContainer"] .block-container {max-width: 1200px; padding-top: 2rem;}
[data-testid="stMetric"] {border: 1px solid #94a3b855; border-radius: 12px; padding: 16px;}
</style>""", unsafe_allow_html=True)
BASE=os.getenv("MEDLUNA_API_URL","http://127.0.0.1:8000").rstrip("/")
for key,default in {"token":"","result":None,"upload_epoch":0}.items():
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
    with st.form("intake"):
        upload=st.file_uploader("Approved document",type=["pdf","png","jpg","jpeg"],key="upload_"+str(st.session_state.upload_epoch))
        approved=st.checkbox("I confirm this is synthetic or approved de-identified data.")
        question=st.text_input("Optional evidence question",max_chars=500)
        c1,c2=st.columns(2)
        interoperability=c1.checkbox("FHIR research export")
        claims=c2.checkbox("Claim consistency checks")
        submit=st.form_submit_button("Analyze document",type="primary")
    if submit:
        st.session_state.result=None
        if not approved or upload is None:
            st.error("Select a document and confirm approval.")
        elif not 0<upload.size<=20*1024*1024:
            st.error("Select a nonempty document up to 20 MiB.")
        else:
            with st.spinner("Processing approved document..."):
                st.session_state.result=request("POST","/v1/documents",files={"file":("document."+upload.name.rsplit(".",1)[-1].lower(),upload.getvalue())},data={"approved":"true","question":question,"interoperability":str(interoperability).lower(),"claims":str(claims).lower()})
    if st.session_state.result:
        payload=st.session_state.result
        result=payload["result"]
        fields=result.get("fields",{})
        st.warning("Human review required. Extracted values may be incorrect.")
        c1,c2,c3=st.columns(3)
        c1.metric("Document category",result.get("classification",{}).get("label","Unknown").replace("_"," ").title())
        c2.metric("Lab observations",len(fields.get("lab_observations",[])))
        c3.metric("Medication mentions",len(fields.get("medication_extractions",[])))
        overview,data,evidence,qa,trace,exchange=st.tabs(["Review","Extracted data","Evidence","Question answering","Processing timeline","FHIR / claims"])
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
            st.json(fields.get("field_evidence",{}))
        with qa:
            st.caption("Evidence only or constrained extractive candidate; verify against original.")
            st.json(result.get("qa",{"status":"No answer available"}))
        with trace:
            st.dataframe(result.get("trace",[]),hide_index=True)
        with exchange:
            st.caption("Illustrative research interoperability and claim checks, not certified coding or adjudication.")
            st.json(result.get("interoperability",{}))
            st.json(result.get("claims",{}))
        st.download_button("Export unverified JSON",json.dumps(payload,indent=2),file_name="medluna-review.json",mime="application/json")
