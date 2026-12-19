from pathlib import Path
import os
from huggingface_hub import snapshot_download

APP_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA"
MODEL_DIR = APP_DATA / "models" / "nllb-600m"
MODEL_ID = "facebook/nllb-200-distilled-600M"

def model_ready():
    weights = (MODEL_DIR / "model.safetensors").exists() or (MODEL_DIR / "pytorch_model.bin").exists()
    tokenizer = (MODEL_DIR / "sentencepiece.bpe.model").exists()
    return weights and tokenizer and (MODEL_DIR / "config.json").exists()

def install_model(progress=None):
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if progress:
        progress("Model-ka ayaa laga soo dejinayaa Hugging Face. Internet ayaa loo baahan yahay.")
    snapshot_download(
        repo_id=MODEL_ID,
        local_dir=str(MODEL_DIR),
        allow_patterns=[
            "config.json", "generation_config.json", "pytorch_model.bin",
            "model.safetensors", "model.safetensors.index.json", "pytorch_model.bin.index.json",
            "*.safetensors", "*.bin", "sentencepiece.bpe.model", "tokenizer.json",
            "tokenizer_config.json", "special_tokens_map.json", "added_tokens.json",
            "vocab.json", "merges.txt"
        ]
    )
    if not model_ready():
        raise RuntimeError("Model-ka ama tokenizer-kiisa si buuxda looma soo dejin.")
    if progress:
        progress("Model-ka waa diyaar. Hadda tarjumaaddu offline ayay u shaqaynaysaa.")
    return MODEL_DIR
