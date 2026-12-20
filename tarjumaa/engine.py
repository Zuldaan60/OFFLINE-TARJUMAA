import torch
from transformers import AutoModelForImageTextToText, AutoProcessor

from .model_manager import model_dir

LANGUAGES = {
    "English": "English",
    "Soomaali": "Somali",
    "Carabi": "Arabic",
}

# TranslatePsy-AfriSLM-0.8B is trained for English and 19 African
# languages, including Somali. Arabic is not one of its supported languages.
SUPPORTED_DIRECT_PAIRS = {
    ("Somali", "English"),
    ("English", "Somali"),
}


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

        # TranslatePsy is a Qwen3.5 multimodal checkpoint. Its text-only
        # generation path is exposed through the image-text-to-text auto class.
        self.processor = AutoProcessor.from_pretrained(
            str(folder),
            local_files_only=True,
            trust_remote_code=False,
        )
        self.model = AutoModelForImageTextToText.from_pretrained(
            str(folder),
            local_files_only=True,
            dtype=torch.float32,
            low_cpu_mem_usage=True,
            trust_remote_code=False,
        )
        self.model.to("cpu")
        self.model.eval()

        # Dynamic INT8 is an optional CPU-memory optimization. Keep the
        # original model if a layer does not support dynamic quantization.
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
        return [
            " ".join(words[i:i + max_words])
            for i in range(0, len(words), max_words)
        ]

    def _translate_piece(self, text, source_name, target_name):
        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a professional {source_name} to {target_name} "
                    "translator. Preserve the full meaning, names, numbers, "
                    "and tone. Use natural, grammatically correct language. "
                    f"Return only the {target_name} translation."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Translate this text from {source_name} into "
                    f"{target_name}:\n{text}"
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
                max_new_tokens=256,
                do_sample=False,
                use_cache=True,
            )

        translated = self.processor.decode(
            output[0][input_length:],
            skip_special_tokens=True,
            clean_up_tokenization_spaces=True,
        ).strip()
        if not translated:
            raise RuntimeError(
                "Model-ku ma soo saarin tarjumaad. Isku day qoraal ka gaaban."
            )
        return translated

    def translate(self, text, source_code, target_code):
        source_name = (
            source_code if source_code in LANGUAGES.values() else None
        )
        target_name = (
            target_code if target_code in LANGUAGES.values() else None
        )
        if not source_name or not target_name:
            raise ValueError(
                "Luqadda bilowga ama tan loo tarjumaayo lama aqoonsan."
            )
        if source_name == target_name:
            return text
        if (source_name, target_name) not in SUPPORTED_DIRECT_PAIRS:
            raise ValueError(
                "Noocan model-ka ah wuxuu hadda taageeraa Soomaali ilaa "
                "English iyo English ilaa Soomaali oo keliya. Tarjumaadda "
                "Carabiga weli waxaa loo diyaarinayaa model gaar ah."
            )

        results = []
        for line in text.splitlines():
            if not line.strip():
                results.append(line)
                continue
            translated_parts = [
                self._translate_piece(part, source_name, target_name)
                for part in self.split_long_line(line)
            ]
            results.append(" ".join(translated_parts))
        return "\n".join(results)
