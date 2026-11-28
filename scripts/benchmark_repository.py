import os,json,tempfile,time,uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from sqlalchemy.engine import URL
from medluna.database import Repository

def main():
    results=[]
    with tempfile.TemporaryDirectory() as d:
        url=os.getenv("MEDLUNA_DATABASE_URL")
        repo=Repository(url or URL.create("sqlite",database=d+"/bench.sqlite3"))
        if not url: repo.initialize()
        owner="benchmark-"+uuid.uuid4().hex
        def operation(_):
            ident=str(uuid.uuid4())
            start=time.perf_counter()
            repo.add(id=ident,created_at=datetime.now(timezone.utc).isoformat(),status="synthetic",size_bytes=100,owner=owner)
            try:
                assert repo.get(ident,owner)["id"]==ident
                assert repo.get(ident,"other")==None
            finally:
                assert repo.delete(ident,owner)
            return time.perf_counter()-start
        for workers in (1,2,4,8):
            start=time.perf_counter()
            with ThreadPoolExecutor(max_workers=workers) as pool: times=list(pool.map(operation,range(48)))
            elapsed=time.perf_counter()-start
            results.append({"workers":workers,"transactions":len(times),"crud_cycles_per_second":len(times)/elapsed,"mean_ms":1000*sum(times)/len(times),"p95_ms":1000*sorted(times)[45]})
        assert not repo.list(100,0,owner=owner)
        repo.engine.dispose()
    print(json.dumps({"database":"postgresql" if url else "sqlite","repository_only":results},indent=2))
if __name__=="__main__":main()
