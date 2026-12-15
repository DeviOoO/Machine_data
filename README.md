# Machine Data: manutenção preditiva para laboratório de informática

Projeto pessoal de ciência de dados que coleta automaticamente métricas de hardware dos PCs de um laboratório de informática, guarda o histórico e o analisa, com o objetivo de **antecipar quais máquinas têm mais chance de apresentar problemas**.

> **Status:** em desenvolvimento. A coleta e a análise básica já funcionam; SMART, expansão para várias máquinas e Machine Learning ainda estão no roteiro (veja [Estado atual](#estado-atual)).

> **Aviso sobre os dados:** os dados reais do laboratório **não fazem parte deste repositório**. Tudo o que é versionado aqui é simulado (`dados_exemplo.csv`, gerado por `gerador.py`). Nomes de máquinas, caminhos de rede e números de série nunca entram no código nem nos exemplos.

## O problema

Em um laboratório com muitos computadores, os defeitos costumam ser descobertos só depois que a máquina falha: disco cheio ou com problemas, travamentos, desligamentos inesperados. A proposta é coletar dados continuamente, entender o comportamento "normal" de cada máquina e, com o tempo, apontar as que fogem desse padrão.

## O que o projeto coleta

Apenas **métricas de hardware**. Nada sobre usuários, arquivos ou o que está sendo executado.

| Coluna | Descrição |
|---|---|
| `maquina` | hostname (anonimizado nos exemplos) |
| `cpu_pct` | uso de CPU, amostra de 1 segundo (`psutil.cpu_percent`) |
| `memoria_pct` | uso de memória (`virtual_memory().percent`) |
| `disco_pct` | uso do disco `C:` |
| `boot_time` | horário da última inicialização |
| `data` | data e hora da leitura, no horário local |

Em desenvolvimento: saúde dos discos via SMART (`smartctl`) e, se viável, temperatura.

## Arquitetura

```
PCs do laboratório
  coletor.py (a cada poucos minutos) + coletor_smart.py (1x por hora/dia)
        |
        |-- v1: grava dados_<hostname>.csv em pasta de rede (UNC)
        |-- v2 (opcional): POST em API FastAPI -> PostgreSQL (Docker Compose)
        v
Análise (leitor.py / notebooks: pandas, matplotlib, scikit-learn)
  sessões, cobertura, gráficos por máquina, anomalias, modelo de previsão
```

- **Coletor** (`psutil`): roda no Agendador de Tarefas do Windows com `pythonw.exe` (sem janela). Erros vão para `erros.log` via `logging`.
- **Coletor SMART** (biblioteca [pySMART](https://pypi.org/project/pySMART/), que usa o `smartctl` do smartmontools por baixo): saúde dos discos, em arquivo separado (`smart.csv`).
- **Análise** (pandas, matplotlib): sessões, cobertura da coleta e gráficos.
- **ML** (scikit-learn): começa com detecção de anomalias (Isolation Forest); um classificador só será treinado se houver falhas rotuladas suficientes.

### Conceitos da análise

- **Sessão:** conjunto de leituras seguidas, separado de outro por um intervalo maior que 3 horas. Corresponde a um período com o PC ligado e o coletor rodando.
- **Cobertura:** leituras reais ÷ leituras esperadas (duração ÷ cadência + 1). Perto de 100% é saudável; abaixo disso, houve leituras perdidas; acima, execuções duplicadas.

## Decisões de projeto

| Decisão | Motivo |
|---|---|
| Script Python agendado, sem agente pesado | Discos pequenos (120 GB) e quase cheios |
| Um CSV por máquina na v1 | Evita dois PCs escrevendo no mesmo arquivo |
| Caminho de rede em UNC, nunca letra de unidade | Tarefas sem usuário logado não enxergam unidades mapeadas |
| Caminhos do ambiente em `config.json` (fora do git) | Não versionar informações do ambiente |
| Sem banco de dados hospedado fora da rede do trabalho | Dados do laboratório não devem sair da rede sem autorização |
| PostgreSQL na v2, API e banco juntos | Padrão de mercado; evita atravessar a internet entre API e banco |
| SQLite nunca em pasta de rede com vários escritores | Bloqueio de arquivo costuma falhar |
| Docker apenas no servidor da v2 | Dentro de um container o `psutil` mediria a VM, não o PC |
| SMART via pySMART em vez de `subprocess` + `smartctl --json` | Código mais simples; a biblioteca trata a chamada e a leitura dos dados (o smartmontools continua necessário) |
| Distribuição com PyInstaller + script PowerShell | Os PCs não precisam ter Python instalado |
| Desenvolver com dados simulados | Dados reais não saem do trabalho |

## Estrutura do repositório

```
coletor.py          coleta principal (agendada)
coletor_smart.py    protótipo da coleta SMART (pySMART)
leitor.py           análise: sessões, cobertura, gráficos
gerador.py          gera dados_exemplo.csv (simulado)
dados_exemplo.csv   único CSV versionado (simulado)
config.exemplo.json modelo de configuração (config.json fica fora do git)
```

Ignorados pelo git: `dados.csv`, `dados_antigo.csv`, `erros.log`, `config.json`, `.venv/`.

## Como rodar com os dados de exemplo

> Esta seção será finalizada quando o `gerador.py`, o `requirements.txt` do leitor e o parâmetro de arquivo do `leitor.py` estiverem prontos.

```bash
git clone <url-do-repositorio>
cd Machine_data
python -m venv .venv
.venv\Scripts\activate
pip install pandas matplotlib numpy   # será substituído por requirements.txt
python leitor.py                      # usará o dados_exemplo.csv por padrão
```

Requisitos: Windows, Python 3.14. Para o coletor SMART, é preciso ter o [smartmontools](https://www.smartmontools.org/) instalado (o pySMART depende do `smartctl`) e executar com privilégio de administrador.

## Estado atual

**Concluído**

- Coletor com `psutil`, tratamento de erros, `logging` e agendamento no Windows
- Leitor com cálculo de sessões e cobertura e gráficos de CPU, memória e disco
- Fluxo de trabalho com Git (branches)

**Em andamento**

- Gerador de dados simulados (`gerador.py`)
- Coletor SMART com pySMART (`coletor_smart.py`): já grava o `smart.csv` em testes; faltam tarefa agendada própria, listar todos os discos (`DeviceList`) e tratar discos NVMe
- Experimento de temperatura

**Próximas etapas** (detalhes no roteiro do projeto)

1. Definir a cadência definitiva da coleta (10 ou 15 minutos)
2. Expandir para o restante do laboratório (v1, com autorização da coordenação)
3. Registro de falhas com causa classificada (os "rótulos" para o modelo)
4. Machine Learning: linha de base com regras simples, Isolation Forest e, se houver dados, classificador com validação temporal
5. Painel e, opcionalmente, v2 com API e banco de dados

## Limitações conhecidas

- O número de falhas reais de um laboratório pode ser pequeno. Se for, o resultado mais valioso será o pipeline de coleta confiável, os alertas de anomalia e as análises, e não um classificador.
- `psutil.sensors_temperatures()` não existe no Windows; a leitura de temperatura depende de ferramentas externas (como o LibreHardwareMonitor) e ainda está em teste.
- Com a Inicialização Rápida do Windows, "desligar" pode não zerar o uptime, o que afeta a detecção de reinicializações.
- Os primeiros dias de coleta (fase de testes) têm cadência irregular e são tratados à parte.

## Privacidade

- Apenas métricas de hardware são coletadas.
- Dados reais, logs e configurações do ambiente não são versionados.
- A instalação em outras máquinas e qualquer saída de dados da rede dependem de autorização da coordenação/TI.

## Tecnologias

Python · psutil · pandas · matplotlib · NumPy · scikit-learn (planejado) · pySMART · smartmontools · Agendador de Tarefas do Windows · PyInstaller e PowerShell (distribuição, planejado) · FastAPI, PostgreSQL (v2, opcional)
