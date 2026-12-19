import torch
from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer
from .model_manager import model_dir

LANGUAGES={"English":"en","Soomaali":"so","Carabi":"ar"}

class TranslationEngine:
    def __init__(self,model_key="m2m100-418m",threads=2):
        folder=model_dir(model_key)
        if not (folder/"config.json").exists():
            raise RuntimeError("Model-ka weli lama rakibin.")
        torch.set_num_threads(max(1,int(threads)))
        try: torch.set_num_interop_threads(1)
        except RuntimeError: pass
        self.tokenizer=M2M100Tokenizer.from_pretrained(str(folder),local_files_only=True)
        self.model=M2M100ForConditionalGeneration.from_pretrained(
            str(folder),local_files_only=True,low_cpu_mem_usage=True)
        self.model.eval()
        try:
            self.model=torch.ao.quantization.quantize_dynamic(
                self.model,{torch.nn.Linear},dtype=torch.qint8)
            self.model.eval()
        except Exception:
            pass

    @staticmethod
    def split_long_line(line,max_words=80):
        words=line.split()
        if len(words)<=max_words: return [line]
        return [" ".join(words[i:i+max_words]) for i in range(0,len(words),max_words)]

    def translate(self,text,source_code,target_code):
        self.tokenizer.src_lang=source_code
        target_id=self.tokenizer.get_lang_id(target_code)
        results=[]
        for line in text.splitlines():
            if not line.strip():
                results.append(line)
                continue
            pieces=[]
            for part in self.split_long_line(line):
                tokens=self.tokenizer(part,return_tensors="pt",truncation=True,max_length=512)
                with torch.inference_mode():
                    generated=self.model.generate(**tokens,forced_bos_token_id=target_id,
                        num_beams=1,do_sample=False,use_cache=True,max_new_tokens=160)
                pieces.append(self.tokenizer.decode(generated[0],skip_special_tokens=True))
            results.append(" ".join(pieces))
        return "\n".join(results)
