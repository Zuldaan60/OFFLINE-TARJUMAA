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
    root = Path.home().anchor or "C:\\\\"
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
    if hw.ram_total_gb < 6 or hw.ram_available_gb < 2.5:
        return {
            "name": "Habka xusuusta aadka u yar",
            "model_id": None, "threads": 1, "status": "not_supported",
            "reason": "Xusuusta bannaan kuma filna rakibid ammaan ah. Xir barnaamijyada kale ama kordhi RAM-ka."
        }
    if hw.ram_total_gb < 12 or hw.ram_available_gb < 4:
        tier = "fudud"
        threads = max(1, min(hw.physical_cores, 4))
    elif hw.ram_total_gb < 24:
        tier = "dheellitiran"
        threads = max(2, min(hw.physical_cores, 6))
    else:
        tier = "waxqabad sare"
        threads = max(2, min(hw.physical_cores, 8))
    return {
        "name": f"Habka {tier}, NLLB 600M INT8",
        "model_id": "facebook/nllb-200-distilled-600M",
        "threads": threads,
        "status": "available",
        "reason": "Model-ka bilowga ah ayaa loo doortay inuu ku shaqeeyo CPU. Tirada threads-ka waxaa lagu waafajiyey awoodda kombiyuutarka. Model ka weyn lama dooranayo ilaa tayadiisa Soomaaliga la tijaabiyo."
    }
