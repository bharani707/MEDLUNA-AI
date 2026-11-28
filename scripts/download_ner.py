"""Download public model weights only; never upload document content."""
from huggingface_hub import snapshot_download

if __name__ == "__main__":
    snapshot_download(repo_id="d4data/biomedical-ner-all",
        local_dir="models/biomedical-ner",
        allow_patterns=["config.json", "model.safetensors", "tokenizer.json",
                        "tokenizer_config.json", "special_tokens_map.json", "vocab.txt"])
