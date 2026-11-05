# Pontos a Confirmar com o Autor e Inconsistências Identificadas

Este documento sistematiza as lacunas documentais, as inconsistências técnicas e as questões em aberto detetadas durante a inspeção exaustiva do código-fonte, dados, modelos e documentação do projeto **OTDR Predict**. Serve de guião de esclarecimento com o autor/equipa de desenvolvimento e com a orientação académica antes da entrega final da dissertação.

---

## 1. Informações Não Encontradas no Projeto (`[NÃO ENCONTRADO NO PROJETO – confirmar com o autor]`)

1. **Contexto Institucional, Geográfico e Operacional:**
   - Não se encontra documentada a instituição de ensino superior ou de investigação onde a dissertação é submetida, nem o país, operadora de telecomunicações parceira ou entidade proprietária das infraestruturas de rede óptica monitorizadas.
   - Embora a documentação mencione um protocolo de recolha com a "Eng. Alda" (`docs/protocolo-laboratorio.md`), a filiação institucional formal, o laboratório físico e os operadores da rede estão omissos.

2. **Dados Reais de Redes de Fibra Óptica:**
   - Não existem dados reais no repositório. O diretório `data/real/` está ausente e o sistema opera exclusivamente em modo simulado.
   - Está em falta confirmar se já foram efetuadas medições reais em laboratório ou campo, qual o volume de enlaces/falhas recolhidos, as datas e a respetiva autorização de utilização e partilha para fins científicos.

3. **Definição Operacional e Física do Limiar de Falha:**
   - O projeto adota um valor fixo de perda máxima de evento de $3{,}0\text{ dB}$ (`fail_loss_db = 3.0`) como critério binário de falha de serviço. Está em falta a validação deste limiar à luz da norma ITU-T G.671 / G.652 e do orçamento de potência óptica (*optical power budget*) de transceivers e equipamentos de transmissão específicos.

4. **Divergência de Comprimento de Onda Óptico:**
   - O simulador sintético foi parametrizado para o comprimento de onda de $1650\text{ nm}$ (comprimento de onda típico de manutenção e monitorização *out-of-band* com filtro WDM), enquanto o protocolo de laboratório (`docs/protocolo-laboratorio.md`) indica $1550\text{ nm}$. Falta documentar a justificação física e operacional desta divergência.

5. **Origem e Licenciamento do Ficheiro Externo `OTDR_data.csv`:**
   - O ficheiro `docs/limitacoes.md` refere a análise de um dataset público prévio denominado `OTDR_data.csv`, concluindo que não permitiu extrair curvas de degradação temporal. Contudo, o ficheiro, o URL de proveniência, a publicação de origem e os termos de licenciamento não constam do repositório.

6. **Ambiente Computacional e Métricas de Eficiência Hardware:**
   - Não se encontram registados os tempos exatos de treino dos modelos, a memória RAM consumida, a utilização de GPU/CPU, nem os tempos médios de latência de inferência por lote no backend.

7. **Avaliação de Usabilidade e Testes com Utilizadores Finais:**
   - A interface web apresenta dashboards, inventário e centro de alertas em português direcionados para técnicos de telecomunicações, mas não existem registos de testes de usabilidade (e.g., SUS, testes empíricos com operadores ou validação em ambiente de NOC).

---

## 2. Inconsistências Técnicas Identificadas no Código e Documentação

1. **Estado Declarado no `README.md` versus Artefactos Efetivos:**
   - O ficheiro `README.md` (linhas 118–121) lista como tarefas futuras ("Por fazer"): *"modelo treinado e avaliação (RF / XGBoost / baseline simples; métricas por fibra e horizonte)"*.
   - **Inconsistência:** O código de treino (`backend/ml/train.py`), os artefactos com 20 seeds de avaliação (`backend/ml/artifacts/results_fiber.csv` e `results_fiber_time.csv`), o modelo treinado serializado (`model_xgboost.joblib`, `model_xgboost.json`), as importâncias de features e o código de serving em runtime já estão integralmente implementados e funcionais. O `README.md` encontra-se, portanto, desatualizado face ao estado do repositório.

