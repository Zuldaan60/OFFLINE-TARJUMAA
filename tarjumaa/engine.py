from pathlib import Path
import os
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

MODEL_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA" / "models" / "nllb-600m"
LANGUAGES = {
    "English": "eng_Latn",
    "Soomaali": "som_Latn",
    "Carabi": "arb_Arab",
}

class TranslationEngine:
    def __init__(self, threads=2):
        if not (MODEL_DIR / "config.json").exists():
            raise RuntimeError("Model-ka weli lama rakibin.")
        torch.set_num_threads(max(1, int(threads)))
        self.tokenizer = AutoTokenizer.from_pretrained(str(MODEL_DIR), local_files_only=True)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            str(MODEL_DIR), local_files_only=True, torch_dtype=torch.float32
        )
        self.model.eval()

    def translate(self, text, source_code, target_code):
        self.tokenizer.src_lang = source_code
        lines = text.splitlines()
        indices = [i for i, line in enumerate(lines) if line.strip()]
        if not indices:
            return ""
        batch = [lines[i] for i in indices]
        encoded = self.tokenizer(batch, return_tensors="pt", padding=True,
                                 truncation=True, max_length=512)
        target_id = self.tokenizer.convert_tokens_to_ids(target_code)
        with torch.inference_mode():
            generated = self.model.generate(
                **encoded, forced_bos_token_id=target_id,
                num_beams=3, max_new_tokens=256
            )
        translated = self.tokenizer.batch_decode(generated, skip_special_tokens=True)
        output = list(lines)
        for index, result in zip(indices, translated):
            output[index] = result
        return "\n".join(output)
