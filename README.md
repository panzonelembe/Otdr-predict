# OTDR Predict

API local para acompanhar medições OTDR, atribuir risco por regras e gerar alertas. Projeto de dissertação.

> **Os dados actuais são SIMULADOS.** Mostram que o método funciona, não o desempenho em redes reais
> (ver `docs/limitacoes.md`). A API avisa isso em `GET /meta`.

## Pré-requisitos

- Python 3.10 ou superior (validado com Python 3.10.12), pip e suporte a `venv`.
- Cerca de 1 GB livre para as dependências de ML, incluindo XGBoost.
- Dependências oficiais e versões diretas testadas: `backend/requirements.txt`.

## Preparar o ambiente

Execute os comandos a partir da raiz. O ambiente virtual fica em `.venv/`.

### Linux e macOS

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
if [[ ! -f backend/.env ]]; then cp backend/.env.example backend/.env; fi
```

### Windows PowerShell

```powershell
py -3.10 --version
py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
if (!(Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
```

Se a ativação no PowerShell for bloqueada, use `.venv\Scripts\python.exe` diretamente. As variáveis em `backend/.env` são opcionais; `DATA_SOURCE=synthetic` é o padrão. `DATA_SOURCE=real` apenas procura uma SQLite existente: a ingestão real ainda não está implementada. Não versionize o `.env` local.

## Dados e testes

O CSV sintético já está em `data/synthetic/`. A primeira rota que consulta dados cria `data/synthetic/otdr.sqlite` a partir do CSV; a base é reconstruída quando o CSV fica mais recente. Não é necessário regenerar o dataset.

Os comandos de teste e os módulos `app`/`ml` são executados a partir de `backend/`:

```bash
cd backend
python -m pip check
python -m pytest -q
```

Para gerar deliberadamente outro dataset (substitui os ficheiros sintéticos de destino), a partir de `backend/`:

```bash
python -m ml.simulator.generate --fibers 300 --horizon 14 --seed 7
```

## Iniciar a API

Com `.venv` ativo e a partir da raiz:

```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API: <http://127.0.0.1:8000> · Health: <http://127.0.0.1:8000/health> · OpenAPI: <http://127.0.0.1:8000/docs> · Esquema: <http://127.0.0.1:8000/openapi.json>.

## Problemas frequentes

- **`No module named venv`:** em Debian/Ubuntu, instale `python3-venv` (ou o pacote da versão de Python escolhida) e crie novamente o ambiente.
- **`No module named app` ou `No module named ml`:** execute testes, simulador e Uvicorn a partir de `backend/`.
- **A API não encontra dados:** confirme `DATA_SOURCE=synthetic` e `data/synthetic/synthetic_measurements.csv`; consulte `GET /meta` para o diagnóstico.
- **A porta 8000 está ocupada:** use `--port 8001` e acesse o novo endereço.
- **O PowerShell bloqueia a ativação:** invoque `.venv\Scripts\python.exe` diretamente ou siga a política de desenvolvimento da organização.

## Endpoints

| Rota | O que devolve |
|---|---|
| `GET /health` | API de pé |
| `GET /meta` | origem dos dados, se são simulados (banner), resumo do dataset |
| `GET /fibers` | lista com risco; filtros `q`, `level`, `event_type`; `sort`, `limit`, `offset`; `counts` por nível |
| `GET /fibers/{id}` | resumo de uma fibra |
| `GET /fibers/{id}/measurements` | histórico (`start`, `end`, `limit`) |
| `GET /fibers/{id}/risk` | nível, índice, motivos e métricas |
| `GET /alerts` | alertas activos (fibras medidas nos últimos `ALERT_WINDOW_DAYS` dias) |

## Estrutura

- `backend/app/`: API (FastAPI). `config.py` (DATA_SOURCE), `db.py` (SQLite), `deps.py`, `schemas.py`, `routes/`.
- `backend/ml/simulator/`: gerador do dataset sintético; **todos os pressupostos em `params.py`**.
- `backend/ml/models/baseline.py`: risco por regras (referência para comparar com a IA).
- `docs/contrato-de-dados.md`: formato único de medição para a futura ingestão de dados reais.

## Estado

**Implementado:** simulador, API, risco por regras, alertas e testes automatizados.
**Por fazer:** modelo treinado e avaliação, ingestão de medições reais, diagnóstico com o dataset público,
frontend e autenticação (necessária antes de expor dados reais).
