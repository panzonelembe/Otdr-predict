# CAPÍTULO III – METODOLOGIA

O presente capítulo descreve, de forma detalhada, reprodutível e sistemática, a metodologia científica e de engenharia de software adotada na conceção, desenvolvimento e validação do sistema **OTDR Predict**. O projeto consubstancia uma plataforma computacional concebida para a monitorização contínua de enlaces de fibra óptica, diagnóstico preditivo de anomalias estruturais e antecipação de falhas de conectividade com base em traços de Reflectometria Óptica no Domínio do Tempo (*Optical Time-Domain Reflectometry* — OTDR). Em cumprimento rigoroso dos princípios de integridade académica e transparência metodológica, ressalva-se que os dados experimentais em que assentam o treino e a avaliação dos modelos são de natureza simulada (*synthetic data*), não devendo os resultados numéricos ser extrapolados diretamente como garantia de desempenho operacional em redes comerciais de telecomunicações sem prévia recolha e calibração em ambiente real.

---

## 3.1 Desenho e Caracterização do Estudo

O estudo enquadra-se metodologicamente como uma investigação quantitativa, aplicada e de desenvolvimento de sistemas computacionais (*design science research / software engineering experiment*). A componente experimental assenta na simulação numérica estocástica de séries temporais de parâmetros físicos de propagação em fibras ópticas monomodo, na formulação de mecanismos causais de engenharia de atributos (*features*), na modelação preditiva supervisionada através de algoritmos de aprendizagem automática (*Machine Learning*) e no cotejo empírico rigoroso face a um sistema pericial determinístico baseado em regras de limiar e tendência. A denominação formal do desenho experimental (por exemplo, quase-experimental ou estudo de caso controlado) é [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

O problema computacional é modelado formalmente como uma tarefa de **classificação binária supervisionada**. A variável-alvo estabelecida intitula-se `failure_within_h` ($\mathcal{Y} \in \{0, 1\}$), assumindo o valor unitário ($1$) caso o enlace monitorizado venha a sofrer uma interrupção funcional ou falha física dentro de um horizonte temporal de $H$ dias ($H = 7\text{ dias}$ no conjunto de dados ativo), e o valor nulo ($0$) no caso contrário. A falha física é caracterizada operacionalmente no simulador por dois limiares físicos mutuamente exclusivos: (i) no cenário de degradação progressiva, quando a perda pontual do evento dominante atinge ou ultrapassa o limiar crítico de atenuação `fail_loss_db = 3.0 dB` ($\alpha_{\text{evento}} \ge 3{,}0\text{ dB}$); (ii) no cenário de rotura súbita, quando ocorre o corte físico integral da fibra (`event_type = "fiber_cut"`), associado a uma perda extrema de $40{,}0\text{ dB}$ e reflectância residual de $-14{,}0\text{ dB}$. Com vista a assegurar a idoneidade preditiva da tarefa, os registos cronológicos referentes ao momento exato em que a falha se consuma e as medições posteriores são imperativamente descartados do conjunto de treino, prevenindo que o classificador aprenda sobre eventos já ocorridos.

No plano setorial e institucional, o projeto insere-se no setor das telecomunicações e das redes ópticas de transporte e acesso (FTTH/backhaul). A documentação técnica indica a existência de um protocolo de recolha laboratorial estruturado em colaboração com a "Eng. Alda" (`docs/protocolo-laboratorio.md`), focado na extração de ficheiros padronizados `.sor` (formato Telcordia SR-4731) a um comprimento de onda de $1550\text{ nm}$. Não obstante, a denominação formal da universidade ou instituto de investigação onde a dissertação é apresentada, o país, a operadora de telecomunicações parceira, a localização geográfica das infraestruturas e a entidade jurídica titular dos dados são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

A hipótese investigativa central declarada no código-fonte (`backend/ml/models/baseline.py`) postula que algoritmos de aprendizagem automática orientados a dados são capazes de superar sistemas de monitorização convencionais baseados em limiares e regras estáticas fixas, proporcionando uma maior antecedência temporal no envio de alertas preditivos sem provocar um acréscimo intolerável de falsos alarmes operacionais.

O ciclo de desenvolvimento metodológico do projeto estruturou-se em cinco fases sequenciais e interdependentes, esquematizadas no diagrama de blocos apresentado na Figura 3.1.

Antes de expor a representação gráfica, apresenta-se o código Mermaid correspondente:

```mermaid
flowchart LR
    F1["Fase 1: Modelação Física e Simulação\n• 200 enlaces monomodo\n• Janela de 180 dias\n• 8 cenários estocásticos"] --> F2["Fase 2: Higienização e Features\n• Remoção das linhas de falha\n• 29 features causais\n• Janelas móveis 7D e 14D"]
    F2 --> F3["Fase 3: Partição e Isolamento\n• Agrupamento por fibra\n• Corte temporal (Q=0,6)\n• Embargo de H=7 dias"]
    F3 --> F4["Fase 4: Modelação e Avaliação\n• Random Forest e XGBoost\n• Calibração isotónica OOF\n• Comparação pareada (20 seeds)"]
    F4 --> F5["Fase 5: Arquitetura e Runtime\n• API REST em FastAPI\n• SQLite e fallback seguro\n• Frontend web Next.js 16"]
```

![Figura 3.1: Fases do desenvolvimento da metodologia de investigação e conceção do sistema OTDR Predict.](figuras/figura_3_1_fases_metodologia.png)

*Figura 3.1: Fases do desenvolvimento da metodologia de investigação e conceção do sistema OTDR Predict. Fonte: Elaboração própria com base na estrutura técnica do projeto.*

As fases operacionais desdobram-se conforme segue:
1. **Fase 1 (Modelação e Simulação Física):** parametrização dos coeficientes de propagação óptica e geração estocástica de séries temporais de reflectometria para 200 fibras ao longo de 180 dias sob semente pseudoaleatória controlada;
2. **Fase 2 (Higienização e Engenharia de Atributos Causais):** eliminação das linhas de falha consumada, tratamento temporal sem vazamento de informação (*anti-data leakage*) e computação de 29 variáveis preditivas derivadas;
3. **Fase 3 (Partição Estruturada com Embargo):** segregação agrupada dos enlaces ópticos e aplicação de corte temporal associado a um intervalo de embargo de 7 dias;
4. **Fase 4 (Treino, Calibração e Validação Pareada):** otimização dos classificadores Random Forest e XGBoost, calibração de probabilidades com regressão isotónica fora-da-dobra (*out-of-fold*) e teste empírico pareado em 20 divisões estocásticas face à baseline de regras;
5. **Fase 5 (Integração e Engenharia de Software):** desenvolvimento dos serviços de backend sob framework FastAPI, base de dados SQLite com sincronização automática e interface interativa em Next.js/React.

**Fontes:** [backend/ml/simulator/generate.py#L34-L124](backend/ml/simulator/generate.py), [backend/ml/train.py#L1-L40](backend/ml/train.py), [backend/ml/models/baseline.py#L1-L25](backend/ml/models/baseline.py), [docs/protocolo-laboratorio.md#L1-L20](docs/protocolo-laboratorio.md), [docs/limitacoes.md#L1-L15](docs/limitacoes.md).

---

## 3.2 Fonte e Coleta de Dados

O conjunto de dados em exploração no projeto não resulta de medições empíricas captadas por sondas físicas em redes de produção, consistindo integralmente num corpus de dados numéricos sintéticos gerado pelo motor de simulação desenvolvido especificamente para o projeto (`backend/ml/simulator/generate.py`). A utilização de dados sintéticos decorre da escassez pública de bases de dados temporais de OTDR que contenham históricos contínuos de degradação física até à rotura; com efeito, a análise preliminar de um dataset público referido como `OTDR_data.csv` revelou que a atenuação e a reflectância observadas mantinham-se invariantes no interior de cada classe, inviabilizando a modelação de trajetórias dinâmicas de avaria (`docs/limitacoes.md`). Os ficheiros, o URL de acesso e a licença original do `OTDR_data.csv` são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

O ficheiro primário gerado encontra-se armazenado em formato tabular CSV (*Comma-Separated Values*) no caminho `data/synthetic/synthetic_measurements.csv`, ocupando $31.012$ linhas e $16$ colunas de dados, complementado pelo ficheiro de metadados em formato JSON `data/synthetic/synthetic_meta.json`. A reprodução determinística do corpus é assegurada pela instanciação de um gerador pseudoaleatório `numpy.random.default_rng(seed=42)`. A parametrização temporal compreende $200$ fibras ópticas virtuais monitorizadas durante um período de $180\text{ dias}$ consecutivos, com data de início convencionada a $2026-01-01$ e medições sistemáticas programadas para as $03:00$ horas da madrugada. A primeira marca temporal observada no ficheiro é `2026-01-01T03:00:00` e a última é `2026-06-29T03:00:00`. Com o intuito de simular as contingências operacionais de manutenção de rede, foi incorporada uma taxa de omissão aleatória de medições de $3\%$ (`missing_rate = 0.03`) e uma margem temporal adicional de cauda de $30\text{ dias}$ (`tail_days = 30`), projetada para permitir que determinadas falhas ocorram para além da janela de observação direta de 180 dias.

O processo de amostragem não decorre de uma recolha populacional de fibras físicas, assentando numa partição probabilística pré-definida em oito cenários operacionais, cujos quantitativos e proporções constam da Figura 3.2 e da análise subsequente. Critérios formais de inclusão e exclusão de infraestruturas humanas ou instalações físicas são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

A Figura 3.2 ilustra a distribuição quantitativa das 200 fibras simuladas pelos oito cenários de degradação, em paralelo com a distribuição de frequência absoluta dos 31.012 registos pelas seis classes de eventos detectados.

![Figura 3.2: Distribuição das fibras por cenário de simulação e das medições por tipo de evento dominante.](figuras/figura_3_2_distribuicao_cenarios_eventos.png)

*Figura 3.2: Distribuição das fibras por cenário de simulação e das medições por tipo de evento dominante no corpus de dados sintéticos. Fonte: Elaboração própria com base em data/synthetic/synthetic_meta.json e data/synthetic/synthetic_measurements.csv.*

A caracterização dos oito cenários de simulação, discriminada no ficheiro de configuração `backend/ml/simulator/params.py`, decompõe-se nos seguintes moldes:
1. **Saudável (`healthy`):** $70\text{ fibras}$ ($35{,}0\%$). Enlaces sem defeitos estruturais, sujeitos apenas à atenuação linear da sílica ($0{,}25$ a $0{,}30\text{ dB/km}$ a $1650\text{ nm}$), perda nominal em conectores ($0{,}10$ a $0{,}25\text{ dB}$) e emendas ($0{,}02$ a $0{,}10\text{ dB}$), com modulação sazonal sinusoidal de amplitude térmica ($0{,}01$ a $0{,}05\text{ dB}$) e ruído gaussiano aditivo;
2. **Evento estável (`stable_event`):** $30\text{ fibras}$ ($15{,}0\%$). Fibras com anomalia mecânica ou óptica permanente e constante (atenuação pontual superior ao limiar anómalo de $0{,}30\text{ dB}$), sem tendência temporal de agravamento;
3. **Degradação reparada (`degrade_repaired`):** $20\text{ fibras}$ ($10{,}0\%$). Fibras que exibem uma degradação progressiva acentuada que atinge patamares elevados, seguida de intervenção técnica corretiva que restabelece os níveis normais de perda de referência antes do limiar de falha;
4. **Curvatura até à falha (`bend_to_failure`):** $20\text{ fibras}$ ($10{,}0\%$). Macrocrossuras que evoluem monotonicamente ao longo de $20$ a $90\text{ dias}$ até cruzarem a fronteira crítica de $3{,}0\text{ dB}$;
5. **Má emenda até à falha (`bad_splice_to_failure`):** $18\text{ fibras}$ ($9{,}0\%$). Degradação físico-química em ponto de fusão que evolui cumulativamente até atingir o limite de falha;
6. **Conector sujo até à falha (`dirty_connector_to_failure`):** $16\text{ fibras}$ ($8{,}0\%$). Acúmulo de poeiras ou contaminação na terminação óptica, implicando uma subida simultânea da perda por inserção e da reflectância óptica até um teto de $-25\text{ dB}$;
7. **Corte súbito (`sudden_cut`):** $16\text{ fibras}$ ($8{,}0\%$). Falhas mecânicas abruptas e não antecipáveis causadas por rotura de cabo, simulando acidentes de viação ou obras civis, concebidas expressamente para testar os limites de sensibilidade (*recall*) dos modelos;
8. **Escuta óptica (`tapping`):** $10\text{ fibras}$ ($5{,}0\%$). Introdução deliberada de uma microcurvatura para extração clandestina de sinal luminoso, caracterizada por um degrau repentino de atenuação sem agravamento temporal contínuo, devendo ser catalogada como incidente de cibersegurança e não como avaria mecânica.

No que tange ao desbalanceamento de classes, o conjunto integral de $31.012$ linhas regista apenas $447$ instâncias positivas associadas ao rótulo `failure_within_h == 1` ($1{,}44\%$ do total), o que representa uma proporção extrema de cerca de $1$ registo positivo para $68{,}4$ registos negativos. Ademais, embora existam $70$ fibras com falha programada, apenas $56$ delas colapsam no decurso da janela temporal estrita de 180 dias; as restantes 14 têm a falha posicionada na cauda de 30 dias subsequente. O pipeline de preparação de dados remove as $56$ linhas relativas ao dia exato da falha, resultando numa base líquida de treino de $30.956$ medições com $391$ positivos ($1{,}26\%$).

A Tabela 3.1 sintetiza o dicionário de dados formal estabelecido pelo contrato do sistema (`docs/contrato-de-dados.md`).

*Tabela 3.1: Dicionário das variáveis do contrato de dados do sistema OTDR Predict.*

| Nome da Variável | Tipo de Dado | Domínio / Valores | Unidade | Descrição Técnica e Operacional |
|:---|:---|:---|:---:|:---|
| `fiber_id` | Alfanumérico | Texto fixo (e.g., `F001`) | — | Identificador unívoco, fixo e anónimo do enlace óptico. |
| `timestamp` | Data-Hora | Formato ISO 8601 (`AAAA-MM-DDTHH:MM:SS`) | — | Momento cronológico de aquisição da medição pelo equipamento OTDR. |
| `fiber_length_km` | Numérico Real | Intervalo $[2{,}0;\, 25{,}0]$ | km | Comprimento total do troço óptico até ao ponto terminal detetado. |
| `wavelength_nm` | Inteiro | Constante em $1650$ no simulador | nm | Comprimento de onda do laser de teste (banda de manutenção U-band). |
| `pulse_ns` | Inteiro | Categorias $\{10, 30, 100\}$ | ns | Largura de pulso temporal emitida pelo laser de reflectometria. |
| `snr_db` | Numérico Real | Intervalo empírico $[11{,}4;\, 33{,}1]$ | dB | Relação sinal-ruído da curva retrodispersada adquirida. |
| `total_loss_db` | Numérico Real | Intervalo empírico $[0{,}62;\, 47{,}35]$ | dB | Atenuação acumulada total ao longo de todo o troço óptico medido. |
| `n_events` | Inteiro | Intervalo $[3;\, 8]$ eventos | Contagem | Quantidade de descontinuidades (conectores, fusões, defeitos) identificadas. |
| `max_event_loss_db` | Numérico Real | Intervalo empírico $[0{,}02;\, 40{,}00]$ | dB | Valor máximo de perda localizada entre todos os eventos detetados no traço. |
| `max_reflectance_db` | Numérico Real | Intervalo $[-60{,}0;\, -14{,}0]$ ou nulo | dB | Reflectância do evento mais reflexivo (nulo se não houver eventos reflectivos). |
| `event_position_m` | Numérico Real | Intervalo $[0{,}0;\, 24.900{,}0]$ | m | Distância métrica acumulada da origem até ao evento mais grave. |
| `event_type` | Categórico | 6 categorias funcionais | — | Tipologia classificada para o evento: `normal`, `dirty_connector`, `bad_splice`, `bending_event`, `fiber_tapping`, `fiber_cut`. |
| `failure_within_h` | Inteiro Binário | $\{0, 1\}$ | — | **Variável-Alvo**: $1$ se o enlace colapsar nos próximos $H=7$ dias; $0$ caso contrário. |
| `gt_scenario` | Categórico | 8 cenários de simulação | — | *Metadado de verificação*: Cenário físico configurado no gerador estocástico. |
| `gt_days_to_failure` | Numérico Real | Real positivo ou nulo | dias | *Metadado de verificação*: Contagem regressiva exata até à falha da fibra. |
| `gt_is_failure_row` | Inteiro Binário | $\{0, 1\}$ | — | *Metadado de verificação*: Flag sinalizadora do dia em que a falha se consumou. |

*Fonte: Adaptado de docs/contrato-de-dados.md e backend/ml/simulator/params.py.*

**Fontes:** [backend/ml/simulator/generate.py#L34-L160](backend/ml/simulator/generate.py), [backend/ml/simulator/params.py#L1-L70](backend/ml/simulator/params.py), [data/synthetic/synthetic_meta.json](data/synthetic/synthetic_meta.json), [docs/contrato-de-dados.md#L1-L45](docs/contrato-de-dados.md).

---

## 3.3 Pré-processamento e Gestão de Dados

O fluxo de tratamento e engenharia de dados segue uma metodologia estritamente causal, concebida para salvaguardar a fidelidade temporal e impedir categoricamente qualquer fenómeno de contaminação preditiva ou fuga de informação do futuro para o passado (*data leakage*). A distribuição empírica das grandezas físicas fundamentais antes do pré-processamento é apresentada na Figura 3.3.

![Figura 3.3: Histogramas e distribuições empíricas das principais variáveis físicas do dataset.](figuras/figura_3_3_distribuicao_variaveis_fisicas.png)

*Figura 3.3: Histogramas e distribuições empíricas das principais variáveis físicas do dataset sintético (N = 31.012 medições, 200 fibras). Fonte: Elaboração própria com base em data/synthetic/synthetic_measurements.csv.*

As etapas de pré-processamento e transformação estruturam-se rigorosamente pela seguinte ordem cronológica de execução, descrita em detalhe no pipeline esquematizado na Figura 3.4:

1. **Ordenação Cronológica e Agrupamento por Enlace:** os dados brutos são ordenados de forma ascendente pela chave composta `(fiber_id, timestamp)`, garantindo que cada linha de registo represente o estado físico da fibra num determinado instante do tempo;
2. **Higienização e Eliminação de Linhas de Falha Consumada:** todas as instâncias em que `gt_is_failure_row == 1` são removidas da base analítica. Uma vez que o enlace óptico já se encontra inoperacional, a tarefa preditiva cessa o seu objeto, evitando enviesamento no cálculo das probabilidades de antecipação;
3. **Tratamento de Valores Omissos e Imputação Causal:** a coluna `max_reflectance_db` exibe ausência de valores nas instâncias em que não existem descontinuidades reflectivas no enlace. Em conformidade com o módulo `backend/ml/features.py`, estas omissões são imputadas com a constante sentinela `REFL_FILL = -90.0 dB`, valor físico situado significativamente abaixo do limiar de ruído óptico de reflectância de conectores e emendas. Cria-se concomitantemente uma variável indicadora booleana `refl_missing`;
4. **Estabelecimento da Referência Histórica Causal (*Baseline Loss*):** o cálculo da perda de referência de cada fibra ($\alpha_{\text{ref}}$) obedece à regra causal `_ref(s, n_ref=10)`. Para cada instante $t$, calcula-se a mediana cumulativa em janela expansiva das primeiras $10$ medições observadas até esse momento. Desta forma, a referência nunca incorpora medições do futuro, estabilizando-se em definitivo após o 10.º registo;
5. **Engenharia de Atributos Temporais Dinâmicos (29 Features):** sobre as séries de atenuação do pior evento (`max_event_loss_db`) e de perda total (`total_loss_db`), são aplicadas janelas móveis baseadas em tempo contínuo (`"7D"` e `"14D"`), e não em contagem fixa de observações, mantendo a integridade perante os $3\%$ de dias omissos. São derivados os seguintes conjuntos de características:
   - *Métricas pontuais e relativas:* perda pontual do evento (`ev_now`), mediana suavizada das últimas 3 medições (`ev_med`), desvio face à perda de referência (`ev_minus_ref`), primeira diferença diária (`ev_diff1`), desvio de perda total (`tl_minus_ref`), desvio no número de eventos (`n_events_minus_ref`) e desvio de reflectância (`refl_minus_ref`);
   - *Tendências e dispersão em janela temporal:* inclinação por regressão linear ordinária em janelas de tempo (`ev_slope_7D`, `ev_slope_14D`, `tl_slope_14D`), desvio-padrão móvel (`ev_std_7D`, `ev_std_14D`), amplitude inter-extremos (`ev_range_7D`, `ev_range_14D`) e contagem efetiva de pontos válidos (`n_pts_7D`, `n_pts_14D`);
   - *Variáveis operacionais do instrumento:* relação sinal-ruído (`snr_db`), largura de pulso (`pulse_ns`), indicador de alteração recente de pulso (`pulse_changed`), deslocamento absoluto da posição do evento (`pos_shift_m`) e dias decorridos desde a medição precedente (`gap_days`);
   - *Codificação de anomalias e persistência:* codificação *one-hot* para os cinco tipos de eventos anómalos (`type_bad_splice`, `type_bending_event`, `type_dirty_connector`, `type_fiber_tapping`, `type_fiber_cut`), ficando a categoria `normal` como referência implícita, associada à variável de persistência contínua `days_in_event` (número acumulado de dias em que o evento atual se mantém ativo);
6. **Prevenção Estrita de Vazamento de Informação:** são terminantemente expurgadas da matriz final de treino as variáveis que possam atuar como atalhos espúrios de identificação da fibra ou de localização temporal: `fiber_id`, `timestamp`, `wavelength_nm` (invariante a 1650 nm), as variáveis do gerador `gt_*`, bem como `fiber_length_km` e `n_obs` (excluídas por padrão via `--drop`). A matriz final de atributos fica configurada com exatamente $29$ colunas numéricas ($X \in \mathbb{R}^{30.956 \times 29}$).

A Figura 3.4 apresenta o diagrama de blocos sequencial de todo o fluxo de pré-processamento e engenharia de características.

O código Mermaid associado ao pipeline é expresso seguidamente:

```mermaid
flowchart TD
    A["1. Entrada de Dados Brutos\n• CSV sintético: 31.012 linhas e 16 colunas\n• Ordenação composta: (fiber_id, timestamp)"] --> B["2. Higienização e Limpeza\n• Exclusão de linhas com gt_is_failure_row == 1\n• Remoção de 56 linhas na falha (Base líquida: 30.956)"]
    B --> C["3. Tratamento Causal e Imputação\n• Imputação de max_reflectance_db (-90,0 dB)\n• Indicador booleano refl_missing\n• Perda de referência: mediana expansiva (primeiras 10 med.)"]
    C --> D["4. Engenharia de Características Causais\n• Janelas temporais móveis ('7D' e '14D')\n• Inclinações de regressão linear (ev_slope, tl_slope)\n• Variabilidade móvel (std, range, n_pts)\n• One-hot de 5 anomalias e persistência (days_in_event)"]
    D --> E["5. Blindagem Anti-Vazamento (Drop Features)\n• Exclusão de identificadores (fiber_id, timestamp)\n• Remoção de constantes e rótulos do gerador (gt_*)\n• Exclusão de atalhos espúrios (fiber_length_km, n_obs)"]
    E --> F["6. Matriz Final de Aprendizagem\n• Dimensão: X in R^(30.956 x 29) e y in {0, 1}^(30.956)\n• Prevalência de positivos: 391 / 30.956 = 1,26%"]
```

![Figura 3.4: Pipeline de pré-processamento e engenharia de características causais.](figuras/figura_3_4_pipeline_preprocessamento.png)

*Figura 3.4: Pipeline de pré-processamento e engenharia de características causais do sistema OTDR Predict. Fonte: Elaboração própria com base em backend/ml/features.py e backend/ml/data.py.*

No respeitante à partição e validação dos modelos, o projeto estabelece duas modalidades experimentais fundamentais, implementadas em `backend/ml/splits.py`:
- **Divisão Agrupada por Fibra (`split = "fiber"`):** os 200 enlaces são divididos aleatoriamente nas proporções de $70\%$ para treino ($140\text{ fibras}$) e $30\%$ para teste ($60\text{ fibras}$), sob amostragem estratificada pelo facto de a fibra registar ou não falha (`StratifiedGroupKFold`). Nenhuma fibra presente no conjunto de teste surge no conjunto de treino;
- **Divisão Agrupada por Fibra e Tempo com Embargo (`split = "fiber_time"`):** modalidade recomendada como referência científica nuclear da dissertação. Para além do agrupamento estrito por fibra, fixa-se um corte temporal no percentil de $60\%$ ($Q=0{,}60$) das marcas temporais ordenadas. O conjunto de treino é restrito às medições ocorridas em $t \le \text{corte} - H$; o conjunto de teste abrange apenas as fibras de teste com medições em $t \ge \text{corte}$. O intervalo intermédio de $H = 7\text{ dias}$ que antecede o corte é expurgado do treino (**embargo temporal**), impedindo categoricamente que os rótulos preditivos de treino incorporem observações que se sobreponham à janela temporal de teste.

A Figura 3.5 esquematiza visualmente o mecanismo de partição temporal com embargo.

O código Mermaid representativo do esquema temporal é o seguinte:

```mermaid
flowchart TD
    subgraph Particao_Temporal["Partição Agrupada Temporal com Embargo (fiber_time)"]
        direction LR
        A["Início do Estudo\n(2026-01-01)"] --- TR["Conjunto de Treino\n140 Fibras (70%)\nDatas <= Corte - H"]
        TR --- EMB["Embargo Temporal\nJanela H = 7 dias\n(Dados Descartados)"]
        EMB --- TE["Conjunto de Teste\n60 Fibras (30%)\nDatas >= Corte Temporal"]
        TE --- B["Fim da Janela\n(2026-06-29)"]
    end
    style EMB fill:#fce4d6,stroke:#c00000,stroke-width:2px,stroke-dasharray: 5 5
    style TR fill:#d9e1f2,stroke:#1f4e79,stroke-width:2px
    style TE fill:#fee9d6,stroke:#c55a11,stroke-width:2px
```

![Figura 3.5: Esquema de partição agrupada por fibra com corte temporal e embargo de 7 dias.](figuras/figura_3_5_divisao_treino_teste_embargo.png)

*Figura 3.5: Esquema de partição agrupada por fibra com corte temporal e embargo de 7 dias (split=fiber_time). Fonte: Elaboração própria com base em backend/ml/splits.py.*

Quanto ao armazenamento, os ficheiros CSV e JSON residem em `data/synthetic/`. A API materializa automaticamente uma base de dados local SQLite em `data/synthetic/otdr.sqlite`, reconstruindo os índices estruturais sempre que a data de modificação do CSV for mais recente que a do ficheiro SQLite (`backend/app/db.py`). Não foi encontrado versionamento formal com hashes criptográficos (e.g., DVC ou Git LFS), rastreamento automático de experiências (e.g., MLflow) ou estruturas separadas de armazenamento *raw/processed* [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

**Fontes:** [backend/ml/features.py#L1-L125](backend/ml/features.py), [backend/ml/splits.py#L1-L40](backend/ml/splits.py), [backend/ml/data.py#L1-L60](backend/ml/data.py), [backend/app/db.py#L1-L50](backend/app/db.py), [docs/ml-pipeline.md#L1-L35](docs/ml-pipeline.md).

---

## 3.4 Arquitetura do Sistema Inteligente e Modelagem de Machine Learning

A arquitetura computacional do sistema OTDR Predict foi concebida sob o padrão de microsserviços desacoplados, integrando componentes analíticos de processamento offline e serviços de inferência e visualização em tempo real de execução (*runtime*). A Figura 3.6 apresenta o diagrama de arquitetura global e o fluxo bidirecional de dados de ponta a ponta.

O código Mermaid que traduz formalmente a arquitetura do sistema é expresso abaixo:

```mermaid
flowchart LR
    subgraph Offline["Ambiente Offline: Simulação e Treino"]
        P["Parâmetros e 8 Cenários"] --> G["Simulador OTDR Python"]
        G --> C["synthetic_measurements.csv\n(31.012 registos)"]
        C --> F["Engenharia de Features Causais\n(29 atributos em ml/features.py)"]
        F --> SP["Partição fiber / fiber_time\n(Embargo de 7 dias)"]
        SP --> TR["Treino RF e XGBoost\nCalibração Isotónica OOF"]
        TR --> ART["Artefactos Serializados\n• model_xgboost.joblib\n• model_xgboost.json\n• importance_xgboost.csv"]
    end

    subgraph Runtime["Ambiente Runtime: Execução Local"]
        C --> DB[("SQLite: otdr.sqlite\n(Atualização Automática)")]
        DB --> API["API REST FastAPI (Uvicorn :8000)\n• /health, /meta, /fibers\n• /risk, /alerts, /measurements"]
        ART -. "Carregamento Opcional\n(RISK_METHOD=ml_model)" .-> SRV["Motor de Inferência (serving.py)\n• XGBoost Calibrado\n• Fallback Seguro para Regras"]
        DB --> RUL["Baseline por Regras (baseline.py)\n(Método Padrão do Sistema)"]
        RUL --> API
        SRV --> API
        API <== "JSON / REST via HTTP" ==> UI["Frontend Web Next.js 16\n(React 19, TypeScript, Tailwind)\n• Dashboard, Inventário, Alertas"]
        USR(("Técnico / Operador")) <--> UI
    end
```

![Figura 3.6: Arquitetura do sistema inteligente OTDR Predict e fluxo de dados ponta a ponta.](figuras/figura_3_6_arquitetura_sistema.png)

*Figura 3.6: Arquitetura do sistema inteligente OTDR Predict e fluxo de dados ponta a ponta. Fonte: Elaboração própria com base na estrutura de backend e frontend do repositório.*

No pipeline de aprendizagem automática, foram formalmente testados dois algoritmos supervisionados de conjunto (*ensemble learning*), confrontados com a baseline determinística de regras:
1. **Random Forest Classifier (`RandomForestClassifier`):** conjunto de árvores de decisão baseado em *bagging*, utilizando amostragem com reposição e subespaços aleatórios de atributos;
2. **XGBoost Classifier (`XGBClassifier`):** algoritmo baseado em *gradient boosting* extremo em árvores de regressão aditivas, optimizado com regularização;
3. **Sistema Pericial por Regras (Baseline):** algoritmo determinístico (`backend/ml/models/baseline.py`) que avalia a perda recente suavizada por mediana ($N=3$), a inclinação da reta de regressão na janela de $14\text{ dias}$ ($\text{slope} \ge 0{,}01\text{ dB/dia}$) e o número projetado de dias até cruzar o limiar de falha de $3{,}0\text{ dB}$. Classifica a fibra em quatro escalões qualitativos: `low`, `medium`, `high` e `failed`.

A mitigação do severo desbalanceamento de classes ($1{,}26\%$ de positivos no treino) foi endereçada por via algorítmica: no Random Forest foi configurado `class_weight="balanced_subsample"`; no XGBoost foi introduzido o fator de ponderação positiva `scale_pos_weight = (n_negativos / n_positivos)`. A parametrização dos modelos não decorreu de procedimentos automatizados de pesquisa em grelha (*GridSearchCV*) ou otimização bayesiana (*Optuna*), fixando-se hiperparâmetros de base ajustados ao domínio. A determinação do limiar ótimo de decisão ($\theta_{\text{ótimo}}$) foi realizada exclusivamente sobre as probabilidades fora-da-dobra (*out-of-fold* — OOF) do conjunto de treino geradas por `StratifiedGroupKFold(n_splits=4)`, selecionando o ponto de corte que maximiza a média harmónica $F_1$. Em complemento, foi calibrado um segundo limiar denominado `modelo@FA_regras`, ajustado para igualar com exatidão a taxa de falsos alarmes verificada na baseline de regras em fibras saudáveis de treino.

A Tabela 3.2 especifica a matriz integral de hiperparâmetros e algoritmos do sistema.

*Tabela 3.2: Algoritmos e configurações de hiperparâmetros implementados no projeto.*

| Algoritmo | Hiperparâmetros Configurados no Código | Tratamento de Desbalanceamento | Otimização de Limiar de Decisão |
|:---|:---|:---|:---|
| **Random Forest** | `n_estimators=300`, `min_samples_leaf=5`, `max_features="sqrt"`, `n_jobs=-1`, `random_state=seed` | `class_weight="balanced_subsample"` | Limiar de $F_1$ máximo em previsões OOF e limiar constrangido a $\text{FA}_{\text{regras}}$ |
| **XGBoost Classifier** | `n_estimators=300`, `max_depth=4`, `learning_rate=0.05`, `subsample=0.8`, `colsample_bytree=0.8`, `eval_metric="aucpr"`, `n_jobs=-1`, `random_state=seed`, `verbosity=0` | `scale_pos_weight = (n_{\text{neg}} / n_{\text{pos}})` calculado no treino | Limiar de $F_1$ máximo em previsões OOF e limiar constrangido a $\text{FA}_{\text{regras}}$ |
| **Baseline por Regras** | Suavização $N=3$ medições; janela de tendência de $14\text{ dias}$; mínimo de $5$ pontos; declive mínimo $0{,}01\text{ dB/dia}$; limiar anómalo $0{,}30\text{ dB}$; corte de falha $3{,}0\text{ dB}$; limiar alto em $80\%$ da falha; horizonte médio $3 \times H$; tolerância $0{,}10\text{ dB}$ | Não aplicável (modelo determinístico pericial) | Limiares estáticos definidos por regras de negócio |

*Fonte: backend/ml/train.py#L30-L75 e backend/ml/models/baseline.py#L20-L40.*

O processo de treino final foi executado sobre o corpus sintético completo, gerando o bundle serializado `model_xgboost.joblib` acompanhado do manifesto `model_xgboost.json`. Este registo atesta a gravação em `2026-10-28T12:22:50`, com $30.956$ linhas, $391$ positivos, limiar alto calibrado de $\theta_{\text{alto}} = 0{,}3571$ e limiar médio de $\theta_{\text{médio}} = 0{,}1786$ ($50\%$ do limiar alto). A calibração de probabilidades foi assegurada pelo ajuste de uma regressão isotónica monótona (`IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")`) aplicada sobre os scores OOF, atingindo um Brier Score OOF de $0{,}008376$ e um Erro de Calibração Esperado (ECE) OOF residual na ordem de $1{,}45 \times 10^{-18}$. O tempo total de computação, a infraestrutura de GPU/CPU e a memória RAM consumida são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

Na fase de inferência e execução (*serving*), o serviço `backend/ml/serving.py` aplica o modelo exclusivamente sobre a medição mais recente de cada enlace. Por desenho de segurança (*fail-safe*), se a variável `RISK_METHOD` no ficheiro `.env` for omitida ou configurada para `rules`, o sistema adota as regras estáticas. Caso seja configurado `RISK_METHOD=ml_model`, o sistema tenta carregar o bundle serializado; se o artefacto não existir, se o horizonte temporal diferir de $7$ dias ou se ocorrer qualquer exceção interna de inferência, o serviço captura a falha em registo de log e retrocede imediatamente para a saída das regras determinísticas, preservando a disponibilidade contínua da API. Fibras cuja última medição aponte estado de corte ou perda superior a $3{,}0\text{ dB}$ mantêm impreterivelmente o estado `failed` fornecido pelas regras.

A Tabela 3.3 resume o inventário tecnológico de linguagens, bibliotecas e ambientes que compõem o sistema.

*Tabela 3.3: Tecnologias, frameworks e versões de bibliotecas utilizadas no projeto.*

| Camada do Sistema | Tecnologia / Framework | Versão Declarada / Bloqueada | Evidência no Repositório |
|:---|:---|:---|:---|
| Ambiente de Execução | Python | 3.10 ou superior (validado em 3.10.12) | `README.md#L8-L13` e suíte pytest |
| Ambiente de Execução | Node.js | v24.21.0 presente no ambiente do sistema | Interpretador do sistema |
| Backend & API REST | FastAPI | 0.162.0 | `backend/requirements.txt#L4` |
| Servidor ASGI | Uvicorn | 0.54.0 | `backend/requirements.txt#L5` |
| Validação de Esquemas | Pydantic / Settings | 2.14.1 / 2.15.0 | `backend/requirements.txt#L6-L7` |
| Computação & Aprendizagem | NumPy | 2.2.6 | `backend/requirements.txt#L10` |
| Manipulação Estruturada | pandas | 2.3.3 | `backend/requirements.txt#L11` |
| Modelação Estatística | scikit-learn | 1.7.2 | `backend/requirements.txt#L12` |
| Gradient Boosting | XGBoost | 3.2.0 | `backend/requirements.txt#L13` |
| Serialização de Modelos | joblib | 1.6.0 | `backend/requirements.txt#L14` |
| Visualização Gráfica | Matplotlib | 3.10.9 | `backend/requirements.txt#L17` |
| Suíte de Testes | pytest | 9.1.1 | `backend/requirements.txt#L20` |
| Cliente HTTP de Teste | httpx | 0.28.1 | `backend/requirements.txt#L21` |
| Base de Dados Local | SQLite3 | Motor integrado na stdlib Python | `backend/app/db.py` |
| Framework Frontend | Next.js | 16.4.3 | `otdr-predict-front/package.json#L17` |
| Biblioteca de Interface | React / React DOM | ^19 (bloqueado em 19.2.4 no lockfile) | `otdr-predict-front/package.json#L18` |
| Tipagem Estática | TypeScript | 5.7.3 | `otdr-predict-front/package.json#L32` |
| Estilização CSS | Tailwind CSS | ^4.3.3 | `otdr-predict-front/package.json#L31` |
| Visualização Reativa | Recharts | ^3.10.1 | `otdr-predict-front/package.json#L20` |
| Cache & Fetching de Dados | SWR | ^2.5.1 | `otdr-predict-front/package.json#L22` |
| Gestores de Pacotes Front | pnpm e npm | pnpm 12.3.4 declarado (dois lockfiles) | `pnpm-lock.yaml` e `package-lock.json` |

*Fonte: backend/requirements.txt e otdr-predict-front/package.json.*

A estratégia de implantação (*deployment*) atual do sistema restringe-se à orquestração local através dos scripts `start-dev.sh` (Linux/macOS) e `start-dev.ps1` (Windows PowerShell), os quais iniciam em paralelo o servidor Uvicorn em `http://127.0.0.1:8000` e o servidor Next.js em `http://localhost:3000`. Contentorização com Docker, orquestração com Kubernetes ou publicação em infraestrutura cloud (AWS, Azure, GCP) são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

**Fontes:** [backend/app/config.py#L1-L85](backend/app/config.py), [backend/ml/train.py#L30-L100](backend/ml/train.py), [backend/ml/serving.py#L1-L80](backend/ml/serving.py), [backend/requirements.txt](backend/requirements.txt), [otdr-predict-front/package.json](otdr-predict-front/package.json), [start-dev.sh](start-dev.sh).

---

## 3.5 Métricas de Avaliação e Validação do Modelo

A avaliação quantitativa do desempenho preditivo não recorre à métrica convencional de acurácia global (*accuracy*), dado que a forte assimetria de classes ($1{,}26\%$ de positivos) tornaria um classificador trivial que previsse sempre a classe negativa artificialmente acurado ($98{,}74\%$), mascarando a incapacidade total de detetar avarias. Para mitigar esta limitação, o pipeline implementado em `backend/ml/evaluate.py` adota uma matriz multidimensional de métricas, decomposta em avaliações a nível de registo de medição, a nível de alarme por fibra e a nível de calibração probabilística:
- **Precisão por Medição ($P$):** proporção de alarmes verdadeiros entre todos os alertas disparados no horizonte de 7 dias;
- **Sensibilidade / Recall por Medição ($R$):** fração de medições em período crítico de pré-falha que foram devidamente identificadas;
- **$F_1$-Score ($F_1$):** média harmónica ponderada entre precisão e recall;
- **Área sob a Curva Precision-Recall ($\text{AUC-PR}$):** média ponderada das precisões (*Average Precision*), recomendada internacionalmente como a métrica de referência para avaliação em cenários com eventos severamente desbalanceados;
- **Taxa de Deteção de Falhas por Fibra (`detect_rate`):** percentagem de fibras com falha consumada que receberam pelo menos um alerta antecipado nos $30\text{ dias}$ precedentes;
- **Antecedência Mediana de Alerta (`lead_median_days`):** mediana dos dias decorridos entre o disparo do primeiro alarme e a data efetiva da rotura da fibra;
- **Taxa de Falsos Alarmes por Fibra Saudável (`fa_fiber_rate`):** percentagem de enlaces sadios que dispararam indevidamente algum alerta falso durante todo o período monitorizado;
- **Frequência de Falsos Alarmes por 1.000 Registos (`fa_per_1000_rows`):** densidade de alarmes falsos normalizada por milhar de medições operacionais;
- **Brier Score e Erro de Calibração Esperado (ECE):** calibração das probabilidades estimadas face às frequências relativas reais.

A Tabela 3.4 e a Tabela 3.5 apresentam os resultados numéricos reais apurados a partir dos artefactos de avaliação empírica consolidados em `backend/ml/artifacts/`, correspondentes à média e desvio-padrão de $20$ divisões estocásticas distintas (`seeds 0..19`).

*Tabela 3.4: Resultados médios (20 seeds) para a Partição Agrupada por Fibra (split=fiber).*

| Modelo / Variante de Limiar | Precisão ($P$) | Recall ($R$) | $F_1$-Score | AUC-PR | Taxa Deteção | Antecedência (dias) | Falsos Alarmes / Fibra | FA / 1.000 Registos |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Random Forest ($F_1$ máx.)** | $0{,}478 \pm 0{,}159$ | $0{,}523 \pm 0{,}141$ | $0{,}479 \pm 0{,}088$ | $0{,}492 \pm 0{,}089$ | $0{,}683 \pm 0{,}074$ | $10{,}50 \pm 2{,}33$ | $0{,}044 \pm 0{,}026$ | $2{,}080 \pm 1{,}885$ |
| **XGBoost ($F_1$ máx.)** | $0{,}449 \pm 0{,}142$ | $0{,}545 \pm 0{,}124$ | $0{,}472 \pm 0{,}081$ | $0{,}445 \pm 0{,}096$ | $0{,}704 \pm 0{,}087$ | $11{,}65 \pm 2{,}67$ | $0{,}068 \pm 0{,}038$ | $2{,}591 \pm 1{,}874$ |
| **RF @ $\text{FA}_{\text{regras}}$** | $0{,}774 \pm 0{,}168$ | $0{,}263 \pm 0{,}159$ | $0{,}356 \pm 0{,}174$ | $0{,}492 \pm 0{,}089$ | $0{,}465 \pm 0{,}146$ | $6{,}48 \pm 1{,}62$ | $0{,}014 \pm 0{,}018$ | $0{,}198 \pm 0{,}314$ |
| **XGB @ $\text{FA}_{\text{regras}}$** | $0{,}610 \pm 0{,}273$ | $0{,}258 \pm 0{,}192$ | $0{,}322 \pm 0{,}187$ | $0{,}445 \pm 0{,}096$ | $0{,}429 \pm 0{,}188$ | $7{,}47 \pm 2{,}82$ | $0{,}020 \pm 0{,}021$ | $0{,}334 \pm 0{,}511$ |
| **Regras (Baseline)** | $0{,}555 \pm 0{,}194$ | $0{,}351 \pm 0{,}085$ | $0{,}424 \pm 0{,}088$ | $0{,}365 \pm 0{,}068$ | $0{,}680 \pm 0{,}073$ | $5{,}78 \pm 1{,}69$ | $0{,}019 \pm 0{,}017$ | $1{,}030 \pm 1{,}114$ |

*Fonte: backend/ml/artifacts/results_fiber.csv.*

*Tabela 3.5: Resultados médios (20 seeds) para a Partição Temporal com Embargo (split=fiber_time).*

| Modelo / Variante de Limiar | Precisão ($P$) | Recall ($R$) | $F_1$-Score | AUC-PR | Taxa Deteção | Antecedência (dias) | Falsos Alarmes / Fibra | FA / 1.000 Registos |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Random Forest ($F_1$ máx.)** | $0{,}373 \pm 0{,}128$ | $0{,}659 \pm 0{,}142$ | $0{,}465 \pm 0{,}063$ | $0{,}415 \pm 0{,}075$ | $0{,}756 \pm 0{,}083$ | $13{,}52 \pm 2{,}67$ | $0{,}068 \pm 0{,}043$ | $7{,}883 \pm 6{,}099$ |
| **XGBoost ($F_1$ máx.)** | $0{,}371 \pm 0{,}166$ | $0{,}576 \pm 0{,}183$ | $0{,}415 \pm 0{,}097$ | $0{,}362 \pm 0{,}074$ | $0{,}731 \pm 0{,}120$ | $12{,}42 \pm 3{,}57$ | $0{,}121 \pm 0{,}099$ | $9{,}141 \pm 7{,}015$ |
| **RF @ $\text{FA}_{\text{regras}}$** | $0{,}456 \pm 0{,}327$ | $0{,}171 \pm 0{,}188$ | $0{,}210 \pm 0{,}187$ | $0{,}415 \pm 0{,}075$ | $0{,}377 \pm 0{,}223$ | $6{,}12 \pm 2{,}61$ | $0{,}017 \pm 0{,}021$ | $1{,}318 \pm 2{,}303$ |
| **XGB @ $\text{FA}_{\text{regras}}$** | $0{,}491 \pm 0{,}278$ | $0{,}210 \pm 0{,}180$ | $0{,}259 \pm 0{,}177$ | $0{,}362 \pm 0{,}074$ | $0{,}442 \pm 0{,}186$ | $7{,}08 \pm 3{,}32$ | $0{,}021 \pm 0{,}019$ | $2{,}039 \pm 2{,}523$ |
| **Regras (Baseline)** | $0{,}582 \pm 0{,}259$ | $0{,}396 \pm 0{,}121$ | $0{,}458 \pm 0{,}068$ | $0{,}384 \pm 0{,}070$ | $0{,}655 \pm 0{,}081$ | $5{,}55 \pm 1{,}74$ | $0{,}019 \pm 0{,}017$ | $2{,}315 \pm 2{,}504$ |

*Fonte: backend/ml/artifacts/results_fiber_time.csv.*

A comparação gráfica entre as duas modalidades de validação é ilustrada na Figura 3.7.

![Figura 3.7: Comparação gráfica do desempenho entre modelos de Machine Learning e baseline por regras.](figuras/figura_3_7_comparacao_metricas_modelos.png)

*Figura 3.7: Comparação gráfica do desempenho entre modelos de Machine Learning e baseline por regras sob partição por fibra (azul) e temporal com embargo (laranja) em 20 sementes. Fonte: Elaboração própria com base em results_fiber.csv e results_fiber_time.csv.*

A análise estritamente objetiva dos dados revela um resultado de grande relevância metodológica: **não existe superioridade uniforme ou incondicional dos modelos de Machine Learning face à baseline de regras**. 
- Sob a partição temporal (`fiber_time`), quando configurados para o limiar de $F_1$ máximo, os modelos Random Forest e XGBoost atingem, respetivamente, uma antecedência mediana de $13{,}5\text{ dias}$ e $12{,}4\text{ dias}$ (face a apenas $5{,}5\text{ dias}$ das regras) e uma taxa de deteção superior ($75{,}6\%$ e $73{,}1\%$ vs. $65{,}5\%$). Contudo, este ganho temporal é acompanhado por uma acentuada degradação na precisão ($0{,}373$ e $0{,}371$ contra $0{,}582$ das regras) e por um aumento drástico na geração de falsos alarmes ($7{,}88$ e $9{,}14$ alarmes falsos por milhar de linhas, face a $2{,}31$ das regras);
- O teste pareado (`comparison_fiber_time.txt`) demonstra que, em $F_1$-score, a diferença entre Random Forest e Regras é de apenas $+0{,}007$ com intervalo de confiança a $95\%$ $[-0{,}026;\, +0{,}039]$, contendo o zero e comprovando a inexistência de significância estatística. No caso do XGBoost, o $F_1$ é inclusivamente inferior ao das regras em $-0{,}043$ com IC $95\%$ $[-0{,}085;\, +0{,}002]$;
- Quando o limiar de decisão dos modelos ML é forçado a operar no mesmo nível de falsos alarmes da baseline (`@FA_regras`), os modelos perdem substancialmente a capacidade de deteção: o recall do Random Forest desaba para $0{,}171$ e o do XGBoost para $0{,}210$, ficando muito aquém dos $0{,}396$ obtidos pelo sistema determinístico de regras.

No domínio da interpretabilidade (*explainability*), foram extraídos os índices globais de importância de atributos do modelo XGBoost (`importance_xgboost.csv`), expressos graficamente na Figura 3.8. Não foram implementadas bibliotecas agnósticas de atribuição local de valores como SHAP (*SHapley Additive exPlanations*) ou LIME (*Local Interpretable Model-agnostic Explanations*) [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].

![Figura 3.8: Importância relativa das características no modelo final XGBoost.](figuras/figura_3_8_importancia_caracteristicas_xgboost.png)

*Figura 3.8: Importância relativa das características calculada para o modelo final XGBoost (N = 29 atributos). Fonte: Elaboração própria com base em backend/ml/artifacts/importance_xgboost.csv.*

Os resultados de importância evidenciam que a atenuação localizada recente domina as decisões preditivas: `ev_now` ($27{,}7\%$), `ev_minus_ref` ($14{,}3\%$) e `ev_med` ($7{,}0\%$) agregam cerca de metade de todo o poder discriminatório do modelo, seguidas pela largura de pulso (`pulse_ns`, $4{,}6\%$) e pelas métricas móveis de amplitude e variabilidade em janelas de 7 e 14 dias (`ev_range_14D`, `ev_range_7D`, `tl_minus_ref`).

A Figura 3.9 expõe as curvas ROC, Precision-Recall e as matrizes de confusão obtidas na avaliação de teste temporal representativa.

![Figura 3.9: Curvas ROC, Precision-Recall e Matrizes de Confusão na validação temporal.](figuras/figura_3_9_curvas_avaliacao_matriz_confusao.png)

*Figura 3.9: Curvas ROC, Precision-Recall e Matrizes de Confusão geradas para a validação temporal (split=fiber_time). Fonte: Elaboração própria a partir de execução empírica do pipeline de modelação.*

A verificação do sistema e a robustez do código foram avaliadas através da execução formal da suíte de testes unitários e de integração do backend. A execução do comando `/home/noelmy/Música/otdr-predict/.venv/bin/pytest backend/tests -v` sob ambiente Linux / Python 3.10.12 revelou a existência de **53 testes automatizados, tendo todos os 53 testes sido aprovados integralmente** ($100\%$ de sucesso, com duração de $22{,}08\text{ s}$ e $1$ aviso de descontinuação de biblioteca decorrente de `TestClient` com `httpx`). A suíte valida minuciosamente o gerador de simulação (5 testes), os contratos de rotas da API (5 testes), a persistência SQLite e paginação de fibras (10 testes), a causalidade e embargo do pipeline de ML (7 testes), o serving e tolerância a falhas do classificador (8 testes) e o comportamento do motor de regras em todos os cenários anómalos (18 testes).

Entre as limitações científicas expressamente reconhecidas (`docs/limitacoes.md`), destacam-se: (i) a natureza simulada dos dados, onde o modelo aprende pressupostos parametrizados e não física real de redes ópticas; (ii) a circularidade causal parcial decorrente de o alvo (`failure_within_h`) e a baseline de regras serem definidos com base na mesma grandeza física primária (`max_event_loss_db`); (iii) a presença de falhas mecânicas imprevisíveis (`sudden_cut`), que impõem um teto teórico superior de sensibilidade por volta de $75\%$; e (iv) a ausência de ingestão funcional de ficheiros reais `.sor`.

A Figura 3.10 documenta o painel de controlo principal da interface web Next.js, destacando a obrigatoriedade do banner informativo de dados simulados.

![Figura 3.10: Painel de controlo executivo (Dashboard) da interface do sistema OTDR Predict.](figuras/figura_3_interface_dashboard.png)

*Figura 3.10: Painel de controlo executivo (Dashboard) da interface web do OTDR Predict, exibindo KPIs operacionais e banner regulamentar de simulação. Fonte: Captura direta da aplicação em execução local (http://localhost:3000).*

A Figura 3.11 agrupa os módulos operacionais complementares da interface: o inventário de fibras monitorizadas, a visualização cronológica do traço de atenuação e o centro de triagem de alertas.

````carousel
![Inventário de Fibras Ópticas](figuras/figura_3_interface_fibras.png)
<!-- slide -->
![Detalhe do Enlace e Curva de Atenuação](figuras/figura_3_interface_detalhe.png)
<!-- slide -->
![Centro de Gestão de Alertas](figuras/figura_3_interface_alertas.png)
<!-- slide -->
![Painel de Metodologia Interativo](figuras/figura_3_interface_metodologia.png)
````

*Figura 3.11: Módulos da interface gráfica do OTDR Predict: Inventário, Detalhe Histórico de Atenuação, Centro de Alertas e Painel Metodológico. Fonte: Capturas de ecrã obtidas a partir de otdr-predict-front.*

**Fontes:** [backend/ml/evaluate.py#L1-L120](backend/ml/evaluate.py), [backend/ml/artifacts/results_fiber.csv](backend/ml/artifacts/results_fiber.csv), [backend/ml/artifacts/results_fiber_time.csv](backend/ml/artifacts/results_fiber_time.csv), [backend/ml/artifacts/comparison_fiber_time.txt](backend/ml/artifacts/comparison_fiber_time.txt), [backend/ml/artifacts/importance_xgboost.csv](backend/ml/artifacts/importance_xgboost.csv), [backend/tests/](backend/tests/), [docs/limitacoes.md#L1-L30](docs/limitacoes.md).

---

## 3.6 Aspetos Éticos e Conformidade de Dados

Na sua versão atual em dados sintéticos, o sistema OTDR Predict não processa dados pessoais de utilizadores, registos de tráfego de comunicações, identificadores de assinantes residenciais ou conteúdos informacionais transmitidos através da fibra óptica, operando exclusivamente sobre métricas físicas e metadados de engenharia de rede (`total_loss_db`, `snr_db`, `event_position_m`). Por conseguinte, os riscos de violação direta da privacidade individual de clientes finais encontram-se mitigados pelo desenho do simulador.

Não obstante, na perspetiva imperativa da futura transição para dados reais recolhidos em operadores de telecomunicações ou laboratórios de transmissão, o projeto define requisitos rigorosos de conformidade e segurança:
1. **Pseudonimização e Anonimização Estrutural:** em conformidade com o contrato de dados (`docs/contrato-de-dados.md`), os identificadores dos circuitos reais devem ser obrigatoriamente submetidos a funções de dispersão unidirecional (*hash*) ou substituídos por códigos anónimos invariantes (e.g., `L001`, `F001`). O mapa físico de correlação entre códigos anónimos e localizações geográficas concretas de caixas de emenda subterrâneas (*splitters*) deve residir isolado sob custódia da operadora de rede;
2. **Encriptação e Segurança de Dados em Trânsito e Repouso:** a versão de desenvolvimento opera em canal HTTP desprotegido em `127.0.0.1:8000` e sem encriptação de ficheiros locais SQLite. A transição para dados confidenciais de infraestruturas críticas nacionais exige a implementação de canais cifrados HTTPS/TLS 1.3 e encriptação AES-256 no armazenamento de ficheiros binários `.sor`;
3. **Autenticação e Controlo de Acessos:** o sistema atual não possui qualquer módulo de autenticação ou mecanismo de controlo de acessos baseado em perfis funcionais (RBAC — *Role-Based Access Control*), sendo o desenvolvimento desta camada expressamente listado como obrigatório antes da incorporação de dados reais confidenciais (`docs/limitacoes.md`);
4. **Legislação Aplicável e Consentimento Institucional:** quando aplicado a infraestruturas instaladas em Angola, o tratamento de dados de monitorização rege-se pelos ditames da **Lei de Proteção de Dados Pessoais de Angola (Lei n.º 22/11, de 17 de junho)**, exigindo autorização formal expressa da entidade operadora e, subsidiariamente, em caso de tratamento no quadro da cooperação com instituições da União Europeia, pelas diretrizes do **Regulamento Geral sobre a Proteção de Dados (RGPD - Regulamento UE 2016/679)** no que diz respeito ao sigilo das telecomunicações e infraestruturas críticas;
5. **Gestão de Segredos e Chaves Criptográficas:** as variáveis de ambiente residem em ficheiros locais (`.env` no backend e `.env.local` no frontend), existindo ficheiros modelo de exemplo (`.env.example`) e garantindo-se a exclusão das chaves privadas através do ficheiro `.gitignore`;
6. **Mitigação de Enviesamento Algorítmico (*Algorithmic Bias*):** o risco ético nuclear reside na indução de decisões operacionais erróneas através de alertas falsos excessivos (deslocamento inútil de equipas técnicas ao terreno com custos energéticos e operacionais desnecessários) ou, inversamente, na não deteção de roturas iminentes em circuitos de emergência hospitalar ou telecomunicações prioritárias. O sistema mitiga este enviesamento através do mecanismo de transparência técnica `reasons`, o qual emite em texto compreensível para humanos os motivos matemáticos e físicos que conduziram à classificação de cada alerta;
7. **Licenciamento de Software e Dependências:** as bibliotecas Python (FastAPI, scikit-learn, XGBoost, pandas, NumPy) e as dependências Node.js/React são regidas por licenças de código aberto permissivas (BSD, Apache 2.0, MIT). Contudo, a licença formal do código-fonte do próprio projeto, bem como os direitos de redistribuição de artefactos de modelo, permanecem [NÃO ENCONTRADO NO PROJETO – confirmar com o autor]. Deve ainda confirmar-se a pertinência da permanência do componente de telemetria externa `@vercel/analytics: 1.6.1` no ficheiro de dependências do frontend.

**Fontes:** [docs/contrato-de-dados.md#L1-L20](docs/contrato-de-dados.md), [docs/protocolo-laboratorio.md#L1-L25](docs/protocolo-laboratorio.md), [docs/limitacoes.md#L20-L30](docs/limitacoes.md), [backend/.gitignore](backend/.gitignore), [otdr-predict-front/package.json](otdr-predict-front/package.json).

---

## 3.7 Pontos a Confirmar com o Autor e Inconsistências Identificadas

Para efeitos de auditoria científica e consolidação com o autor e orientador da dissertação, assinalam-se as seguintes inconsistências materiais e lacunas de informação apuradas no repositório:
1. **Desatualização do `README.md`:** a secção de tarefas pendentes do `README.md` declara o treino de modelos de ML como uma etapa por realizar, quando na verdade o repositório já alberga o código de treino executado, as tabelas com 20 divisões de avaliação, a matriz de importância de atributos e os modelos XGBoost serializados;
2. **Divergência Contabilística de Registos:** o ficheiro bruto regista $31.012$ linhas e $447$ rótulos positivos, enquanto os metadados do modelo (`model_xgboost.json`) contabilizam $30.956$ linhas e $391$ positivos. Esta disparidade deve-se à eliminação metodológica das $56$ linhas do dia da falha consumada (`gt_is_failure_row == 1`), devendo ser explicitada na dissertação;
3. **Dualidade de Lockfiles no Frontend:** presença simultânea de `pnpm-lock.yaml` e `package-lock.json`, com declaração de `pnpm@12.3.4` no manifesto `package.json`, recomendando-se a uniformização em torno de uma ferramenta de gestão única;
4. **Metadados Institucionais e Dados Reais Omissos:** confirmação da afiliação institucional, universidade, operadora de telecomunicações parceira, dados reais recolhidos pelo protocolo de laboratório com a Eng. Alda e origem do ficheiro externo `OTDR_data.csv`.

**Fontes:** [README.md#L118-L121](README.md), [backend/ml/artifacts/model_xgboost.json](backend/ml/artifacts/model_xgboost.json), [otdr-predict-front/package.json](otdr-predict-front/package.json), [docs/capitulo3/PONTOS_A_CONFIRMAR.md](docs/capitulo3/PONTOS_A_CONFIRMAR.md).

