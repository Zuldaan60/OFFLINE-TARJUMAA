from dataclasses import dataclass, asdict
from pathlib import Path
import platform
import subprocess
import psutil

@dataclass
class Hardware:
    os_name: str
    os_version: str
    architecture: str
    cpu_name: str
    physical_cores: int
    logical_cores: int
    ram_total_gb: float
    ram_available_gb: float
    gpu_name: str
    disk_total_gb: float
    disk_free_gb: float
    def as_dict(self):
        return asdict(self)

def powershell_value(command, fallback):
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True, text=True, timeout=8
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().replace("\\r", "").replace("\\n", ", ")
    except Exception:
        pass
    return fallback

def detect_hardware():
    memory = psutil.virtual_memory()
    root = Path.home().anchor or "C:\\"
    disk = psutil.disk_usage(root)
    cpu = powershell_value(
        "(Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)",
        platform.processor() or "Lama aqoonsan"
    )
    gpu = powershell_value(
        "(Get-CimInstance Win32_VideoController | ForEach-Object {$_.Name}) -join '; '",
        "Lama aqoonsan"
    )
    return Hardware(
        platform.system(), platform.version(), platform.machine(), cpu,
        psutil.cpu_count(logical=False) or 1, psutil.cpu_count(logical=True) or 1,
        round(memory.total / 1024**3, 1), round(memory.available / 1024**3, 1),
        gpu, round(disk.total / 1024**3, 1), round(disk.free / 1024**3, 1)
    )

def choose_profile(hw):
    # The bundled TranslatePsy-AfriSLM-0.8B model runs locally on CPU.
    # Somali-English is its primary target. Arabic-English has reported
    # benchmark results; Somali-Arabic is routed through English.
    if hw.ram_total_gb < 6 or hw.ram_available_gb < 3.5 or hw.disk_free_gb < 4:
        return {
            "name": "Qalabku wuxuu u baahan yahay RAM ama disk dheeraad ah",
            "model_id": None, "model_key": None, "threads": 1,
            "status": "not_supported",
            "reason": (
                "Shuruudaha model-kan: ugu yaraan 6 GB RAM, 3.5 GB RAM bannaan "
                "iyo 4 GB disk bannaan. Xir barnaamijyada kale, kadib dib u fur."
            ),
            "required_disk_gb": 4
        }
    if hw.ram_total_gb < 10 or hw.ram_available_gb < 5:
        tier, threads = "Habka qalabka 8 GB", max(1, min(hw.logical_cores, 2))
    elif hw.ram_total_gb < 16:
        tier, threads = "Habka dheellitiran", max(1, min(hw.logical_cores, 4))
    else:
        tier, threads = "Habka waxqabadka sare", max(1, min(hw.logical_cores, 6))
    return {
        "name": f"{tier}, TranslatePsy-AfriSLM 0.8B",
        "model_id": "qvac/TranslatePsy-AfriSLM-0.8B",
        "model_key": "afrislm-08b", "threads": threads,
        "status": "available", "required_disk_gb": 4,
        "reason": (
            "Model si gaar ah loogu tababaray tarjumaadda luqadaha Afrika, oo ay ku jirto "
            "Soomaaliga. Wuxuu taageeraa tarjumaadda English iyo Somali labada jiho. "
            "Arabic-na waa lagu tijaabiyey, balse tayadiisa jihadaas way kala duwanaan kartaa. "
            "Model-ku wuxuu ku shaqaynayaa CPU, internet looma baahna marka la rakibo."
        )
    }
