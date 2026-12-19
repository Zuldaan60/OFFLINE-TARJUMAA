from pathlib import Path
import os
import ctranslate2
from transformers import AutoTokenizer

MODEL_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "OFFLINE_TARJUMAA" / "models" / "nllb-600m-int8"
LANGUAGES = {
    "English": "eng_Latn",
    "Soomaali": "som_Latn",
    "Carabi": "arb_Arab",
}

class TranslationEngine:
    def __init__(self, threads=2):
        if not (MODEL_DIR / "model.bin").exists():
            raise RuntimeError("Model-ka weli lama rakibin.")
        self.tokenizer = AutoTokenizer.from_pretrained(str(MODEL_DIR), local_files_only=True)
        self.translator = ctranslate2.Translator(
            str(MODEL_DIR), device="cpu", compute_type="int8",
            inter_threads=1, intra_threads=max(1, int(threads))
        )

    def translate(self, text, source_code, target_code):
        self.tokenizer.src_lang = source_code
        lines = text.splitlines()
        nonempty_indices = [i for i, line in enumerate(lines) if line.strip()]
        if not nonempty_indices:
            return ""
        nonempty = [lines[i] for i in nonempty_indices]
        encoded = self.tokenizer(nonempty, padding=False, truncation=True, max_length=512)
        source_tokens = [self.tokenizer.convert_ids_to_tokens(ids) for ids in encoded["input_ids"]]
        results = self.translator.translate_batch(
            source_tokens,
            target_prefix=[[target_code] for _ in source_tokens],
            beam_size=3,
            max_decoding_length=256
        )
        translated = []
        for result in results:
            tokens = result.hypotheses[0]
            if tokens and tokens[0] == target_code:
                tokens = tokens[1:]
            token_ids = self.tokenizer.convert_tokens_to_ids(tokens)
            translated.append(self.tokenizer.decode(token_ids, skip_special_tokens=True))
        output = list(lines)
        for index, translated_line in zip(nonempty_indices, translated):
            output[index] = translated_line
        return "\\n".join(output)
