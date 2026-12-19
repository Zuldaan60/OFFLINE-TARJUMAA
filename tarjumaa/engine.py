from pathlib import Path
import os
import re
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
        self.tokenizer = AutoTokenizer.from_pretrained(
            str(MODEL_DIR), local_files_only=True
        )
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            str(MODEL_DIR),
            local_files_only=True,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
        )
        self.model.eval()

    @staticmethod
    def split_long_line(line, max_words=180):
        words = line.split()
        if len(words) <= max_words:
            return [line]
        return [
            " ".join(words[index:index + max_words])
            for index in range(0, len(words), max_words)
        ]

    def translate(self, text, source_code, target_code):
        self.tokenizer.src_lang = source_code
        original_lines = text.splitlines()
        output_lines = []

        for line in original_lines:
            if not line.strip():
                output_lines.append(line)
                continue

            pieces = self.split_long_line(line)
            translated_pieces = []
            for piece in pieces:
                encoded = self.tokenizer(
                    piece,
                    return_tensors="pt",
                    truncation=True,
                    max_length=512,
                )
                target_id = self.tokenizer.convert_tokens_to_ids(target_code)
                with torch.inference_mode():
                    generated = self.model.generate(
                        **encoded,
                        forced_bos_token_id=target_id,
                        num_beams=2,
                        max_new_tokens=256,
                    )
                translated_pieces.append(
                    self.tokenizer.decode(generated[0], skip_special_tokens=True)
                )
            output_lines.append(" ".join(translated_pieces))

        return "\n".join(output_lines)
