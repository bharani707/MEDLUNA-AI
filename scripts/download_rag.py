from huggingface_hub import snapshot_download
if __name__ == "__main__":
    for repo, folder in [("sentence-transformers/all-MiniLM-L6-v2","models/embedding"),("google/flan-t5-small","models/generator")]:
        snapshot_download(repo_id=repo,local_dir=folder,allow_patterns=["*.json","model.safetensors","spiece.model","vocab.txt"])
