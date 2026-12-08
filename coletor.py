import psutil as ps
from datetime import datetime
import socket
import csv
from pathlib import Path
import logging

caminho_base = Path(__file__).parent
caminho_saida = caminho_base / "dados.csv"
caminho_log = caminho_base / "erros.log"


def info():
    """Coleta as informações de % de uso de CPU, %de uso de RAM, % De ocupação do disco
       e ultimo boot da máquina."""
    cpu = ps.cpu_percent(interval=1)
    mem = ps.virtual_memory()
    disk = ps.disk_usage("C:\\")
    boot_time = datetime.fromtimestamp(ps.boot_time()).strftime(r"%Y-%m-%d %H:%M:%S")
    return cpu, mem.percent, disk.percent, boot_time


logging.basicConfig(filename=caminho_log,
                    level=logging.ERROR,
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    encoding="utf-8")


try: 
    cpu, memoria, disco, boot_time = info()
    hostname = socket.gethostname()
    momento = datetime.now().strftime(r"%Y-%m-%d %H:%M:%S")
    arquivo_existe = caminho_saida.exists()

    with open(caminho_saida,'a', newline='', encoding='utf-8') as csvfile:
        campos = ['maquina', 'cpu_pct', 'memoria_pct', 'disco_pct', 'boot_time', 'data']
        writer = csv.DictWriter(csvfile, fieldnames=campos)
        if not arquivo_existe:
            writer.writeheader()
        writer.writerow({'maquina':hostname,  'cpu_pct':cpu,  'memoria_pct':memoria,  'disco_pct':disco,'boot_time':boot_time,  'data':momento})
except Exception:
    logging.exception("Falha ao catalogar o estado da máquina")