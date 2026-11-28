import tempfile,time,json,os
import fitz
from fastapi.testclient import TestClient
from medluna.api import create_app
def main():
    with tempfile.TemporaryDirectory() as d:
        with fitz.open() as pdf:
            pdf.new_page().insert_text((72,72),"Synthetic laboratory report\nHemoglobin: 12 g/dL")
            data=pdf.tobytes()
        with TestClient(create_app(d+"/db.sqlite3","benchmark",database_url=os.getenv("MEDLUNA_DATABASE_URL"))) as c:
            for i in range(3):
                start=time.perf_counter()
                r=c.post("/v1/documents",headers={"X-API-Key":"benchmark"},files={"file":("synthetic.pdf",data)},data={"approved":"true","interoperability":"true"})
                assert r.status_code==200,r.text
                assert r.json()["result"]["interoperability"]["fhir"]["entry"]
                print(json.dumps({"iteration":i+1,"elapsed_seconds":time.perf_counter()-start,"status":r.status_code}))
                ident=r.json()["id"]
                assert c.delete("/v1/documents/"+ident,headers={"X-API-Key":"benchmark"}).status_code==200
if __name__=="__main__": main()
