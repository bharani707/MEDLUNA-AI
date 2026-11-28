"""Record hashes of synthetic datasets and local model revision markers."""
import hashlib,json
from pathlib import Path
def main():
    files=sorted(Path("evaluation").glob("*.json"))
    models=sorted(Path("models").glob("*/MODEL_REVISION"))
    result={"datasets":{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},"model_revisions":{str(p.parent):p.read_text().strip() for p in models}}
    Path("version-manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
