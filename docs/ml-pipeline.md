# Pipeline de ML — como correr e o que mede

Tudo a partir de `backend/`, com o `.venv` activo. Dados: simulados (ver `limitacoes.md`).

```bash
python -m ml.train --seeds 20 --split fiber         # avaliação por fibra (20 divisões)
python -m ml.train --seeds 20 --split fiber_time    # avaliação por fibra E data, com embargo de H dias
python -m ml.compare --split fiber                  # diferenças pareadas, IC 95% e vitórias por divisão
python -m ml.compare --split fiber_time
python -m ml.train --final xgboost --skip-eval      # treina em todas as fibras, calibra e grava o modelo
```
Saídas em `ml/artifacts/` (`results_*.csv`, `comparison_*.txt`, `model_xgboost.joblib/.json`, `importance_xgboost.csv`).

## Método
- **Alvo:** `failure_within_h` = 1 se a fibra falha nos próximos H dias (H=7). Linhas da própria falha são removidas.
- **Características causais** (`ml/features.py`): cada linha só usa o passado da sua fibra; referência = mediana das
  primeiras 10 medições vistas até aí; tendências em janelas de tempo (7 e 14 dias). Excluídas por defeito
  `fiber_length_km` e `n_obs` (atalhos que identificam a fibra/momento). `fiber_id`, `timestamp` e `gt_*` nunca entram.
- **Divisão:** por fibra (estratificada pela fibra ter ou não falha); em `fiber_time`, treino só até (corte − H) e teste
  só depois do corte.
- **Limiares só com treino:** previsões fora-da-dobra por fibra (4 dobras) → limiar de F1 máximo, e limiar a igual taxa
  de falsos alarmes das regras (linhas `modelo@FA_regras`).
- **Calibração:** regressão isotónica nas previsões fora-da-dobra. Mede-se Brier e ECE no teste.
- **Referência (H2):** `ml/models/baseline.py` (limiares + tendência), avaliada medição a medição sem olhar o futuro.
  Alerta das regras = nível `high` ou `failed`.

## Métricas
- Por medição: precisão, recall, F1, AUC-PR (acurácia não é usada: positivos ≈ 1,4%).
- Por alerta: **detect_rate** (falhas com algum alerta nos 30 dias anteriores), **lead_median_days** (antecedência do
  1.º alerta), **fa_fiber_rate** (fibras sem falha que alguma vez dispararam), **fa_per_1000_rows**.
- Calibração: **brier**, **ece**.
- A precisão por medição penaliza avisos muito antecipados (só os últimos H dias contam como positivos): ler sempre
  junto com as métricas por alerta.

## Ligar à API
`backend/.env`: `RISK_METHOD=ml_model` (e `MODEL_NAME=xgboost`). Sem modelo, com horizonte diferente ou com erro,
a API volta sozinha às regras (aviso no log). Fibras em `failed` mantêm sempre o resultado das regras.
