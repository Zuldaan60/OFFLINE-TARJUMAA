from pathlib import Path
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
from .model_manager import model_dir

LANGUAGES = {
    "English": "eng_Latn",
    "Soomaali": "som_Latn",
    "Carabi": "arb_Arab",
}

class TranslationEngine:
    def __init__(self, model_key="nllb-600m", threads=2):
        folder = model_dir(model_key)
        if not (folder / "config.json").exists():
            raise RuntimeError("Model-ka weli lama rakibin.")
        torch.set_num_threads(max(1, int(threads)))
        try:
            torch.set_num_interop_threads(1)
        except RuntimeError:
            pass
        self.tokenizer = AutoTokenizer.from_pretrained(str(folder), local_files_only=True)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            str(folder),
            local_files_only=True,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
        )
        self.model.eval()
        # Dynamic INT8 quantization reduces CPU RAM use and often improves CPU inference speed.
        # If a CPU/backend does not support quantization, keep the full-precision model.
        try:
            self.model = torch.ao.quantization.quantize_dynamic(
                self.model, {torch.nn.Linear}, dtype=torch.qint8
            )
            self.model.eval()
        except Exception:
            pass

    @staticmethod
    def split_long_line(line, max_words=100):
        words = line.split()
        if len(words) <= max_words:
            return [line]
        return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]

    def translate(self, text, source_code, target_code):
        self.tokenizer.src_lang = source_code
        target_id = self.tokenizer.convert_tokens_to_ids(target_code)
        output_lines = []
        for line in text.splitlines():
            if not line.strip():
                output_lines.append(line)
                continue
            translated = []
            for piece in self.split_long_line(line):
                encoded = self.tokenizer(
                    piece, return_tensors="pt", truncation=True, max_length=512
                )
                with torch.inference_mode():
                    generated = self.model.generate(
                        **encoded,
                        forced_bos_token_id=target_id,
                        num_beams=1,
                        do_sample=False,
                        use_cache=True,
                        max_new_tokens=192,
                    )
                translated.append(
                    self.tokenizer.decode(generated[0], skip_special_tokens=True)
                )
            output_lines.append(" ".join(translated))
        return "\n".join(output_lines)
