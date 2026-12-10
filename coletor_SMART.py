import subprocess
import json
import shutil
import logging
from pathlib import Path
from pySMART import Device

caminho_base = Path(__file__).parent
caminho_log = caminho_base / "erros.log"
logging.basicConfig(filename=caminho_log,
                    level=logging.ERROR,
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    encoding="utf-8")




def coletar_dados_smart(device: str, smartctl) -> dict:
    result = subprocess.run(
        [smartctl, "-a", "-j", device],
        capture_output=True, text=True, timeout=30, 
        creationflags=subprocess.CREATE_NO_WINDOW, stdin=subprocess.DEVNULL)
    return json.loads(result.stdout)

data_SMART = None

try:
    smartctl = shutil.which("smartctl")
    if smartctl is None:
        raise RuntimeError("smartctl não encontrado no PATH")
    data_SMART = coletar_dados_smart(r"/dev/sda", smartctl)
except Exception:
    logging.exception("Falha ao coletar dados SMART")

if data_SMART is not None:
    status = data_SMART["smartctl"]["exit_status"]

    if status & 0b111:   # bits 0 a 2: não conseguiu ler o disco
        logging.error("smartctl falhou (status %s): %s", status, data_SMART["smartctl"].get("messages"))