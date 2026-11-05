# Relatório técnico para o Capítulo III — Metodologia

**Projeto:** OTDR Predict  
**Base do relatório:** inspeção dos ficheiros do repositório, CSV e metadata sintéticos, artefactos de avaliação/modelo e execução da suite Python de testes.  
**Nota de rigor:** os resultados abaixo são de dados simulados. Não são evidência de desempenho em redes reais. As afirmações sem suporte documental ou executável são marcadas como **NÃO ENCONTRADO NO PROJETO**.

## 0. VISÃO GERAL DO PROJETO

### Objetivo e problema

O OTDR Predict é uma aplicação local de monitorização de fibras ópticas a partir de medições OTDR. O sistema organiza o histórico por fibra, identifica tipos de evento, calcula níveis de risco e produz alertas. O objetivo metodológico é avaliar se um classificador consegue antecipar falhas, no horizonte de sete dias configurado no dataset, e compará-lo com uma referência baseada em regras. A API descreve o produto como diagnóstico e previsão de falhas; o README caracteriza-o como projeto de dissertação. Fontes: [README.md](README.md#L1-L5), [backend/app/main.py](backend/app/main.py), [backend/ml/models/baseline.py](backend/ml/models/baseline.py).

O projeto assinala expressamente que os dados correntes são simulados e que os resultados demonstram o funcionamento do método, não o desempenho numa rede real. A ingestão de dados reais ainda não está implementada. Fonte: [README.md](README.md#L5-L6), [docs/limitacoes.md](docs/limitacoes.md#L3-L4).

### Utilizadores e beneficiários

A interface apresenta dashboard, inventário de fibras, detalhe histórico e centro de alertas. A API fornece razões em português destinadas a apoiar a interpretação técnica. Isso aponta para técnicos/operadores de telecomunicações como utilizadores pretendidos, mas a identificação formal dos perfis, organização beneficiária ou processo operacional é **NÃO ENCONTRADO NO PROJETO**. Fontes: [docs/api-contrato.md](docs/api-contrato.md), [otdr-predict-front/components/methodology/methodology.tsx](otdr-predict-front/components/methodology/methodology.tsx).

### Estrutura resumida

```text
.
├── README.md                         # instalação, execução, rotas e estado declarado
├── data/synthetic/                   # CSV sintético e metadata do simulador
├── backend/
│   ├── app/                           # API FastAPI, configuração, SQLite, schemas e rotas
│   ├── ml/                            # simulador, features, splits, treino, avaliação e serving
│   │   ├── artifacts/                 # métricas, comparações, importância e modelo XGBoost
│   │   ├── models/                    # baseline de risco por regras
│   │   └── simulator/                 # parâmetros, cenários, curvas e geração de dados
│   ├── scripts/                       # verificação manual da API
│   └── tests/                         # testes unitários/de integração do backend e ML
├── docs/                              # contratos, limitações, pipeline, laboratório e mocks
├── otdr-predict-front/                # interface Next.js/React
│   ├── app/                           # páginas dashboard, fibras, alertas e metodologia
│   ├── components/                    # componentes da interface
│   ├── lib/api/                       # cliente HTTP, hooks SWR e normalização
│   └── types/                         # modelos TypeScript da interface
├── start-dev.sh                       # inicia API e frontend localmente em Linux/macOS
└── start-dev.ps1                      # script equivalente para PowerShell
```

As responsabilidades do backend e o fluxo de inicialização são descritos em [README.md](README.md#L110-L116), [backend/app/main.py](backend/app/main.py) e [start-dev.sh](start-dev.sh).

### Linguagens, frameworks e bibliotecas

| Área | Tecnologia/versão declarada | Evidência |
|---|---|---|
| Backend | Python 3.10 ou superior; validado com Python 3.10.12 | [README.md](README.md#L8-L13) |
| API | FastAPI 0.162.0; Uvicorn 0.54.0; Pydantic 2.14.1; pydantic-settings 2.15.0 | [backend/requirements.txt](backend/requirements.txt#L1-L7) |
| Dados/ML | NumPy 2.2.6; pandas 2.3.3; scikit-learn 1.7.2; XGBoost 3.2.0; joblib 1.6.0 | [backend/requirements.txt](backend/requirements.txt#L9-L14) |
| Visualização/testes backend | Matplotlib 3.10.9; pytest 9.1.1; httpx 0.28.1 | [backend/requirements.txt](backend/requirements.txt#L16-L21) |
| Frontend | Next.js 16.4.3; React e React DOM `^19`; TypeScript 5.7.3; Tailwind CSS `^4.3.3` | [otdr-predict-front/package.json](otdr-predict-front/package.json#L5-L36) |
| Frontend adicional | Recharts `^3.10.1`, SWR `^2.5.1`, lucide-react `^1.16.0`, @vercel/analytics 1.6.1 | [otdr-predict-front/package.json](otdr-predict-front/package.json#L10-L26) |
| Gestor de pacotes frontend | packageManager declara pnpm 12.3.4 | [otdr-predict-front/package.json](otdr-predict-front/package.json#L5) |

O lockfile pnpm resolve, entre outras, versões React 19.2.4, Next 16.4.3, Recharts 3.10.1 e SWR 2.5.1. Existe também um `package-lock.json`; o repositório contém, portanto, dois lockfiles de gestores distintos. A versão de Node.js e a versão efetivamente usada no ambiente do projeto são **NÃO ENCONTRADO NO PROJETO**. Fontes: [otdr-predict-front/pnpm-lock.yaml](otdr-predict-front/pnpm-lock.yaml), [otdr-predict-front/package-lock.json](otdr-predict-front/package-lock.json).

## 1. DESENHO E CARACTERIZAÇÃO DO ESTUDO

### Abordagem

Pelo que é executado, trata-se de desenvolvimento aplicado de um sistema de apoio à monitorização, acompanhado por experiência computacional comparativa. O experimento simula séries temporais de medições OTDR, constrói rótulos, treina classificadores binários e compara as previsões com regras. A designação formal do desenho de investigação (por exemplo, estudo experimental, quase-experimental ou estudo de caso) é **NÃO ENCONTRADO NO PROJETO**. Fontes: [backend/ml/simulator/generate.py](backend/ml/simulator/generate.py), [backend/ml/train.py](backend/ml/train.py), [docs/ml-pipeline.md](docs/ml-pipeline.md).

### Problema de ML

- **Tarefa:** classificação binária supervisionada, não regressão, clustering, NLP ou visão computacional.
- **Variável-alvo:** `failure_within_h`, com valor 1 se a fibra tiver falha nos próximos `H` dias, inclusive, e 0 caso contrário. O dataset atual usa `H = 7`.
- **Evento de falha sintético:** no cenário degradativo, a perda do evento atravessa `fail_loss_db = 3.0 dB`; no cenário de corte, a linha final é identificada como `fiber_cut`. As próprias linhas da falha são removidas do conjunto usado para treino.
- **Baseline:** regras que avaliam o pior evento, a tendência e o tempo estimado até ao limite; não é uma probabilidade calibrada.

Fontes: [backend/ml/data.py](backend/ml/data.py#L23-L59), [backend/ml/simulator/params.py](backend/ml/simulator/params.py#L49-L58), [backend/ml/models/baseline.py](backend/ml/models/baseline.py).

### Contexto geográfico, institucional e setor

O setor é fibra óptica/telecomunicações, com medições OTDR e referência a recolha em laboratório. A documentação diz que o laboratório mede a 1550 nm, enquanto o simulador usa 1650 nm. País, instituição, operadora, localização das fibras e entidade responsável pelos dados são **NÃO ENCONTRADO NO PROJETO**. Fonte: [docs/limitacoes.md](docs/limitacoes.md#L5-L8), [docs/protocolo-laboratorio.md](docs/protocolo-laboratorio.md).

### Hipóteses/perguntas visíveis

O código da baseline declara como hipótese que a IA possa superar regras fixas. A pergunta operacional implícita é se o modelo melhora a identificação/antecedência de falhas sem um custo excessivo de falsos alarmes. Não há protocolo formal de hipóteses estatísticas, critérios de aceitação ou pergunta de investigação completa documentado. Fonte: [backend/ml/models/baseline.py](backend/ml/models/baseline.py).

### Fases observáveis

1. Definição de pressupostos e cenários simulados.
2. Geração do CSV e metadata.
3. Rotulagem e remoção das medições na falha.
4. Ordenação temporal e criação de atributos causais.
5. Divisão agrupada por fibra, com modo temporal opcional e embargo.
6. Treino, calibração, escolha de limiares e avaliação comparativa.
7. Gravação de resultados/modelo em `backend/ml/artifacts/`.
8. Serving do risco na API, com regras por padrão e modelo opcional.
9. Consulta pelo frontend através da API.

Importação de dados reais, diagnóstico com os dados públicos referidos e autenticação são declarados como por fazer. Fontes: [README.md](README.md#L118-L121), [docs/ml-pipeline.md](docs/ml-pipeline.md), [backend/ml/serving.py](backend/ml/serving.py).

## 2. FONTE E COLETA DE DADOS

### Origem e caracterização do dataset

O dataset em uso é sintético e gerado pelo próprio projeto, não recolhido de sensores reais. O ficheiro principal é `data/synthetic/synthetic_measurements.csv` (CSV, 31.012 registos e 16 colunas); os parâmetros e contagens estão em `data/synthetic/synthetic_meta.json`. A geração usa `numpy.random.default_rng(seed)` com seed 42. A configuração contém 200 fibras, 180 dias de observação, medições planeadas às 03:00, ausência aleatória de 3% dos dias e uma cauda de 30 dias para posicionar falhas posteriores à janela. A data inicial é 2026-01-01. No CSV observado, a primeira e a última timestamps são `2026-01-01T03:00:00` e `2026-06-29T03:00:00`.

Fontes: [backend/ml/simulator/params.py](backend/ml/simulator/params.py#L31-L38), [backend/ml/simulator/generate.py](backend/ml/simulator/generate.py#L34-L124), [data/synthetic/synthetic_meta.json](data/synthetic/synthetic_meta.json), [data/synthetic/synthetic_measurements.csv](data/synthetic/synthetic_measurements.csv).

As classes de cenário e respetivos números de fibras indicados no metadata são:

| Cenário | Fibras |
|---|---:|
| healthy | 70 |
| stable_event | 30 |
| tapping | 10 |
| degrade_repaired | 20 |
| bend_to_failure | 20 |
| dirty_connector_to_failure | 16 |
| bad_splice_to_failure | 18 |
| sudden_cut | 16 |
| **Total** | **200** |

A amostra é uma simulação programada, não uma amostra aleatória de uma população de fibras reais. As proporções foram definidas pelo autor no simulador e alocadas por cenário. Não há protocolo de inclusão/exclusão para pessoas ou instalações reais; esse tipo de recolha é **NÃO ENCONTRADO NO PROJETO**. Fontes: [backend/ml/simulator/params.py](backend/ml/simulator/params.py), [backend/ml/simulator/generate.py](backend/ml/simulator/generate.py#L124-L160).

### Dicionário das colunas

A tabela descreve as 16 colunas presentes no CSV atual. A unidade/descrição segue o contrato do projeto; `gt_*` são colunas de verificação do simulador, não variáveis admissíveis de entrada do modelo.

| Variável | Tipo no domínio | Descrição | Unidade/valores |
|---|---|---|---|
| `fiber_id` | Texto/categórica | Identificador fixo da fibra virtual, por exemplo `F001` | Sem unidade |
| `timestamp` | Data-hora ISO 8601 (texto no CSV) | Momento da medição; o simulador usa hora 03:00 | Data/hora |
| `fiber_length_km` | Numérico contínuo | Comprimento da fibra/enlace | km |
| `wavelength_nm` | Inteiro | Comprimento de onda usado na medição | nm; 1650 no simulador |
| `pulse_ns` | Inteiro/categórica numérica | Largura do pulso OTDR | ns; 10, 30 ou 100 no simulador |
| `snr_db` | Numérico contínuo | Relação sinal-ruído | dB |
| `total_loss_db` | Numérico contínuo | Perda total simulada do enlace | dB |
| `n_events` | Inteiro | Número de eventos detetados | Contagem |
| `max_event_loss_db` | Numérico contínuo | Maior perda entre eventos detetados | dB |
| `max_reflectance_db` | Numérico contínuo/nulo | Reflectância do evento mais refletivo; vazio quando não há eventos detetados | dB |
| `event_position_m` | Numérico contínuo | Posição do evento dominante | m |
| `event_type` | Categórica textual | Tipo atribuído ao evento dominante | `normal`, `fiber_tapping`, `bad_splice`, `bending_event`, `dirty_connector`, `fiber_cut` |
| `failure_within_h` | Inteiro binário (0/1) | Alvo: falha no horizonte de `H` dias | Sem unidade; `H = 7` no dataset atual |
| `gt_scenario` | Categórica textual | Cenário usado pelo simulador | 8 cenários listados acima |
| `gt_days_to_failure` | Numérico contínuo/nulo | Dias entre a medição e a falha planeada/observada; nulo quando não há falha planeada | dias |
| `gt_is_failure_row` | Inteiro binário (0/1) | Marca a linha correspondente ao dia da falha observada | Sem unidade |

Fonte do contrato, unidades e semântica: [docs/contrato-de-dados.md](docs/contrato-de-dados.md). Fonte de geração/colunas `gt_*`: [backend/ml/simulator/generate.py](backend/ml/simulator/generate.py#L26-L31).

Não existe um ficheiro separado de tipos formais do CSV (por exemplo, schema/Parquet); tipos são definidos pelo código de geração e pelo contrato. Fonte: [docs/contrato-de-dados.md](docs/contrato-de-dados.md).

### Alvo, preditores e distribuição

`failure_within_h` é o alvo. O conjunto de entrada inicial (`INPUT_COLUMNS`) contém as 12 colunas operacionais do contrato, mas o construtor final de features remove chaves temporais/identificadores e também `wavelength_nm`; as features numéricas resultantes são derivadas das medições passadas. Por omissão, o treino exclui adicionalmente `fiber_length_km` e `n_obs`.

No CSV completo existem 447 rótulos positivos e 30.565 negativos (1,44% de positivos, conforme metadata; cerca de 68,4 negativos por positivo). Existem 70 fibras com falha planeada, mas só 56 falham dentro da janela observada. O carregador exclui as 56 linhas da falha: o bundle XGBoost indica 30.956 linhas e 391 positivos de treino final. Esta diferença é explicável pela exclusão de 56 linhas positivas da própria falha, e deve ser preservada ao relatar os números.

Distribuição observada de `event_type`: `normal` 22.373; `dirty_connector` 3.284; `bad_splice` 2.411; `bending_event` 2.026; `fiber_tapping` 904; `fiber_cut` 14. A classe `normal` é a referência, não um dos cinco indicadores one-hot explicitamente criados nas features.

Fontes: [data/synthetic/synthetic_meta.json](data/synthetic/synthetic_meta.json), [backend/ml/data.py](backend/ml/data.py#L23-L59), [backend/ml/artifacts/model_xgboost.json](backend/ml/artifacts/model_xgboost.json).

### Recolha e importação

Não há recolha real nem integração com ficheiros `.sor` implementada. Existe um protocolo de laboratório que recomenda guardar `.sor`, exportar tabelas de eventos e registar medições/avarias em CSV; é um procedimento proposto, não evidência de dados recolhidos. A fonte real SQLite é prevista, mas não alimentada por importador.

O gerador aceita opcionalmente `--kaggle-csv` para juntar janelas `P1..P30` por classe a partir de `OTDR_data.csv`, mas esse ficheiro não está no repositório e a documentação diz que serve para diagnóstico, não para prever falhas. URL, autoria, versão, licença e proveniência exata desse dataset são **NÃO ENCONTRADO NO PROJETO**.

Fontes: [docs/protocolo-laboratorio.md](docs/protocolo-laboratorio.md), [backend/ml/simulator/generate.py](backend/ml/simulator/generate.py), [backend/ml/simulator/windows.py](backend/ml/simulator/windows.py), [docs/limitacoes.md](docs/limitacoes.md).

## 3. PRÉ-PROCESSAMENTO E GESTÃO DE DADOS

### Etapas executadas

1. **Geração:** os valores são amostrados segundo os intervalos e distribuições implementados; ruído de medição, variação sazonal, alterações de pulso e dias sem medição são simulados. Seed predefinida: 42.
2. **Rotulagem sintética:** `failure_within_h` é calculado com `0 <= dias_para_falha <= H`; as linhas posteriores à falha não são geradas e a linha da falha é identificada por `gt_is_failure_row`.
3. **Carregamento para treino:** `load_synthetic()` lê o CSV, extrai o mapa das falhas pelas linhas `gt_is_failure_row == 1`, remove essas linhas e seleciona as colunas operacionais mais o alvo; as colunas `gt_*` não entram nas features.
4. **Ordenação:** medições ordenadas de forma estável por `fiber_id` e `timestamp`.
5. **Datas em dados reais:** a função auxiliar `label_from_failures()` converte timestamp para data/hora, constrói o alvo com as datas do registo de avarias e exclui medições na data ou depois da falha. Não é um importador funcional.
6. **Features temporais:** cálculo causal dentro de cada fibra; referências usam medições já vistas, tendências são calculadas em janelas temporais e não por número fixo de linhas.
7. **Valores ausentes:** no CSV observado, `max_reflectance_db` contém um valor vazio e `gt_days_to_failure` tem valores ausentes para fibras sem falha planeada. A feature de reflectância substitui ausências por `-90.0` e cria `refl_missing`; no final, `build_features()` aplica `fillna(0.0)` às features. Os nulos de `gt_days_to_failure` não entram no modelo.

Fontes: [backend/ml/simulator/generate.py](backend/ml/simulator/generate.py), [backend/ml/data.py](backend/ml/data.py#L43-L60), [backend/ml/features.py](backend/ml/features.py#L20-L113).

### Duplicados, outliers, tipos, codificação e transformação

- **Duplicados:** não há etapa geral de deduplicação no carregamento do dataset sintético. A rotina opcional de janelas do dataset público faz `drop_duplicates()` sobre a tabela pública de origem.
- **Outliers:** não foi encontrada regra geral de deteção/remoção de outliers. O simulador limita algumas variáveis por `clip` e introduz corte com perda de 40 dB; isso faz parte da geração, não de uma limpeza estatística posterior.
- **Tipos:** timestamps são interpretados como data/hora no carregamento; colunas numéricas são convertidas para números no código que constrói as features. Não há um validador de schema externo ao contrato e aos testes.
- **Categóricas:** `event_type` é transformado em cinco indicadores binários (`type_bad_splice`, `type_bending_event`, `type_dirty_connector`, `type_fiber_tapping`, `type_fiber_cut`); não é usado One-HotEncoder do scikit-learn. `normal` corresponde a todos estes indicadores iguais a zero.
- **Ausência de eventos:** refletância vazia recebe valor `-90.0` e é acompanhada por `refl_missing`.
- **Normalização/padronização:** não encontrada; não há StandardScaler/MinMaxScaler no pipeline.
- **Redução de dimensionalidade:** não encontrada.
- **Balanceamento:** não há SMOTE nem undersampling. Random Forest usa `class_weight="balanced_subsample"`; XGBoost usa `scale_pos_weight = negativos/positivos` calculado sobre o treino.

### Engenharia de features

O modelo guardado contém 29 features: `ev_now`, `ev_med`, `ev_minus_ref`, `ev_diff1`, `tl_minus_ref`, `n_events_minus_ref`, `refl_now`, `refl_minus_ref`, `refl_missing`, `snr_db`, `pulse_ns`, `pulse_changed`, `pos_shift_m`, `gap_days`, `ev_slope_7D`, `ev_std_7D`, `ev_range_7D`, `n_pts_7D`, `ev_slope_14D`, `ev_std_14D`, `ev_range_14D`, `n_pts_14D`, `tl_slope_14D`, `type_bad_splice`, `type_bending_event`, `type_dirty_connector`, `type_fiber_tapping`, `type_fiber_cut`, `days_in_event`.

Parâmetros predefinidos: referência causal com até 10 medições; janelas temporais de 7 e 14 dias; mínimo de quatro pontos para inclinações; mediana das últimas três medições para suavização. `fiber_id`, `timestamp`, `wavelength_nm` e colunas `gt_*` não são features. A opção padrão `--drop` exclui `fiber_length_km` e `n_obs` por serem identificadas como possíveis atalhos. Fontes: [backend/ml/features.py](backend/ml/features.py), [backend/ml/train.py](backend/ml/train.py), [backend/ml/artifacts/model_xgboost.json](backend/ml/artifacts/model_xgboost.json).

### Divisão e validação cruzada

- **Hold-out por fibra (`fiber`):** 70% das fibras para treino e 30% para teste; os conjuntos são disjuntos por fibra. A estratificação é feita por indicador ao nível da fibra (tem/não tem rótulo positivo), quando há quantidade suficiente em ambas as classes.
- **Hold-out por fibra e tempo (`fiber_time`):** além de separar fibras, escolhe corte temporal no quantil 0,6 das timestamps ordenadas. O treino fica até `corte - H`; teste a partir do corte. O intervalo intermédio é excluído, criando embargo de `H` dias.
- **Repetição:** os artefactos de resultados contêm 20 seeds/divisões por modalidade. A CLI, se executada sem `--seeds`, tem predefinição de cinco; a documentação que reproduz a avaliação indica explicitamente `--seeds 20`.
- **Validação cruzada para previsões OOF:** `StratifiedGroupKFold` com quatro dobras, shuffle e agrupamento por fibra. Os scores fora-da-dobra são usados para calibrar e escolher limiares só no treino.
- Não existe validação cruzada k-fold aplicada ao conjunto todo como estimativa final independente, nem conjunto externo de validação/teste com dados reais.

Fontes: [backend/ml/splits.py](backend/ml/splits.py), [backend/ml/train.py](backend/ml/train.py), [docs/ml-pipeline.md](docs/ml-pipeline.md), [backend/ml/artifacts/results_fiber.csv](backend/ml/artifacts/results_fiber.csv), [backend/ml/artifacts/results_fiber_time.csv](backend/ml/artifacts/results_fiber_time.csv).

### Armazenamento e análise exploratória

O CSV e metadata estão em `data/synthetic/`. A API cria `data/synthetic/otdr.sqlite` automaticamente a partir do CSV e refaz a base se o CSV for mais recente. SQLite armazena as colunas contratuais, excluindo `gt_*` e colunas opcionais `p1..p30`. A baseline/delta para visualização é calculada em memória; a base usa mediana das primeiras 10 medições para `baseline_loss_db`.

Resultados tabulares, comparações e importância de features estão em `backend/ml/artifacts/`; o bundle é joblib e há uma representação JSON de metadata. O `.gitignore` exclui `*.joblib` e dados reais/raw/interim/processed. Não foi encontrado versionamento formal do dataset, hash, tracking de experiências ou armazenamento raw/processed para o dataset corrente.

Existe um script que gera um gráfico 4×2 de uma série por cenário, para inspeção visual, e o projeto guarda importâncias do XGBoost. Não foi encontrada análise exploratória sistemática com correlações, histogramas ou relatório estatístico. Fontes: [backend/app/db.py](backend/app/db.py), [.gitignore](.gitignore), [backend/ml/simulator/plot_examples.py](backend/ml/simulator/plot_examples.py), [backend/ml/artifacts/importance_xgboost.csv](backend/ml/artifacts/importance_xgboost.csv).

## 4. ARQUITETURA DO SISTEMA INTELIGENTE E MODELAGEM DE MACHINE LEARNING

### Arquitetura e fluxo de ponta a ponta

```mermaid
flowchart LR
    subgraph Offline[Preparação e treino offline]
        P[Parâmetros e cenários] --> G[Simulador OTDR]
        G --> C[CSV sintético + metadata]
        C --> L[Rotulagem e features causais]
        L --> S[Splits por fibra / fibra-tempo]
        S --> M[Random Forest e XGBoost]
        M --> E[Calibração e avaliação]
        M --> A[Bundle joblib + JSON + importância]
    end
    subgraph Runtime[Execução local]
        C --> DB[SQLite criada/atualizada pela API]
        DB --> API[FastAPI: rotas e dependências]
        API --> R[Regras por padrão]
        A -. opcional via configuração .-> ML[Inferência ML calibrada]
        R --> J[Respostas JSON]
        ML --> J
        J --> F[Next.js / React]
        U[Utilizador] --> F
    end
```

O frontend consulta `GET` à API FastAPI. A API lê o CSV para materializar/atualizar SQLite; calcula avaliações em cache e usa regras como método padrão. Quando `RISK_METHOD=ml_model`, tenta carregar o bundle e aplicar as features/modelo calibrado; se o ficheiro faltar, o horizonte divergir ou ocorrer erro, volta às regras. O frontend usa hooks SWR, cliente `fetch` e normalização das respostas. Fontes: [backend/app/db.py](backend/app/db.py), [backend/app/deps.py](backend/app/deps.py), [backend/ml/serving.py](backend/ml/serving.py), [otdr-predict-front/lib/api/client.ts](otdr-predict-front/lib/api/client.ts), [otdr-predict-front/lib/api/hooks.ts](otdr-predict-front/lib/api/hooks.ts).

### Modelos, parâmetros e otimização

| Modelo | Parâmetros configurados no código | Tratamento de desbalanceamento |
|---|---|---|
| Random Forest | `n_estimators=300`, `min_samples_leaf=5`, `max_features="sqrt"`, `n_jobs=-1`, `random_state=seed` | `class_weight="balanced_subsample"` |
| XGBoost Classifier | `n_estimators=300`, `max_depth=4`, `learning_rate=0.05`, `subsample=0.8`, `colsample_bytree=0.8`, `eval_metric="aucpr"`, `n_jobs=-1`, `random_state=seed`, `verbosity=0` | `scale_pos_weight=(n_negativos/n_positivos)` do treino |
| Baseline por regras | Suavização 3 medições; janela de tendência 14 dias; mínimo 5 pontos; inclinação mínima 0,01 dB/dia; limiar anómalo 0,30 dB; corte de falha 3 dB; limiar alto 80% da falha; horizonte médio 3×H; tolerância 0,10 dB | Não aplicável |

A escolha de limiar não usa GridSearch, RandomSearch ou Optuna. Para avaliação, o limiar de F1 máximo é selecionado nas previsões OOF de treino. Outra versão, `modelo@FA_regras`, escolhe o limiar de treino para igualar a taxa de falsos alarmes da baseline. A calibração de probabilidades é por regressão isotónica aplicada a scores OOF. Fonte: [backend/ml/train.py](backend/ml/train.py#L42-L70), [backend/ml/models/baseline.py](backend/ml/models/baseline.py).

### Treino e artefactos

O treino é executado a partir de `backend/` com `python -m ml.train`. A documentação mostra comandos para 20 divisões e para treinar o modelo final. O bundle observado `model_xgboost.json` informa `trained_on: synthetic`, 30.956 linhas, 391 positivos, seed de treino final implícita na chamada (0), horizonte 7, falha 3,0 dB, criação `2026-10-28T12:22:50`, limiar alto 0,357142857... e limiar médio 0,178571428.... A validação OOF registada no bundle apresenta Brier 0,008376446 e ECE aproximadamente 1,45×10⁻¹⁸. Estes valores pertencem ao treino/calibração OOF dos dados simulados, não ao teste em dados reais.

Os ficheiros presentes incluem `model_xgboost.joblib`, `model_xgboost.json`, `importance_xgboost.csv`, `results_fiber.csv`, `results_fiber_time.csv` e os respetivos relatórios de comparação. O tempo de treino, CPU/GPU, memória, sistema operativo efetivo e hardware são **NÃO ENCONTRADO NO PROJETO**. Fontes: [backend/ml/train.py](backend/ml/train.py), [backend/ml/artifacts/model_xgboost.json](backend/ml/artifacts/model_xgboost.json), [docs/ml-pipeline.md](docs/ml-pipeline.md).

### Serving, interface e deploy

A API é FastAPI e expõe health, metadata, fibras, medições, risco e alertas. SQLite é local; o frontend é Next.js/React. O script de desenvolvimento inicia Uvicorn em `127.0.0.1:8000` e Next.js em `localhost:3000`. Deploy em cloud, Docker, Kubernetes ou serviço de produção **NÃO ENCONTRADO NO PROJETO**. Não há ingestão real funcional; `DATA_SOURCE=real` apenas procura uma SQLite já existente.

Fontes: [backend/app/main.py](backend/app/main.py), [backend/app/config.py](backend/app/config.py), [start-dev.sh](start-dev.sh), [README.md](README.md).

## 5. MÉTRICAS DE AVALIAÇÃO E VALIDAÇÃO DO MODELO

### Métricas

O pipeline calcula precisão, recall, F1 e average precision (identificada como `auc_pr`); por fibra/alerta calcula taxa de deteção de falhas com alerta nos 30 dias anteriores, mediana da antecedência do primeiro alerta, proporção de fibras sem falha que geraram algum falso alarme e falsos alarmes por 1.000 linhas. Para probabilidades ML calcula Brier e ECE. A acurácia não é usada, por causa do desbalanceamento. Fonte: [backend/ml/evaluate.py](backend/ml/evaluate.py), [docs/ml-pipeline.md](docs/ml-pipeline.md).

### Resultados gravados

Os valores seguintes são médias de 20 divisões, calculadas dos CSVs em `backend/ml/artifacts/`. `RF@FA_regras` e `XGB@FA_regras` são limiares ajustados para a mesma taxa de falsos alarmes da baseline, não modelos diferentes. Valores arredondados a três casas; antecedência em dias.

**Divisão por fibra (`fiber`)**

| Método/limiar | Precisão | Recall | F1 | AUC-PR | Deteção | Antecedência mediana (dias) | FA por fibra | FA/1.000 linhas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0,478 | 0,523 | 0,479 | 0,492 | 0,683 | 10,500 | 0,044 | 2,080 |
| XGBoost | 0,449 | 0,545 | 0,472 | 0,445 | 0,704 | 11,650 | 0,068 | 2,591 |
| RF@FA_regras | 0,774 | 0,263 | 0,356 | 0,492 | 0,465 | 6,475 | 0,014 | 0,198 |
| XGB@FA_regras | 0,610 | 0,258 | 0,322 | 0,445 | 0,429 | 7,472 | 0,020 | 0,334 |
| Regras | 0,556 | 0,351 | 0,424 | 0,365 | 0,680 | 5,775 | 0,019 | 1,030 |

**Divisão por fibra e tempo (`fiber_time`)**

| Método/limiar | Precisão | Recall | F1 | AUC-PR | Deteção | Antecedência mediana (dias) | FA por fibra | FA/1.000 linhas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 0,373 | 0,659 | 0,465 | 0,415 | 0,756 | 13,525 | 0,068 | 7,883 |
| XGBoost | 0,371 | 0,576 | 0,415 | 0,362 | 0,731 | 12,425 | 0,121 | 9,141 |
| RF@FA_regras | 0,456 | 0,171 | 0,210 | 0,415 | 0,377 | 6,118 | 0,017 | 1,318 |
| XGB@FA_regras | 0,491 | 0,210 | 0,260 | 0,362 | 0,442 | 7,079 | 0,021 | 2,039 |
| Regras | 0,583 | 0,397 | 0,458 | 0,384 | 0,655 | 5,550 | 0,019 | 2,315 |

Na validação temporal, o Random Forest apresenta recall e antecedência maiores no limiar de F1, mas também mais falsos alarmes e menor precisão do que as regras. O seu F1 médio é ligeiramente superior ao das regras (0,465 contra 0,458); o XGBoost obtém F1 0,415. **Não há vencedor uniforme**: a leitura depende da métrica e do limiar. Ao igualar a taxa de falsos alarmes, os dois modelos ML perdem recall/deteção face às regras neste resultado médio. A distinção deve ser relatada com os números, sem afirmar superioridade geral.

Brier/ECE médios para os modelos no limiar F1: `fiber` Random Forest 0,0090/0,0045 e XGBoost 0,0096/0,0049; `fiber_time` Random Forest 0,0137/0,0071 e XGBoost 0,0144/0,0066. São métricas médias dos CSVs gravados. Regras não produzem probabilidade calibrada. Fontes: [backend/ml/artifacts/results_fiber.csv](backend/ml/artifacts/results_fiber.csv), [backend/ml/artifacts/results_fiber_time.csv](backend/ml/artifacts/results_fiber_time.csv), [backend/ml/artifacts/comparison_fiber.txt](backend/ml/artifacts/comparison_fiber.txt), [backend/ml/artifacts/comparison_fiber_time.txt](backend/ml/artifacts/comparison_fiber_time.txt).

Os ficheiros de comparação calculam bootstrap pareado com 2.000 reamostragens e IC 95%. A documentação adverte que as divisões repetidas partilham fibras; logo, os intervalos são indicativos e não devem ser interpretados como inferência independente robusta. No modo temporal, XGBoost vs. regras tem diferença média de F1 −0,043 (IC 95% −0,085 a 0,002), enquanto Random Forest vs. regras tem +0,007 (IC −0,026 a 0,039); ambos os intervalos incluem zero. Fonte: [backend/ml/compare.py](backend/ml/compare.py), [backend/ml/artifacts/comparison_fiber_time.txt](backend/ml/artifacts/comparison_fiber_time.txt), [docs/limitacoes.md](docs/limitacoes.md).

### Overfitting, interpretabilidade e testes

Há medidas contra fuga temporal: features causais, testes que verificam que alterar o futuro não altera features passadas, separação por fibra e embargo temporal. Não foi encontrada curva de aprendizagem, validação em dataset externo ou diagnóstico formal de overfitting/underfitting. A importância de features do XGBoost é gravada; os maiores valores observados são `ev_now` (0,2771), `ev_minus_ref` (0,1427), `ev_med` (0,0703) e `pulse_ns` (0,0460). SHAP/LIME não encontrados. Fontes: [backend/tests/test_ml_pipeline.py](backend/tests/test_ml_pipeline.py), [backend/ml/artifacts/importance_xgboost.csv](backend/ml/artifacts/importance_xgboost.csv), [docs/limitacoes.md](docs/limitacoes.md).

A suite foi executada durante esta análise: **53 testes passaram**, com **1 aviso** de depreciação Starlette/httpx (`httpx` com `starlette.testclient`). Os testes cobrem simulador, contrato, rotulagem, causalidade, split, regras, serving e rotas API; não há testes de usabilidade nem testes frontend identificados. Existe ainda um relatório de verificação manual da API datado de 2026-10-29 que regista 11.606 verificações OK, 0 avisos, 0 falhas, 895 pedidos e p95 de 30 ms; é um registo histórico do documento, não uma medição repetida nesta análise. Fontes: [backend/tests/test_simulator.py](backend/tests/test_simulator.py), [backend/tests/test_ml_pipeline.py](backend/tests/test_ml_pipeline.py), [backend/tests/test_api.py](backend/tests/test_api.py), [docs/verificacao-api.md](docs/verificacao-api.md).

### Limitações reconhecidas

A documentação reconhece: dados e padrões simulados; parâmetros sem calibração real; definição de alvo e baseline partilhando `max_event_loss_db`; falhas súbitas sem sinais; taxa de falhas artificialmente alta (56/200 dentro da janela); ruído/sazonalidade/frequência simplificados; avaliações por fibra mais favoráveis que as temporais; divisões repetidas dependentes; dataset público sem curvas temporais; probabilidades ML calibradas apenas no sintético; falta de importação real e autenticação. Fonte: [docs/limitacoes.md](docs/limitacoes.md).

## 6. ASPETOS ÉTICOS E CONFORMIDADE DE DADOS

- **Dados pessoais/sensíveis:** o schema sintético não contém nomes, contactos ou identificadores pessoais. IDs `F001` etc. são códigos artificiais. Não há dataset real no repositório. Isso não comprova que futuros dados de rede sejam não sensíveis: a própria documentação chama dados reais de confidenciais e pede códigos anónimos fixos. Fontes: [docs/contrato-de-dados.md](docs/contrato-de-dados.md), [.gitignore](.gitignore).
- **Anonimização:** o contrato exige `fiber_id` anónimo e fixo, mas a anonimização concreta, ligação a uma tabela de correspondência e avaliação de reidentificação são **NÃO ENCONTRADO NO PROJETO**.
- **Encriptação/controlo de acesso:** não foi encontrada encriptação de CSV/SQLite, autenticação, autorização ou controlo de acesso. A API é apenas GET e sem autenticação segundo a documentação. Não deve ser exposta a dados confidenciais sem essas medidas. Fontes: [docs/api-contrato.md](docs/api-contrato.md), [docs/limitacoes.md](docs/limitacoes.md#L28-L29).
- **Consentimento e legislação:** o protocolo recomenda confirmar por escrito se os dados podem ser usados com ferramentas de IA. Não foram encontradas evidências de consentimento já obtido, política de privacidade, termos de uso, avaliação ética ou referência ao RGPD/Lei de Proteção de Dados de Angola. Fontes: [docs/protocolo-laboratorio.md](docs/protocolo-laboratorio.md), busca documental do repositório.
- **Segredos:** `.env` está excluído pelo `.gitignore`; existe `.env.example` sem credenciais, com indicação para não inserir segredos. Não foi encontrado mecanismo de secret manager. Fontes: [.gitignore](.gitignore), [backend/.env.example](backend/.env.example).
- **Telemetria frontend:** `@vercel/analytics` está declarado e é renderizado no layout em produção. Que eventos/dados são recolhidos e qual a política de retenção é **NÃO ENCONTRADO NO PROJETO**. Fonte: [otdr-predict-front/app/layout.tsx](otdr-predict-front/app/layout.tsx), [otdr-predict-front/package.json](otdr-predict-front/package.json).
- **Enviesamento:** não há análise de fairness por região, tipo de rede, fabricante, comprimento ou grupo de utilizadores. O simulador cria deliberadamente cenários difíceis e usa ponderação de classe, mas isso não substitui validação representativa nem mitigação de bias em dados reais. Fontes: [backend/ml/simulator/params.py](backend/ml/simulator/params.py), [docs/limitacoes.md](docs/limitacoes.md).
- **Licenças:** não foi encontrado ficheiro LICENSE para o projeto nem licença/proveniência suficiente para o dataset externo opcional `OTDR_data.csv`. Os manifests/lockfiles registam dependências, mas não há auditoria de licenças completa no projeto. A licença das bibliotecas Python e a permissão de uso dos dados devem ser confirmadas antes da distribuição/uso académico. Fontes: [backend/requirements.txt](backend/requirements.txt), [otdr-predict-front/package.json](otdr-predict-front/package.json), [otdr-predict-front/pnpm-lock.yaml](otdr-predict-front/pnpm-lock.yaml).

## 7. LACUNAS E PONTOS A CONFIRMAR

### Perguntas ao autor/equipa

1. Qual é a instituição, país, operadora/laboratório e população de fibras a que o estudo se aplica?
2. Os dados reais já foram recolhidos? Se sim: onde estão, quem autorizou, qual o período, número de fibras/medições/falhas e qual o processo de anonimização?
3. Qual é a definição operacional de falha aprovada pela equipa? O limite atual de 3,0 dB é apenas pressuposto do simulador; a que orçamento de perda e equipamento se aplica?
4. Por que o simulador utiliza 1650 nm se a documentação indica 1550 nm no laboratório? Que configuração real de pulso, alcance, média, SNR e frequência deve ser representada?
5. Qual é a fonte exata, referência bibliográfica, URL, versão e licença do `OTDR_data.csv`? O arquivo não está no repositório.
6. Qual é o desenho científico formal, pergunta de investigação, hipótese primária, métricas primárias e critério de sucesso definido antes de ver os resultados?
7. Que modelo/resultado será tratado como final? O artefacto existente está treinado, mas o README ainda declara “modelo treinado e avaliação” por fazer.
8. Quais foram o hardware, sistema operativo, versão Node e tempos de treino/inferência? Não estão documentados.
9. Como serão validados os limiares, a calibração, as taxas de falso alarme e a antecedência em dados reais independentes, com a taxa real de falha?
10. Qual é o plano de consentimento, base legal, retenção, acesso, encriptação, resposta a incidentes e política de privacidade antes de usar dados de rede confidenciais?
11. O componente Vercel Analytics deve permanecer ativo? Que dados recolhe e qual é a base de tratamento/aviso ao utilizador?
12. Qual licença se pretende atribuir ao código, ao dataset sintético e aos artefactos do modelo? Há autorização de redistribuição do dataset externo?
13. Qual é o gestor de pacotes oficial do frontend (pnpm ou npm), dado que ambos os lockfiles existem?
14. Foram feitos testes com técnicos/utilizadores? Critérios, participantes e resultados de usabilidade são **NÃO ENCONTRADO NO PROJETO**.

### Inconsistências e cautelas

- [README.md](README.md#L121) declara treino/avaliação por fazer, mas estão presentes resultados de 20 seeds, comparações, artefacto XGBoost e código de serving. O README parece desatualizado ou descreve uma fase/estado diferente; confirmar com a equipa.
- O código configura `risk_method="rules"` por padrão. O registo histórico da API de 2026-10-29 mostra método `ml_model` em 143 fibras e `rules` em 57 (as já falhadas mantêm a saída das regras). Isso pode decorrer de configuração local, mas o estado de produção atual não é demonstrado pelo repositório. Fontes: [backend/app/config.py](backend/app/config.py#L30-L31), [backend/ml/serving.py](backend/ml/serving.py), [docs/verificacao-api.md](docs/verificacao-api.md).
- O CSV completo reporta 31.012 registos/447 positivos; o bundle reporta 30.956/391 porque as 56 linhas da falha são descartadas antes do treino. Convém sempre indicar qual denominador está a ser usado.
- A avaliação por fibra separa fibras mas não datas; resultados dessa modalidade são menos conservadores para o uso futuro. A documentação recomenda `fiber_time` como referência para a tese.
- Na validação temporal, não há superioridade global dos modelos ML. Em particular, os resultados médios de falso alarme são maiores no limiar F1 do que para as regras; a comparação com limiar ajustado à mesma taxa de falsos alarmes reduz a deteção ML.
- As features e o alvo são derivados do mesmo mecanismo de limiar de perda no simulador. O desempenho mede aprendizagem de pressupostos programados, não generalização a fenómenos físicos observados.
- `package.json` declara pnpm, mas coexistem `pnpm-lock.yaml` e `package-lock.json`; confirmar qual lockfile deve ser mantido como fonte autoritativa.
- A API implementa apenas uma fonte SQLite real já existente; o conversor `.sor`, a ingestão, o registo de avarias e a autenticação continuam por desenvolver.

---

**Síntese para redação académica:** o projeto demonstra uma metodologia computacional ponta a ponta para previsão binária de falhas OTDR em dados simulados, com atributos temporais causais, separação por fibra, teste temporal com embargo, Random Forest/XGBoost, calibração isotónica e comparação com regras. É adequado descrever arquitetura e experimento reproduzível; não é válido apresentar os resultados atuais como validação operacional ou desempenho em redes reais sem recolha, calibração e avaliação externa.
