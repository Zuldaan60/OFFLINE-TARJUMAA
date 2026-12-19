import torch
from transformers import AutoModelForMultimodalLM, AutoProcessor
from .model_manager import model_dir

LANGUAGES = {"English": "English", "Soomaali": "Somali", "Carabi": "Arabic"}

class TranslationEngine:
    def __init__(self, model_key="afrislm-08b", threads=2):
        folder = model_dir(model_key)
        if not (folder / "config.json").exists():
            raise RuntimeError("Model-ka tarjumaadda weli lama rakibin.")
        torch.set_num_threads(max(1, int(threads)))
        try:
            torch.set_num_interop_threads(1)
        except RuntimeError:
            pass

        self.processor = AutoProcessor.from_pretrained(
            str(folder), local_files_only=True, trust_remote_code=False
        )
        self.model = AutoModelForMultimodalLM.from_pretrained(
            str(folder),
            local_files_only=True,
            dtype=torch.float32,
            low_cpu_mem_usage=True,
            trust_remote_code=False,
        )
        self.model.to("cpu")
        self.model.eval()
        # Dynamic INT8 reduces RAM use on CPU-only computers.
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

    def _translate_piece(self, text, source_name, target_name):
        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a professional {source_name} to {target_name} translator. "
                    f"Translate accurately and naturally. Preserve names, numbers, dates, "
                    f"meaning, paragraph intent, and punctuation. Use correct {target_name} "
                    "grammar and spelling. Output only the translation. Do not explain, "
                    "repeat the source, add commentary, or invent information."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Translate the following {source_name} text into {target_name}. "
                    "Return only the translated text.\n\n"
                    f"{text}\n\nTranslation:"
                ),
            },
        ]
        inputs = self.processor.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        )
        inputs = inputs.to("cpu")
        input_length = inputs["input_ids"].shape[-1]
        with torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=384,
                do_sample=False,
                use_cache=True,
                repetition_penalty=1.08,
            )
        translated = self.processor.decode(
            output[0][input_length:], skip_special_tokens=True
        ).strip()
        if not translated:
            raise RuntimeError("Model-ku ma soo saarin tarjumaad. Isku day qoraal ka gaaban.")
        return translated

    def translate(self, text, source_code, target_code):
        source_name = source_code if source_code in LANGUAGES.values() else None
        target_name = target_code if target_code in LANGUAGES.values() else None
        if not source_name or not target_name:
            raise ValueError("Luqadda bilowga ama tan loo tarjumaayo lama aqoonsan.")
        results = []
        for line in text.splitlines():
            if not line.strip():
                results.append(line)
                continue
            translated_parts = []
            for part in self.split_long_line(line):
                # Somali-Arabic is routed through English because the published
                # model evaluation reports Arabic-English and English-Arabic.
                if {source_name, target_name} == {"Somali", "Arabic"}:
                    pivot = self._translate_piece(part, source_name, "English")
                    translated = self._translate_piece(pivot, "English", target_name)
                else:
                    translated = self._translate_piece(part, source_name, target_name)
                translated_parts.append(translated)
            results.append(" ".join(translated_parts))
        return "\n".join(results)
