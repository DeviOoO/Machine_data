import psutil as ps
from datetime import datetime
import socket
import csv
from pathlib import Path
import logging


def info():
    cpu = ps.cpu_percent(interval=1)
    mem = ps.virtual_memory()
    disk = ps.disk_usage("C:\\")
    return cpu, mem.percent, disk.percent

caminho_base = Path(__file__).parent
caminho_saida = caminho_base / "dados.csv"
caminho_log = caminho_base / "erros.log"

logging.basicConfig(filename=caminho_log,
                    level=logging.ERROR,
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    encoding="utf-8")


try: 
    cpu, memoria, disco = info()
    hostname = socket.gethostname()
    momento = datetime.now().strftime(r"%Y-%m-%d %H:%M:%S")

    if caminho_saida.exists():
        with open(caminho_saida,'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile, delimiter=',',
                                quoting=csv.QUOTE_MINIMAL)
            writer.writerow([f"{hostname}"] + [f"{cpu}"] + [f"{memoria}"] + [f"{disco}"] + [f"{momento}"])

    else:
        with open(caminho_saida,'w', newline='', encoding='utf-8') as csvfile:
            campos = ['maquina', 'cpu_pct', 'memoria_pct', 'disco_pct', 'data']
            writer = csv.DictWriter(csvfile, fieldnames=campos)

            writer.writeheader()
            writer.writerow({'maquina':f"{hostname}",  'cpu_pct':f"{cpu}",  'memoria_pct':f"{memoria}",  'disco_pct':f"{disco}",  'data':f"{momento}"})
except Exception:
    logging.exception("Falha ao catálogar o estado da máquina")