import tempfile,json,time
import fitz
from fastapi.testclient import TestClient
from medluna.api import create_app
from medluna.rag import load_encoder,load_generator
def main():
    encoder=load_encoder("models/embedding")
    generator=load_generator("models/generator")
    calls={"encoder":0,"generator":0}
    def enc(texts):
        calls["encoder"]+=1
        return encoder(texts)
    def gen(prompt):
        calls["generator"]+=1
        return generator(prompt)
    with tempfile.TemporaryDirectory() as d, fitz.open() as pdf:
        pdf.new_page().insert_text((72,72),"Synthetic laboratory report\nHemoglobin: 12 g/dL")
        with TestClient(create_app(d+"/db.sqlite3","test",encoder=enc,generator=gen)) as c:
            start=time.perf_counter()
            r=c.post("/v1/documents",headers={"X-API-Key":"test"},files={"file":("synthetic.pdf",pdf.tobytes())},data={"approved":"true","question":"What is the hemoglobin value?"})
            assert r.status_code==200,r.text
            assert calls["encoder"] and calls["generator"],calls
            print(json.dumps({"elapsed_seconds":time.perf_counter()-start,"calls":calls,"result":r.json()["result"]}))
if __name__=="__main__": main()
