import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

caminho_base = Path(__file__).parent
caminho_saida = caminho_base / "dados.csv"

df = pd.read_csv(caminho_saida)

df["data"] = pd.to_datetime(df["data"])
df = df.set_index("data")

intervalos = df.index.to_series().diff()
print(intervalos[intervalos > pd.Timedelta("15min")])

print(df.resample("D").size())

fig, axes = plt.subplots(3,1, figsize=(12,8), sharex=True)
porcentagens = ['cpu_pct', 'memoria_pct', 'disco_pct']
titulos = ['Uso da CPU', 'Uso da memoria', 'Uso do disco']
for i, (porcentagem, titulo) in enumerate(zip(porcentagens, titulos), start=0):
    df.plot(y=porcentagem, kind='line', ax=axes[i], marker='.', linestyle='none', legend=False)
    axes[i].set_title(titulo)
    axes[i].set_xlabel('Data')
    axes[i].set_ylabel('%')
    axes[i].set_ylim(0, 100)

plt.tight_layout()

plt.show()