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
        os_name=platform.system(),
        os_version=platform.version(),
        architecture=platform.machine(),
        cpu_name=cpu,
        physical_cores=psutil.cpu_count(logical=False) or 1,
        logical_cores=psutil.cpu_count(logical=True) or 1,
        ram_total_gb=round(memory.total / 1024**3, 1),
        ram_available_gb=round(memory.available / 1024**3, 1),
        gpu_name=gpu,
        disk_total_gb=round(disk.total / 1024**3, 1),
        disk_free_gb=round(disk.free / 1024**3, 1),
    )

def choose_profile(hw):
    # Model sizes are approximate. Reserve room for Windows, Python and inference.
    if hw.ram_total_gb >= 16 and hw.ram_available_gb >= 9 and hw.disk_free_gb >= 14:
        model_id = "facebook/nllb-200-1.3B"
        model_key = "nllb-1.3b"
        model_name = "NLLB 1.3B"
        tier = "Tayo mudnaan leh"
        required_disk = 14
    elif hw.ram_total_gb >= 6 and hw.ram_available_gb >= 2.5 and hw.disk_free_gb >= 7:
        model_id = "facebook/nllb-200-distilled-600M"
        model_key = "nllb-600m"
        model_name = "NLLB 600M"
        tier = "Dheellitiran oo fudud"
        required_disk = 7
    else:
        return {
            "name": "Qalabku weli diyaar ma aha",
            "model_id": None, "model_key": None, "threads": 1,
            "status": "not_supported",
            "reason": (
                "Shuruudaha ugu yar: 6 GB RAM, 2.5 GB RAM bannaan iyo 7 GB disk bannaan. "
                "Xir barnaamijyada kale ama bannee disk-ga, kadib dib u fur app-ka."
            ),
            "required_disk_gb": 7,
        }

    threads = max(1, min(hw.logical_cores, 6 if hw.ram_total_gb < 16 else 8))
    return {
        "name": f"{tier}, {model_name}",
        "model_id": model_id,
        "model_key": model_key,
        "threads": threads,
        "status": "available",
        "required_disk_gb": required_disk,
        "reason": (
            f"{model_name} ayaa lagu doortay RAM-ka, booska disk-ga iyo CPU-ga. "
            "GPU-ga waa la aqoonsaday, balse noocan hadda wuxuu ku shaqaynayaa CPU si uu ula jaanqaado kombiyuutarro badan. "
            "Doorashadu waa qiyaas qalab, mana aha ballanqaad in model-ka weyn mar walba ka tayo fiican yahay Soomaaliga."
        ),
    }
