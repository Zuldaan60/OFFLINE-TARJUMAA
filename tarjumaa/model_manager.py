from pathlib import Path
import os
import time
from huggingface_hub import snapshot_download

APP_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA"
MODELS = {"afrislm-08b": "qvac/TranslatePsy-AfriSLM-0.8B"}
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "240")
os.environ.setdefault("HF_HUB_ETAG_TIMEOUT", "90")

def model_dir(model_key):
    if model_key not in MODELS:
        raise ValueError("Model aan la aqoon.")
    return APP_DATA / "models" / model_key

def model_ready(model_key):
    folder = model_dir(model_key)
    weights = list(folder.glob("*.safetensors"))
    has_weights = any(p.is_file() and p.stat().st_size > 100_000_000 for p in weights)
    has_tokenizer = (folder / "tokenizer.json").is_file() or (folder / "tokenizer_config.json").is_file()
    has_processor = (folder / "processor_config.json").is_file() or (folder / "preprocessor_config.json").is_file() or has_tokenizer
    return (
        (folder / "config.json").is_file()
        and has_weights
        and has_tokenizer
        and has_processor
    )

def install_model(model_key, progress=None):
    if model_key not in MODELS:
        raise ValueError("Model-ka qalabkan loo doortay lama aqoonsan.")
    folder = model_dir(model_key)
    folder.mkdir(parents=True, exist_ok=True)
    last_error = None
    for attempt in range(1, 6):
        try:
            if progress:
                progress(
                    f"Waxaa la soo dejinayaa model-ka Soomaaliga. Isku dayga {attempt}/5. "
                    "Soo dejintu way sii soconaysaa haddii xiriirku go'o."
                )
            snapshot_download(
                repo_id=MODELS[model_key],
                revision="main",
                local_dir=str(folder),
                max_workers=2,
                etag_timeout=90,
                allow_patterns=[
                    "*.json", "*.safetensors", "*.jinja", "*.txt", "*.model", "*.tiktoken"
                ],
            )
            if model_ready(model_key):
                if progress:
                    progress("Model-ka waa la xaqiijiyey, wuxuuna diyaar u yahay offline.")
                return folder
            raise RuntimeError("Faylasha model-ka ma dhammaystirna. Hubi booska disk-ga.")
        except Exception as error:
            last_error = error
            if attempt < 5:
                if progress:
                    progress(f"Soo dejintu way hakaday. Dib ayaa loo tijaabinayaa. {error}")
                time.sleep(min(5 * attempt, 20))
    raise RuntimeError(
        f"Model-ka lama soo dejin karin. Hubi internet-ka iyo 4 GB disk bannaan. "
        f"Faahfaahin: {last_error}"
    )
