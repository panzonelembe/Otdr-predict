# Mocks gerados pela API real

Gerados por `backend/scripts/verify_api.py --export-mocks`. Dados SIMULADOS.

- `meta.json`, `fibers.json` (lista completa), `alerts.json`, `openapi.json`
- `fiber/<ID>.json`, `.measurements.json`, `.risk.json` para: F172, F107, F120, F162, F145, F045, F056, F001

Para o modo mock do front (`NEXT_PUBLIC_USE_MOCK=true`): cada rota lê o ficheiro correspondente; para fibras sem ficheiro usar uma das listadas.
