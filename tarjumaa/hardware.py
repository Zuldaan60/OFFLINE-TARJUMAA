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
        result = subprocess.run(["powershell", "-NoProfile", "-Command", command],
            capture_output=True, text=True, timeout=8)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().replace("\\r", "").replace("\\n", ", ")
    except Exception:
        pass
    return fallback

def detect_hardware():
    memory = psutil.virtual_memory()
    root = Path.home().anchor or "C:\\"
    disk = psutil.disk_usage(root)
    cpu = powershell_value("(Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)", platform.processor() or "Lama aqoonsan")
    gpu = powershell_value("(Get-CimInstance Win32_VideoController | ForEach-Object {$_.Name}) -join '; '", "Lama aqoonsan")
    return Hardware(platform.system(), platform.version(), platform.machine(), cpu,
        psutil.cpu_count(logical=False) or 1, psutil.cpu_count(logical=True) or 1,
        round(memory.total/1024**3,1), round(memory.available/1024**3,1),
        gpu, round(disk.total/1024**3,1), round(disk.free/1024**3,1))

def choose_profile(hw):
    # M2M100 418M supports Somali (so), English (en), and Arabic (ar), MIT license.
    if hw.ram_total_gb < 4 or hw.ram_available_gb < 2 or hw.disk_free_gb < 6:
        return {"name":"Qalabku boos ama RAM dheeraad ah ayuu u baahan yahay",
            "model_id":None,"model_key":None,"threads":1,"status":"not_supported",
            "reason":"Shuruudaha bilowga: 4 GB RAM, 2 GB RAM bannaan iyo 6 GB disk bannaan. Xir apps kale ama bannee disk-ga kadib dib u fur.",
            "required_disk_gb":6}
    if hw.ram_total_gb < 8 or hw.ram_available_gb < 3:
        tier, threads = "Habka qalabka fudud", max(1,min(hw.logical_cores,2))
    elif hw.ram_total_gb < 16:
        tier, threads = "Habka dheellitiran", max(1,min(hw.logical_cores,4))
    else:
        tier, threads = "Habka waxqabadka sare", max(1,min(hw.logical_cores,6))
    return {"name":f"{tier}, M2M100 418M","model_id":"facebook/m2m100_418M",
        "model_key":"m2m100-418m","threads":threads,"status":"available",
        "required_disk_gb":6,
        "reason":"M2M100 418M wuxuu taageeraa Soomaali, Ingiriisi iyo Carabi, wuxuuna leeyahay MIT License. Xawaaraha waxaa lagu waafajiyey CPU iyo RAM. GPU waa la aqoonsaday, CPU-na waa habka la hubo ee qalabyo badan."}
