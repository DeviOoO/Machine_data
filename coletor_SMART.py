import subprocess
import json
import shutil
import sys

if shutil.which("smartctl") is None:
    raise FileNotFoundError("smartctl não encontrado no PATH. Verifique a instalação.")   
else:
    SMARTCTL = r"C:\Program Files\smartmontools\bin\smartctl.exe"

def coletar_dados_smart(device: str) -> dict:
    result = subprocess.run(
        [SMARTCTL, "-a", "-j", device],
        capture_output=True, text=True, timeout=30
    )
    return json.loads(result.stdout)

data_SMART = coletar_dados_smart(r"/dev/sda")
print(data_SMART["model_name"])