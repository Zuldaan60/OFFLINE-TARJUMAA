from pathlib import Path
import os
import shutil
import subprocess
import sys
from huggingface_hub import snapshot_download

APP_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA"
MODEL_DIR = APP_DATA / "models" / "nllb-600m-int8"
MODEL_ID = "facebook/nllb-200-distilled-600M"

def model_ready():
    return (MODEL_DIR / "model.bin").exists() and (MODEL_DIR / "sentencepiece.bpe.model").exists()

def install_model(progress=None):
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if progress:
        progress("Model-ka ayaa laga soo dejinayaa Hugging Face. Internet ayaa loo baahan yahay.")
    snapshot = snapshot_download(
        repo_id=MODEL_ID,
        allow_patterns=[
            "config.json", "generation_config.json", "pytorch_model.bin",
            "model.safetensors", "sentencepiece.bpe.model", "tokenizer.json",
            "tokenizer_config.json", "special_tokens_map.json"
        ]
    )
    if progress:
        progress("Model-ka waa la helay. Waxaa loo beddelayaa qaabka CPU INT8.")
    command = [
        sys.executable, "-m", "ctranslate2.converters", "transformers",
        "--model", snapshot, "--output_dir", str(MODEL_DIR),
        "--quantization", "int8", "--force"
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout or "Beddelidda model-ka way fashilantay.")[-4000:])
    sentencepiece = Path(snapshot) / "sentencepiece.bpe.model"
    if not sentencepiece.exists():
        raise RuntimeError("Faylka tokenizer-ka SentencePiece lama helin.")
    shutil.copy2(sentencepiece, MODEL_DIR / "sentencepiece.bpe.model")
    for name in ["config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "added_tokens.json"]:
        source = Path(snapshot) / name
        if source.exists():
            shutil.copy2(source, MODEL_DIR / name)
    if not model_ready():
        raise RuntimeError("Rakibidda model-ka ma dhammaystirmin.")
    if progress:
        progress("Model-ka waa diyaar.")
    return MODEL_DIR
