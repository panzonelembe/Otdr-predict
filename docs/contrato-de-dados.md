# Contrato de dados — uma linha = uma medição OTDR de uma fibra num dia

Este é o formato ÚNICO que o resto do sistema (pré-processamento, modelos, API, painel) espera.
O simulador escreve neste formato; os dados reais terão de ser convertidos para ele
(em `backend/ml/sources/real.py`). Assim, trocar de simulado para real só mexe na fonte.

## Colunas (entram no sistema)

| Coluna | Tipo | Unidade | Descrição |
|---|---|---|---|
| `fiber_id` | texto | — | Código **anónimo e fixo** da fibra/ponto (ex.: F001). Nunca muda. |
| `timestamp` | texto ISO | — | Data e hora da medição (`2026-01-01T03:00:00`). |
| `fiber_length_km` | número | km | Comprimento do enlace (o OTDR dá-o pelo fim da fibra). |
| `wavelength_nm` | inteiro | nm | Comprimento de onda da medição. |
| `pulse_ns` | inteiro | ns | Largura do pulso. Mudanças aqui alteram o traço sem a fibra ter mudado. |
| `snr_db` | número | dB | Qualidade do sinal da medição. |
| `total_loss_db` | número | dB | Perda total do enlace. |
| `n_events` | inteiro | — | Nº de eventos detectados (conectores, emendas, anomalias). |
| `max_event_loss_db` | número | dB | Maior perda individual entre os eventos. |
| `max_reflectance_db` | número | dB | Reflectância do evento mais reflectivo (mais perto de 0 = mais reflexão). Vazio se não houve eventos. |
| `event_position_m` | número | m | Distância do evento dominante. |
| `event_type` | texto | — | `normal`, `fiber_tapping`, `bad_splice`, `bending_event`, `dirty_connector`, `fiber_cut`. |
| `failure_within_h` | 0/1 | — | **Alvo da previsão**: 1 se a fibra falha nos próximos H dias (H em `synthetic_meta.json`). |

## Colunas só de verificação (`gt_*`) — NUNCA usar como entrada do modelo

`gt_scenario`, `gt_days_to_failure`, `gt_is_failure_row`. Existem só porque no simulador sabemos a verdade.
Em dados reais não existem; usá-las no treino seria batota (fuga de informação).

## Regras de uso

1. **Dividir treino/teste por fibra e por data**, nunca por linha. Nenhuma fibra aparece nos dois lados.
2. **Remover as linhas com `gt_is_failure_row == 1`** do treino: a fibra já falhou, não há nada a prever.
   (Em dados reais, filtrar medições feitas depois do registo da avaria.)
3. Não usar acurácia como métrica: os positivos são raros (~1–2% das linhas). Usar recall, precisão,
   F1, AUC-PR e antecedência do alerta.
4. Comparar sempre com a referência simples de limiares fixos.

## Para converter dados reais

Cada medição real tem de ser reduzida a estas colunas. Se os dados vierem em ficheiros `.sor`,
os campos saem da tabela de eventos do ficheiro. Se faltar alguma coluna, dizer-me antes de adaptar.
O que não pode faltar: `fiber_id` anónimo e estável, `timestamp`, e o registo de avarias com datas.
