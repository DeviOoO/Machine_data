import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

def carregar_dados(nome_arquivo):
    caminho_base = Path(__file__).parent
    caminho_saida = caminho_base / nome_arquivo

    df = pd.read_csv(caminho_saida)
    return df

def calcular_sessoes(df):
    intervalos = df.index.to_series().diff()
    buraco = intervalos > pd.Timedelta("3h")
    sessao = buraco.cumsum()
    df["sessao"] = sessao

    intervalos_internos = intervalos.mask(buraco)
    tipico = intervalos_internos.groupby(sessao).median()

    tabela = df.reset_index().groupby("sessao")["data"].agg(inicio="min",fim="max",leituras="count")
    tabela["duracao"] = tabela["fim"] - tabela["inicio"]
    tabela["tipico"] = tipico
    tabela["esperado"] = (tabela["duracao"] / tabela["tipico"]) + 1
    tabela["cobertura_pct"] = ((tabela["leituras"] / tabela["esperado"]) * 100).round(2)
    return df,tabela

def plotar(df):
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

antigo = carregar_dados("dados_antigo.csv")
novo = carregar_dados("dados.csv")

df = pd.concat([antigo, novo], ignore_index=True)
df["data"] = pd.to_datetime(df["data"])
df["boot_time"] = pd.to_datetime(df["boot_time"])
df = df.set_index("data")
df = df.sort_index()

df, tabela = calcular_sessoes(df)
print(tabela)

plotar(df)