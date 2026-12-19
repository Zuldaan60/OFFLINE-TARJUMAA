from pathlib import Path
import os
import time

from huggingface_hub import snapshot_download

APP_DATA = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA"
MODEL_DIR = APP_DATA / "models" / "nllb-600m"
MODEL_ID = "facebook/nllb-200-distilled-600M"

# Hugging Face downloads can be slow on unstable connections.
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "180")
os.environ.setdefault("HF_HUB_ETAG_TIMEOUT", "60")


def _weight_file():
    for name in ("model.safetensors", "pytorch_model.bin"):
        path = MODEL_DIR / name
        # Reject tiny/incomplete files. The official checkpoint is about 2.46 GB.
        if path.is_file() and path.stat().st_size > 1_000_000_000:
            return path
    return None


def model_ready():
    required = (
        MODEL_DIR / "config.json",
        MODEL_DIR / "generation_config.json",
        MODEL_DIR / "sentencepiece.bpe.model",
        MODEL_DIR / "tokenizer.json",
        MODEL_DIR / "tokenizer_config.json",
    )
    return _weight_file() is not None and all(path.is_file() for path in required)


def install_model(progress=None):
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if progress:
        progress("Hubinta internet-ka iyo booska model-ka...")

    last_error = None
    for attempt in range(1, 5):
        try:
            if progress:
                progress(
                    f"Model-ka NLLB 600M ayaa la soo dejinayaa. "
                    f"Isku dayga {attempt}/4. Faylka weyn waa qiyaastii 2.46 GB. "
                    "Haddii internet-ku go'o, dib ayaa loo sii wadi doonaa."
                )

            # snapshot_download resumes existing cached files automatically.
            # One worker is slower but more reliable on unstable connections.
            snapshot_download(
                repo_id=MODEL_ID,
                revision="main",
                local_dir=str(MODEL_DIR),
                max_workers=1,
                etag_timeout=60,
                allow_patterns=[
                    "config.json",
                    "generation_config.json",
                    "pytorch_model.bin",
                    "model.safetensors",
                    "sentencepiece.bpe.model",
                    "tokenizer.json",
                    "tokenizer_config.json",
                    "special_tokens_map.json",
                ],
            )

            if model_ready():
                if progress:
                    progress("Model-ka iyo tokenizer-ka waa la xaqiijiyey. App-ku offline ayuu shaqaynayaa.")
                return MODEL_DIR

            raise RuntimeError(
                "Soo dejintu way dhammaatay, balse faylasha model-ka qaarkood way maqan yihiin "
                "ama ma dhammaystirna. Hubi in disk-ga bannaan yahay ugu yaraan 5 GB."
            )

        except Exception as error:
            last_error = error
            if attempt < 4:
                if progress:
                    progress(
                        f"Soo dejintu way istaagtay: {error}. "
                        f"Waan dib u tijaabinayaa ({attempt}/4)."
                    )
                time.sleep(min(8 * attempt, 24))

    raise RuntimeError(
        "Model-ka lama soo dejin karin kadib 4 isku day. "
        "Hubi internet-ka, dami VPN/proxy haddii uu xannibayo Hugging Face, "
        "hubina in disk-ga C: uu leeyahay ugu yaraan 5 GB oo bannaan. "
        f"Faahfaahinta: {last_error}"
    )
