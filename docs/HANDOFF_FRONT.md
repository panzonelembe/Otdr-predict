# OTDR Predict — guia rápido para quem faz o front

**Atenção: todos os dados são SIMULADOS.** O painel tem de mostrar sempre o banner de `GET /meta` (`warning`).

## 1. Pôr a API a correr (Linux/macOS)
```bash
cd otdr-predict
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r backend/requirements.txt          # ~1 GB (inclui XGBoost)
cd backend
[ -f .env ] || cp .env.example .env
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Windows (PowerShell): `py -3.10 -m venv .venv; .venv\Scripts\Activate.ps1; python -m pip install -r backend\requirements.txt; cd backend; copy .env.example .env; python -m uvicorn app.main:app --port 8000`

Abrir `http://127.0.0.1:8000/docs` (documentação interactiva) e `http://127.0.0.1:8000/health` (deve dar `{"status":"ok"}`).
O primeiro pedido a `/fibers` demora alguns segundos (calcula o risco de todas as fibras); os seguintes são rápidos.

## 2. Ficheiros que interessam
| Ficheiro | Para quê |
|---|---|
| `docs/api-contrato.md` | **Leitura obrigatória.** Rotas, tipos TypeScript, exemplos e armadilhas. |
| `docs/mock/` | JSON reais da API para o modo mock (`NEXT_PUBLIC_USE_MOCK=true`). |
| `http://127.0.0.1:8000/openapi.json` | Gerar os tipos (ex.: `openapi-typescript`). |
| `docs/verificacao-api.md` | Relatório da última verificação completa da API. |

## 3. Notas rápidas
- Só há pedidos `GET`. Sem autenticação (fase seguinte).
- CORS aceita `http://localhost:3000` e `http://127.0.0.1:3000`. Outra origem: `CORS_ORIGINS` no `backend/.env`.
- A pré-visualização do v0 na nuvem não alcança o `localhost`: usar o mock até correr localmente.
- `score` só é probabilidade quando `method === "ml_model"` (mostrar "%"); com `rules` é um índice.
- Rever a API a qualquer momento: `cd backend && python scripts/verify_api.py --expect-method ml_model`.

## 4. Ligar o modelo de IA
O `.env.example` arranca em modo regras. Para usar o modelo de IA, em `backend/.env` ponha `RISK_METHOD=ml_model`
e reinicie a API. Confirme com `curl http://127.0.0.1:8000/fibers/F120/risk` (deve dizer `"method":"ml_model"`).
