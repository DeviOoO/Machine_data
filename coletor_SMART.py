import csv
import logging
import socket
import sys
from datetime import datetime
from pathlib import Path

from pySMART import Device

caminho_base = Path(__file__).parent
caminho_saida = caminho_base / "smart.csv"
caminho_log = caminho_base / "erros.log"

logging.basicConfig(filename=caminho_log,
                    level=logging.ERROR,
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    encoding="utf-8")

# número do atributo SMART -> nome da coluna no CSV
ATRIBUTOS = {5: "realocados", 9: "horas_ligado", 12: "ciclos_energia",
             197: "pendentes", 198: "incorrigiveis"}

CAMPOS = (["data", "maquina", "dispositivo", "tipo", "modelo", "saude",
           "alertas", "temperatura"] + list(ATRIBUTOS.values()))


def descobrir_tipo(disco):
    interface = (disco.dev_interface or "").lower()
    if "nvme" in interface:
        return "NVMe"
    if disco.is_ssd is True:
        return "SSD"
    if disco.is_ssd is False:
        return "HDD"
    return "desconhecido"


def ler_disco(dispositivo):
    """Devolve um dicionário plano com os dados do disco, ou None se a leitura falhar."""
    try:
        disco = Device(dispositivo)
    except Exception:
        logging.exception("Falha ao abrir %s", dispositivo)
        return None

    if not disco.model or not disco.assessment:
        logging.error("Leitura incompleta de %s (verifique a permissão de administrador)",
                      dispositivo)
        return None

    tipo = descobrir_tipo(disco)
    if tipo == "desconhecido":
        logging.error("Tipo de disco não identificado em %s", dispositivo)

    # só preenche os alertas quando a saúde não é PASS
    alertas = None
    if disco.assessment != "PASS":
        alertas = "; ".join(str(m) for m in (disco.messages or []))

    dados = {
        "dispositivo": dispositivo,
        "tipo": tipo,
        "modelo": disco.model,
        "saude": disco.assessment,
        "alertas": alertas,
        "temperatura": disco.temperature,
    }

    # uma coluna por atributo (None quando o disco não reporta)
    dados.update({coluna: None for coluna in ATRIBUTOS.values()})
    for attr in disco.attributes:
        if attr and attr.num in ATRIBUTOS:
            dados[ATRIBUTOS[attr.num]] = attr.raw_int

    return dados


try:
    dados = ler_disco("/dev/sda")
    if dados is None:
        sys.exit(1)  # o Agendador passa a mostrar a execução como falha

    dados["data"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dados["maquina"] = socket.gethostname()
    
    arquivo_existia = caminho_saida.exists()
    with open(caminho_saida, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=CAMPOS)
        if not arquivo_existia:
            writer.writeheader()
        writer.writerow(dados)
except Exception:
    logging.exception("Falha ao registrar a saúde do disco")