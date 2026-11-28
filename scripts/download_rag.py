from huggingface_hub import snapshot_download, HfApi
import re
from pathlib import Path

def revision(repo):
    sha=HfApi().model_info(repo).sha
    if not sha or not re.fullmatch(r'[0-9a-f]{40}',sha): raise ValueError('Invalid model revision')
    return sha

if __name__ == "__main__":
    for repo, folder in [("sentence-transformers/all-MiniLM-L6-v2","models/embedding"),("google/flan-t5-small","models/generator")]:
        sha=revision(repo)
        snapshot_download(repo_id=repo,revision=sha,local_dir=folder,allow_patterns=["*.json","model.safetensors","spiece.model","vocab.txt"])

        Path(folder,'MODEL_REVISION').write_text(sha+'\n')
