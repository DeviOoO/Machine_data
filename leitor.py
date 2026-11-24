import pandas as pd
from pathlib import Path

caminho_base = Path(__file__).parent
caminho_saida = caminho_base / "dados.csv"

df = pd.read_csv(caminho_saida)

df["data"] = pd.to_datetime(df["data"])

print(df.describe())