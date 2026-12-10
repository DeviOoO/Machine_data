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

sda = None

try:
    sda = Device('/dev/sda')
except FileNotFoundError:
    logging.exception("Smartctl não instalado na máquina")

if sda is not None:
    if (sda.is_ssd is True) or (
    (sda.dev_interface is not None) and ('nvme' in sda.dev_interface)):
        # --- SSD ---
        print(f"[SSD] {sda.model} | Saúde: {sda.assessment}")
        if sda.assessment != 'PASS':
            print(f"Alertas: {sda.messages}")

        for attr in sda.attributes:
            if attr and attr.name in ('Wear_Leveling_Count',
                                  'Media_Wearout_Indicator',
                                  'Available_Spare',
                                  'Percentage_Used'):
                print(f"  {attr.name}: {attr.raw}")

    elif sda.is_ssd is False:
    # --- HDD ---
        print(f"[HDD] {sda.model} | Saúde: {sda.assessment}")
        if sda.assessment != 'PASS':
            print(f"Alertas: {sda.messages}")
        # Atributos críticos de HDD
        for attr in sda.attributes:
            if attr and attr.name in ('Reallocated_Sector_Ct',
                                    'Current_Pending_Sector',
                                    'Spin_Retry_Count',
                                    'Seek_Error_Rate'):
                print(f"  {attr.name}: {attr.raw}")

    else:
        # is_ssd é None (ex: NVMe sem "Rotation Rate" no output)
        if sda.dev_interface is not None and 'nvme' in sda.dev_interface:
            print(f"[NVMe] {sda.model} | Saúde: {sda.assessment}")
        else:
            print(f"[Desconhecido] {sda.model} | {sda.interface}")