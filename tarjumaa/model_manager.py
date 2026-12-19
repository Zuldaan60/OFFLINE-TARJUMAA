from pathlib import Path
import os
import sys

# The model is bundled inside the Windows installer. No model download is
# performed on the user's computer.
def model_dir(model_key):
    if model_key != "afrislm-08b":
        raise ValueError("Model aan la aqoon.")
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "models" / model_key

def model_ready(model_key):
    folder = model_dir(model_key)
    weights = list(folder.glob("*.safetensors"))
    has_weights = any(p.is_file() and p.stat().st_size > 100_000_000 for p in weights)
    has_tokenizer = (
        (folder / "tokenizer.json").is_file()
        or (folder / "tokenizer_config.json").is_file()
    )
    has_processor = (
        (folder / "processor_config.json").is_file()
        or (folder / "preprocessor_config.json").is_file()
        or has_tokenizer
    )
    return (
        (folder / "config.json").is_file()
        and has_weights
        and has_tokenizer
        and has_processor
    )

def install_model(model_key, progress=None):
    if progress:
        progress("Hubinta model-ka ku jira barnaamijka...")
    if not model_ready(model_key):
        raise RuntimeError(
            "Faylasha model-ka kuma jiraan rakibidda. Soo dejin internet ah lama "
            "samaynayo. Dib u rakib nuqulka rasmiga ah ee OFFLINE TARJUMAA."
        )
    if progress:
        progress("Model-ka gudaha ku jiray waa diyaar. Internet looma baahna.")
    return model_dir(model_key)
