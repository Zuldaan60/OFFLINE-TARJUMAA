from pathlib import Path
import os
import time
from huggingface_hub import snapshot_download

APP_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA"
MODELS = {"m2m100-418m":"facebook/m2m100_418M"}
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT","180")
os.environ.setdefault("HF_HUB_ETAG_TIMEOUT","60")

def model_dir(model_key):
    if model_key not in MODELS:
        raise ValueError("Model aan la aqoon.")
    return APP_DATA / "models" / model_key

def model_ready(model_key):
    folder=model_dir(model_key)
    weights=folder/"pytorch_model.bin"
    if not weights.exists():
        weights=folder/"model.safetensors"
    required=[folder/"config.json",folder/"sentencepiece.bpe.model",folder/"vocab.json",folder/"tokenizer_config.json"]
    return weights.is_file() and weights.stat().st_size>500_000_000 and all(p.is_file() for p in required)

def install_model(model_key, progress=None):
    if model_key not in MODELS:
        raise ValueError("Model-ka qalabkan loo doortay lama aqoonsan.")
    folder=model_dir(model_key)
    folder.mkdir(parents=True,exist_ok=True)
    last_error=None
    for attempt in range(1,6):
        try:
            if progress: progress(f"Waxaa la soo dejinayaa {MODELS[model_key]}. Isku dayga {attempt}/5. Soo dejintu way sii socotaa haddii xiriirku go'o.")
            snapshot_download(repo_id=MODELS[model_key],revision="main",local_dir=str(folder),
                max_workers=1,etag_timeout=60,
                allow_patterns=["config.json","generation_config.json","pytorch_model.bin",
                    "model.safetensors","sentencepiece.bpe.model","vocab.json",
                    "tokenizer_config.json","special_tokens_map.json"])
            if model_ready(model_key):
                if progress: progress("Model-ka waa la xaqiijiyey, wuxuuna diyaar u yahay offline.")
                return folder
            raise RuntimeError("Faylasha model-ka ma dhammaystirna. Hubi booska disk-ga.")
        except Exception as error:
            last_error=error
            if attempt<5:
                if progress: progress(f"Soo dejintu way hakaday. Dib ayaa loo tijaabinayaa. {error}")
                time.sleep(min(5*attempt,20))
    raise RuntimeError(f"Model-ka lama soo dejin karin. Hubi internet-ka iyo 6 GB disk bannaan. Faahfaahin: {last_error}")
