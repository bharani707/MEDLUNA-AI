"""Download public model weights only; never upload document content."""
from huggingface_hub import snapshot_download, HfApi
import re
from pathlib import Path

def revision(repo):
    sha=HfApi().model_info(repo).sha
    if not sha or not re.fullmatch(r'[0-9a-f]{40}',sha): raise ValueError('Invalid model revision')
    return sha


if __name__ == "__main__":
    sha=revision("d4data/biomedical-ner-all")
    snapshot_download(repo_id="d4data/biomedical-ner-all",revision=sha,
        local_dir="models/biomedical-ner",
        allow_patterns=["config.json", "model.safetensors", "tokenizer.json",
                        "tokenizer_config.json", "special_tokens_map.json", "vocab.txt"])

    Path('models/biomedical-ner/MODEL_REVISION').write_text(sha+'\n')
