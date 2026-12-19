from pathlib import Path
import os
import time
from huggingface_hub import snapshot_download

APP_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA"
MODELS = {
    "nllb-600m": "facebook/nllb-200-distilled-600M",
    "nllb-1.3b": "facebook/nllb-200-distilled-1.3B",
}
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "180")
os.environ.setdefault("HF_HUB_ETAG_TIMEOUT", "60")

def model_dir(model_key):
    if model_key not in MODELS:
        raise ValueError("Model aan la aqoon.")
    return APP_DATA / "models" / model_key

def _weight_file(folder):
    for name in ("model.safetensors", "pytorch_model.bin"):
        path = folder / name
        if path.is_file() and path.stat().st_size > 1_000_000_000:
            return path
    return None

def model_ready(model_key):
    folder = model_dir(model_key)
    required = (
        folder / "config.json",
        folder / "generation_config.json",
        folder / "sentencepiece.bpe.model",
        folder / "tokenizer_config.json",
    )
    return _weight_file(folder) is not None and all(path.is_file() for path in required)

def install_model(model_key, progress=None):
    if model_key not in MODELS:
        raise ValueError("Model-ka qalabkan loo doortay lama aqoonsan.")
    folder = model_dir(model_key)
    folder.mkdir(parents=True, exist_ok=True)
    last_error = None

    for attempt in range(1, 5):
        try:
            if progress:
                progress(
                    f"Waxaa la soo dejinayaa {MODELS[model_key]}. "
                    f"Isku dayga {attempt}/4. Xawaaraha internet-ka ayaa go'aaminaya waqtiga."
                )
            # huggingface_hub resumes partial downloads from its cache after interruptions.
            snapshot_download(
                repo_id=MODELS[model_key],
                revision="main",
                local_dir=str(folder),
                max_workers=1,
                etag_timeout=60,
                allow_patterns=[
                    "config.json", "generation_config.json",
                    "pytorch_model.bin", "model.safetensors",
                    "sentencepiece.bpe.model", "tokenizer.json",
                    "tokenizer_config.json", "special_tokens_map.json",
                ],
            )
            if model_ready(model_key):
                if progress:
                    progress("Model-ka waa la xaqiijiyey, wuxuuna diyaar u yahay shaqada offline-ka.")
                return folder
            raise RuntimeError(
                "Faylasha model-ku ma dhammaystirna. Hubi booska disk-ga oo dib u tijaabi."
            )
        except Exception as error:
            last_error = error
            if attempt < 4:
                if progress:
                    progress(f"Soo dejintu way hakaday. Dib ayaa loo tijaabinayaa. Sababta: {error}")
                time.sleep(min(6 * attempt, 18))

    raise RuntimeError(
        "Model-ka lama soo dejin karin kadib 4 isku day. Hubi internet-ka, "
        "booska disk-ga iyo in Hugging Face uusan xannibnayn. "
        f"Faahfaahin: {last_error}"
    )
