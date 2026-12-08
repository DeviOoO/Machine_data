"""
Gerador de dados SIMULADOS para o projeto de manutenção preditiva.

Gera um CSV com o mesmo formato do coletor, para desenvolver e testar o leitor.

IMPORTANTE: grava SEMPRE em dados_exemplo.csv. Nunca troque o destino para
dados.csv, que é o arquivo real do coletor (um erro aqui sobrescreveria o histórico).
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEMENTE = 42                      # semente fixa: o arquivo gerado é sempre o mesmo
MAQUINA = "PC-EXEMPLO-01"         # nome fictício
CADENCIA = pd.Timedelta("5min")   # intervalo entre leituras
FORMATO_DATA = "%Y-%m-%d %H:%M:%S"
COLUNAS = ["maquina", "cpu_pct", "memoria_pct", "disco_pct", "boot_time", "data"]
ARQUIVO_SAIDA = Path(__file__).parent / "dados_exemplo.csv"


def gerar_sessao(rng, inicio, duracao, disco_base=86.5):
    """Gera as leituras de UMA sessão (PC ligado, coletor rodando)."""
    n = int(duracao / CADENCIA) + 1
    horarios = pd.date_range(inicio, periods=n, freq=CADENCIA)
    # TODO 1: somar alguns segundos aleatórios a cada horário (os reais não caem
    #         exatamente em :00). Dica: rng.integers + pd.to_timedelta(..., unit="s")

    # TODO 2: a CPU abaixo é ruído puro. Deixe-a mais realista:
    #         - valores vizinhos parecidos (média móvel: Series.rolling(...).mean())
    #         - primeiras leituras da sessão perto de 90-100% (assinatura do boot)
    cpu = np.clip(rng.exponential(8, size=n), 0, 100)

    # TODO 3: a memória abaixo sobe em linha reta. Nos dados reais ela sobe rápido
    #         logo após o boot e depois estabiliza (curva que satura).
    #         Dica: np.exp(-t / tau)
    memoria = np.clip(np.linspace(45, 85, n) + rng.normal(0, 2, n), 0, 100)

    disco = disco_base + rng.normal(0, 0.05, n)

    # o boot aconteceu alguns minutos antes da primeira leitura
    boot_time = inicio - pd.Timedelta(minutes=int(rng.integers(2, 10)))

    return pd.DataFrame({
        "maquina": MAQUINA,
        "cpu_pct": cpu.round(1),
        "memoria_pct": memoria.round(1),
        "disco_pct": disco.round(1),
        "boot_time": boot_time,
        "data": horarios,
    })


def montar_agenda(rng, primeiro_dia, n_dias):
    """Devolve uma lista de (inicio, duracao), uma sessão por dia, sem domingos."""
    agenda = []
    for i in range(n_dias):
        dia = primeiro_dia + pd.Timedelta(days=i)
        if dia.weekday() == 6:  # domingo
            continue
        hora = int(rng.integers(7, 13))
        minuto = int(rng.integers(0, 60))
        inicio = dia + pd.Timedelta(hours=hora, minutes=minuto)
        duracao = pd.Timedelta(hours=float(rng.uniform(4, 8)))
        agenda.append((inicio, duracao))
    return agenda


def main():
    rng = np.random.default_rng(SEMENTE)
    agenda = montar_agenda(rng, pd.Timestamp("2026-11-02"), n_dias=14)

    # TODO 4: o disco_base é o mesmo em todas as sessões. Faça-o crescer bem
    #         devagar de um dia para o outro (ex.: +0.03 por dia).

    # TODO 5: inclua casos difíceis de propósito, anotando o que você colocou
    #         (assim você tem um gabarito para testar o calcular_sessoes):
    #         - um dia sem coleta (remova um item da agenda)
    #         - uma sessão curta de teste (poucas leituras)
    #         - um dia com execuções duplicadas (pares de leituras 13 + 2 min)

    sessoes = [gerar_sessao(rng, inicio, duracao) for inicio, duracao in agenda]
    df = pd.concat(sessoes, ignore_index=True).sort_values("data")

    df["data"] = df["data"].dt.strftime(FORMATO_DATA)
    df["boot_time"] = df["boot_time"].dt.strftime(FORMATO_DATA)
    df[COLUNAS].to_csv(ARQUIVO_SAIDA, index=False)
    print(f"{len(df)} linhas gravadas em {ARQUIVO_SAIDA.name}")


if __name__ == "__main__":
    main()