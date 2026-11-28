import os,time,json
import httpx
import pymupdf as fitz
def main():
    with httpx.Client(base_url="http://127.0.0.1:8000",timeout=30) as c:
        for _ in range(60):
            try:
                if c.get("/health").status_code==200: break
            except httpx.HTTPError: pass
            time.sleep(2)
        else: raise RuntimeError("API not ready")
        with fitz.open() as d:
            d.new_page().insert_text((72,72),"Laboratory report\nHemoglobin: 12 g/dL")
            data=d.tobytes()
        assert c.get("/v1/documents").status_code==401
        h={"X-API-Key":os.environ["MEDLUNA_API_KEY"]}
        start=time.perf_counter()
        r=c.post("/v1/documents",headers=h,files={"file":("synthetic.pdf",data)},data={"approved":"true","question":"hemoglobin"})
        elapsed=time.perf_counter()-start
        assert r.status_code==200,r.status_code
        result=r.json()
        assert result["result"]["review_required"]
        if os.getenv("EXPECT_MODEL")=="1":
            qa=result["result"]["qa"]
            assert qa["status"] in ("evidence_only","extractive_candidate"),qa
            assert any("similarity" in s for s in qa["sources"]),qa
            print(json.dumps({"semantic_inference":qa["status"],"sources":len(qa["sources"])}))
        ident=result["id"]
        assert c.get("/v1/documents/"+ident,headers=h).status_code==200
        assert c.delete("/v1/documents/"+ident,headers=h).status_code==200
        assert c.get("/v1/documents/"+ident,headers=h).status_code==404
        print(json.dumps({"http_lifecycle":"passed","processing_seconds":elapsed}))
if __name__=="__main__":main()