2. **Divergência nas Contagens de Registos e Positivos:**
   - O ficheiro de dados brutos `synthetic_measurements.csv` e o ficheiro de metadados `synthetic_meta.json` contabilizam $31.012$ linhas e $447$ rótulos positivos ($1{,}44\%$).
   - O ficheiro de metadados do modelo final serializado (`model_xgboost.json`) indica `n_rows: 30956` e `n_pos: 391`.
   - **Explicação apurada no código:** A função `load_synthetic()` descarta automaticamente as $56$ linhas relativas ao dia exato em que a falha se consumou (`gt_is_failure_row == 1`), uma vez que após a falha não existe horizonte preditivo a antecipar. Isto reduz o dataset para $30.956$ medições ($31.012 - 56$) e o número de positivos para $391$ ($447 - 56$). Esta distinção matemática deve ser formalmente explicitada na dissertação para evitar aparente contradição de dados.

3. **Configuração Padrão do Método de Risco na API:**
   - O ficheiro `backend/app/config.py` define por padrão `risk_method: Literal["rules", "ml_model"] = "rules"`.
   - No relatório de verificação da API (`docs/verificacao-api.md`), constata-se a execução com `ml_model`, onde $143$ fibras operavam sob o classificador e $57$ sob regras (as fibras cortadas ou em estado de falha consumada mantêm imperativamente a saída determinística das regras). Deve esclarecer-se na dissertação qual é o método de risco preconizado como solução nuclear do estudo.

4. **Coexistência de Dois Gestores de Pacotes e Lockfiles no Frontend:**
   - O ficheiro `otdr-predict-front/package.json` declara `"packageManager": "pnpm@12.3.4"`.
   - Contudo, coexistem no diretório os ficheiros `pnpm-lock.yaml` ($123\text{ KB}$) e `package-lock.json` ($178\text{ KB}$). Deve confirmar-se com a equipa qual é a ferramenta oficial adotada para garantia de reproducibilidade das dependências.

5. **Nome do Pacote Frontend:**
   - Em `otdr-predict-front/package.json`, o atributo `"name"` permanece com o valor genérico `"my-project"`, em vez de refletir a nomenclatura do sistema `otdr-predict-front`.

6. **Presença da Biblioteca `@vercel/analytics`:**
   - O pacote `package.json` inclui `@vercel/analytics: 1.6.1`. Não está documentado se esta telemetria externa é recolhida em ambiente local ou institucional, o que suscita questões de privacidade e conformidade de rede se aplicada a operadoras reais.

---

## 3. Recomendações e Questões a Submeter ao Autor e Orientadora

1. **Validação do Protocolo Experimental:**
   - Confirmar formalmente se a abordagem comparativa em 20 sementes com partição agrupada e temporal com embargo de 7 dias (`fiber_time`) é aceite como o protocolo primário definitivo da tese.
2. **Interpretação Honesta do Desempenho do Modelo:**
   - Sublinhar perante o júri que os modelos de Machine Learning (Random Forest e XGBoost) alcançam maior antecedência temporal ($12$ a $13{,}5\text{ dias}$ vs. $5{,}5\text{ dias}$ das regras), mas apresentam uma taxa substancialmente superior de falsos alarmes; e que, ao igualar a taxa de falsos alarmes à da baseline, as regras revelam maior taxa de deteção e recall médio. A dissertação deve valorizar esta transparência científica em vez de reivindicar superioridade irrestrita do ML.
3. **Legislação e Ética:**
   - Clarificar se o enquadramento jurídico de referência para a versão com dados reais em Angola será a Lei de Proteção de Dados Pessoais de Angola (Lei n.º 22/11, de 17 de junho) em articulação com o Regulamento Geral sobre a Proteção de Dados (RGPD - Regulamento UE 2016/679) para colaborações internacionais.

