#!/usr/bin/env python3
"""
Gera o documento formatado em Word (.docx) do Capítulo III - Metodologia
conforme normas académicas (margens ABNT/APA, Arial 12pt, espaçamento 1,5,
tabelas formatadas e figuras de alta resolução incorporadas).
"""
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FIG_DIR = PROJECT_ROOT / "docs" / "capitulo3" / "figuras"
DOCX_OUT = PROJECT_ROOT / "docs" / "capitulo3" / "CAPITULO_III_METODOLOGIA.docx"

def set_cell_border(cell, **kwargs):
    """
    Define bordas de célula (top, bottom, left, right).
    kwargs: top={"sz": 12, "val": "single", "color": "000000"}
    """
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn('w:{}'.format(key)), str(val))

def create_document():
    doc = Document()
    
    # 1. Configuração de Margens Académicas (Superior e Esquerda 3 cm; Inferior e Direita 2 cm)
    for section in doc.sections:
        section.top_margin = Cm(3.0)
        section.left_margin = Cm(3.0)
        section.bottom_margin = Cm(2.0)
        section.right_margin = Cm(2.0)
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        
    # 2. Configuração de Estilos de Texto
    styles = doc.styles
    normal_style = styles['Normal']
    normal_style.font.name = 'Arial'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(6)
    normal_style.paragraph_format.space_before = Pt(0)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(18)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(16)
        run.font.name = 'Arial'
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(13.5)
        run.font.name = 'Arial'
        return p

    def add_p(text):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.font.name = 'Arial'
        run.font.size = Pt(12)
        return p

    def add_source(text):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run("Fontes: " + text)
        run.italic = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(80, 80, 80)
        run.font.name = 'Arial'
        return p

    def add_figure(img_path, caption, source="Elaboração própria com base no projeto."):
        if not img_path.exists():
            print(f"Aviso: imagem não encontrada: {img_path}")
            return
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(12)
        p_img.paragraph_format.space_after = Pt(4)
        run_img = p_img.add_run()
        run_img.add_picture(str(img_path), width=Inches(6.0))
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(2)
        run_cap = p_cap.add_run(caption)
        run_cap.bold = True
        run_cap.font.size = Pt(10)
        run_cap.font.name = 'Arial'
        
        p_src = doc.add_paragraph()
        p_src.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_src.paragraph_format.space_before = Pt(0)
        p_src.paragraph_format.space_after = Pt(12)
        run_src = p_src.add_run("Fonte: " + source)
        run_src.italic = True
        run_src.font.size = Pt(9)
        run_src.font.color.rgb = RGBColor(60, 60, 60)
        run_src.font.name = 'Arial'

    # INÍCIO DA REDAÇÃO DO CAPÍTULO
    add_title("CAPÍTULO III – METODOLOGIA")
    
    add_p("O presente capítulo descreve, de forma detalhada, reprodutível e sistemática, a metodologia científica e de engenharia de software adotada na conceção, desenvolvimento e validação do sistema OTDR Predict. O projeto consubstancia uma plataforma computacional concebida para a monitorização contínua de enlaces de fibra óptica, diagnóstico preditivo de anomalias estruturais e antecipação de falhas de conectividade com base em traços de Reflectometria Óptica no Domínio do Tempo (Optical Time-Domain Reflectometry — OTDR). Em cumprimento rigoroso dos princípios de integridade académica e transparência metodológica, ressalva-se que os dados experimentais em que assentam o treino e a avaliação dos modelos são de natureza simulada (synthetic data), não devendo os resultados numéricos ser extrapolados diretamente como garantia de desempenho operacional em redes comerciais de telecomunicações sem prévia recolha e calibração em ambiente real.")
    
    # 3.1
    add_h2("3.1 Desenho e Caracterização do Estudo")
    add_p("O estudo enquadra-se metodologicamente como uma investigação quantitativa, aplicada e de desenvolvimento de sistemas computacionais (design science research / software engineering experiment). A componente experimental assenta na simulação numérica estocástica de séries temporais de parâmetros físicos de propagação em fibras ópticas monomodo, na formulação de mecanismos causais de engenharia de atributos (features), na modelação preditiva supervisionada através de algoritmos de aprendizagem automática (Machine Learning) e no cotejo empírico rigoroso face a um sistema pericial determinístico baseado em regras de limiar e tendência. A denominação formal do desenho experimental (por exemplo, quase-experimental ou estudo de caso controlado) é [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].")
    add_p("O problema computacional é modelado formalmente como uma tarefa de classificação binária supervisionada. A variável-alvo estabelecida intitula-se failure_within_h, assumindo o valor unitário (1) caso o enlace monitorizado venha a sofrer uma interrupção funcional ou falha física dentro de um horizonte temporal de H dias (H = 7 dias no conjunto de dados ativo), e o valor nulo (0) no caso contrário. A falha física é caracterizada operacionalmente no simulador por dois limiares físicos mutuamente exclusivos: (i) no cenário de degradação progressiva, quando a perda pontual do evento dominante atinge ou ultrapassa o limiar crítico de atenuação fail_loss_db = 3.0 dB; (ii) no cenário de rotura súbita, quando ocorre o corte físico integral da fibra (event_type = 'fiber_cut'), associado a uma perda extrema de 40,0 dB e reflectância residual de -14,0 dB. Com vista a assegurar a idoneidade preditiva da tarefa, os registos cronológicos referentes ao momento exato em que a falha se consuma e as medições posteriores são imperativamente descartados do conjunto de treino, prevenindo que o classificador aprenda sobre eventos já ocorridos.")
    add_p("No plano setorial e institucional, o projeto insere-se no setor das telecomunicações e das redes ópticas de transporte e acesso (FTTH/backhaul). A documentação técnica indica a existência de um protocolo de recolha laboratorial estruturado em colaboração com a 'Eng. Alda' (docs/protocolo-laboratorio.md), focado na extração de ficheiros padronizados .sor (formato Telcordia SR-4731) a um comprimento de onda de 1550 nm. Não obstante, a denominação formal da universidade ou instituto de investigação onde a dissertação é apresentada, o país, a operadora de telecomunicações parceira, a localização geográfica das infraestruturas e a entidade jurídica titular dos dados são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].")
    add_p("A hipótese investigativa central declarada no código-fonte (backend/ml/models/baseline.py) postula que algoritmos de aprendizagem automática orientados a dados são capazes de superar sistemas de monitorização convencionais baseados em limiares e regras estáticas fixas, proporcionando uma maior antecedência temporal no envio de alertas preditivos sem provocar um acréscimo intolerável de falsos alarmes operacionais. O ciclo de desenvolvimento metodológico do projeto estruturou-se em cinco fases sequenciais, apresentadas na Figura 3.1.")
    
    add_figure(FIG_DIR / "figura_3_1_fases_metodologia.png",
               "Figura 3.1: Fases do desenvolvimento da metodologia de investigação e conceção do sistema OTDR Predict.",
               "Elaboração própria com base na estrutura técnica do projeto.")
    
    add_source("backend/ml/simulator/generate.py, backend/ml/train.py, backend/ml/models/baseline.py, docs/protocolo-laboratorio.md, docs/limitacoes.md.")

    # 3.2
    add_h2("3.2 Fonte e Coleta de Dados")
    add_p("O conjunto de dados em exploração no projeto não resulta de medições empíricas captadas por sondas físicas em redes de produção, consistindo integralmente num corpus de dados numéricos sintéticos gerado pelo motor de simulação desenvolvido especificamente para o projeto (backend/ml/simulator/generate.py). A utilização de dados sintéticos decorre da escassez pública de bases de dados temporais de OTDR que contenham históricos contínuos de degradação física até à rotura; com efeito, a análise preliminar de um dataset público referido como OTDR_data.csv revelou que a atenuação e a reflectância observadas mantinham-se invariantes no interior de cada classe, inviabilizando a modelação de trajetórias dinâmicas de avaria (docs/limitacoes.md). Os ficheiros, o URL de acesso e a licença original do OTDR_data.csv são [NÃO ENCONTRADO NO PROJETO – confirmar com o autor].")
    add_p("O ficheiro primário gerado encontra-se armazenado em formato tabular CSV no caminho data/synthetic/synthetic_measurements.csv, ocupando 31.012 linhas e 16 colunas de dados, complementado pelo ficheiro de metadados em formato JSON data/synthetic/synthetic_meta.json. A reprodução determinística do corpus é assegurada pela instanciação de um gerador pseudoaleatório numpy.random.default_rng(seed=42). A parametrização temporal compreende 200 fibras ópticas virtuais monitorizadas durante um período de 180 dias consecutivos, com data de início convencionada a 2026-01-01 e medições sistemáticas programadas para as 03:00 horas da madrugada. A primeira marca temporal observada no ficheiro é 2026-01-01T03:00:00 e a última é 2026-06-29T03:00:00. Com o intuito de simular as contingências operacionais de manutenção de rede, foi incorporada uma taxa de omissão aleatória de medições de 3% (missing_rate = 0.03) e uma margem temporal adicional de cauda de 30 dias (tail_days = 30), projetada para permitir que determinadas falhas ocorram para além da janela de observação direta de 180 dias.")
    add_p("O processo de amostragem assenta numa partição probabilística pré-definida em oito cenários operacionais: saudável (healthy: 70 fibras, 35,0%); evento estável (stable_event: 30 fibras, 15,0%); degradação reparada (degrade_repaired: 20 fibras, 10,0%); curvatura até à falha (bend_to_failure: 20 fibras, 10,0%); má emenda até à falha (bad_splice_to_failure: 18 fibras, 9,0%); conector sujo até à falha (dirty_connector_to_failure: 16 fibras, 8,0%); corte súbito (sudden_cut: 16 fibras, 8,0%); e escuta óptica (tapping: 10 fibras, 5,0%). A Figura 3.2 apresenta a distribuição das fibras por cenário e das medições por tipo de evento.")
    
    add_figure(FIG_DIR / "figura_3_2_distribuicao_cenarios_eventos.png",
               "Figura 3.2: Distribuição das fibras por cenário de simulação e das medições por tipo de evento dominante.",
               "Elaboração própria com base em synthetic_meta.json e synthetic_measurements.csv.")
               
    add_p("No que tange ao desbalanceamento de classes, o conjunto integral de 31.012 linhas regista apenas 447 instâncias positivas associadas ao rótulo failure_within_h == 1 (1,44% do total), o que representa uma proporção de cerca de 1 positivo para 68,4 negativos. Das 70 fibras com falha programada, apenas 56 falham na janela estrita de 180 dias. O descarte das 56 linhas na falha reduz o conjunto líquido para 30.956 medições e 391 positivos (1,26%).")
    
    # Tabela 3.1 no Word
    p_t1 = doc.add_paragraph()
    p_t1.paragraph_format.space_before = Pt(10)
    p_t1.paragraph_format.space_after = Pt(2)
    r_t1 = p_t1.add_run("Tabela 3.1: Dicionário das variáveis do contrato de dados do sistema OTDR Predict.")
    r_t1.bold = True
    r_t1.font.size = Pt(10)
    
    table1_data = [
        ["Variável", "Tipo", "Domínio / Valores", "Unidade", "Descrição Técnica"],
        ["fiber_id", "Texto", "Código fixo (ex.: F001)", "—", "Identificador unívoco, fixo e anónimo do enlace."],
        ["timestamp", "Data-Hora", "ISO 8601 (AAAA-MM-DDTHH:MM:SS)", "—", "Momento da aquisição da medição pelo OTDR."],
        ["fiber_length_km", "Real", "[2,0; 25,0]", "km", "Comprimento total do troço óptico."],
        ["wavelength_nm", "Inteiro", "1650 (constante no simulador)", "nm", "Comprimento de onda do laser de teste."],
        ["pulse_ns", "Inteiro", "{10, 30, 100}", "ns", "Largura de pulso temporal emitida pelo OTDR."],
        ["snr_db", "Real", "[11,4; 33,1]", "dB", "Relação sinal-ruído da curva retrodispersada."],
        ["total_loss_db", "Real", "[0,62; 47,35]", "dB", "Atenuação acumulada total ao longo do enlace."],
        ["n_events", "Inteiro", "[3; 8]", "Contagem", "Quantidade de descontinuidades detetadas."],
        ["max_event_loss_db", "Real", "[0,02; 40,00]", "dB", "Maior perda individual entre os eventos."],
        ["max_reflectance_db", "Real", "[-60,0; -14,0] ou nulo", "dB", "Reflectância do evento mais reflectivo."],
        ["event_position_m", "Real", "[0,0; 24.900,0]", "m", "Distância acumulada até ao evento dominante."],
        ["event_type", "Texto", "6 categorias ópticas", "—", "Tipologia: normal, dirty_conn, bad_splice, etc."],
        ["failure_within_h", "Binário", "{0, 1}", "—", "Alvo preditivo: 1 se falhar em H=7 dias; 0 caso contrário."],
        ["gt_*", "Misto", "Metadados de verificação", "—", "Colunas do simulador (nunca usadas como features)."]
    ]
    t1 = doc.add_table(rows=len(table1_data), cols=5)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, row in enumerate(table1_data):
        for c_idx, val in enumerate(row):
            cell = t1.cell(r_idx, c_idx)
            cell.text = val
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p_cell = cell.paragraphs[0]
            p_cell.paragraph_format.line_spacing = 1.15
            p_cell.paragraph_format.space_after = Pt(2)
            p_cell.paragraph_format.space_before = Pt(2)
            run_c = p_cell.runs[0]
            run_c.font.size = Pt(8.5)
            run_c.font.name = 'Arial'
            if r_idx == 0:
                run_c.bold = True
                set_cell_border(cell, top={"sz": 12, "val": "single", "color": "000000"},
                                       bottom={"sz": 8, "val": "single", "color": "000000"})
            elif r_idx == len(table1_data) - 1:
                set_cell_border(cell, bottom={"sz": 12, "val": "single", "color": "000000"})
                
    p_t1_s = doc.add_paragraph()
    p_t1_s.paragraph_format.space_before = Pt(2)
    p_t1_s.paragraph_format.space_after = Pt(10)
    r_t1_s = p_t1_s.add_run("Fonte: Adaptado de docs/contrato-de-dados.md e backend/ml/simulator/params.py.")
    r_t1_s.italic = True
    r_t1_s.font.size = Pt(8.5)

    add_source("backend/ml/simulator/generate.py, backend/ml/simulator/params.py, data/synthetic/synthetic_meta.json, docs/contrato-de-dados.md.")

    # 3.3
    add_h2("3.3 Pré-processamento e Gestão de Dados")
    add_p("O fluxo de tratamento e engenharia de dados segue uma metodologia estritamente causal, concebida para salvaguardar a fidelidade temporal e impedir categoricamente qualquer fenómeno de contaminação preditiva ou fuga de informação do futuro para o passado (data leakage). A distribuição empírica das grandezas físicas fundamentais antes do pré-processamento é apresentada na Figura 3.3.")
    
    add_figure(FIG_DIR / "figura_3_3_distribuicao_variaveis_fisicas.png",
               "Figura 3.3: Histogramas e distribuições empíricas das principais variáveis físicas do dataset sintético.",
               "Elaboração própria com base em data/synthetic/synthetic_measurements.csv.")
               
    add_p("As etapas de pré-processamento e transformação estruturam-se rigorosamente pela seguinte ordem cronológica de execução: (1) ordenação composta por (fiber_id, timestamp); (2) eliminação das linhas de falha consumada (gt_is_failure_row == 1), expurgando 56 medições; (3) imputação de max_reflectance_db com o valor sentinela físico REFL_FILL = -90,0 dB e criação da flag indicadora refl_missing; (4) cálculo causal da perda de referência por enlace através da mediana expansiva das primeiras 10 medições de cada fibra; (5) derivação de 29 características causais através de janelas temporais móveis ('7D' e '14D'), calculando declives por regressão linear, dispersões móveis, variáveis do instrumento e indicadores one-hot para os 5 tipos de evento anómalo; e (6) exclusão estrita de atalhos e metadados proibidos (fiber_id, timestamp, wavelength_nm, gt_*, fiber_length_km e n_obs). O pipeline completo é sintetizado na Figura 3.4.")
    
    add_figure(FIG_DIR / "figura_3_4_pipeline_preprocessamento.png",
               "Figura 3.4: Pipeline de pré-processamento e engenharia de características causais do sistema OTDR Predict.",
               "Elaboração própria com base em backend/ml/features.py e backend/ml/data.py.")
               
    add_p("No respeitante à partição e validação, o projeto define duas modalidades fundamentais: a partição por fibra (split = 'fiber'), que divide os 200 enlaces em 70% para treino (140 fibras) e 30% para teste (60 fibras) sob amostragem estratificada; e a partição agrupada por fibra e temporal com embargo (split = 'fiber_time'). Esta última fixa um corte temporal no percentil de 60% das medições ordenadas, restringindo o treino a datas anteriores a (corte - H) e o teste a datas posteriores ao corte. O intervalo de H = 7 dias que antecede o corte é expurgado (embargo temporal), prevenindo que os rótulos de treino incorporem observações que se sobreponham à janela temporal de teste. O esquema é ilustrado na Figura 3.5.")
    
    add_figure(FIG_DIR / "figura_3_5_divisao_treino_teste_embargo.png",
               "Figura 3.5: Esquema de partição agrupada por fibra com corte temporal e embargo de 7 dias (split=fiber_time).",
               "Elaboração própria com base em backend/ml/splits.py.")
               
    add_source("backend/ml/features.py, backend/ml/splits.py, backend/ml/data.py, backend/app/db.py, docs/ml-pipeline.md.")

    # 3.4
    add_h2("3.4 Arquitetura do Sistema Inteligente e Modelagem de Machine Learning")
    add_p("A arquitetura computacional do sistema OTDR Predict foi concebida sob o padrão de microsserviços desacoplados, integrando componentes analíticos de processamento offline e serviços de inferência e visualização em tempo real de execução (runtime). A Figura 3.6 apresenta o diagrama de arquitetura global e o fluxo bidirecional de dados de ponta a ponta.")
    
    add_figure(FIG_DIR / "figura_3_6_arquitetura_sistema.png",
               "Figura 3.6: Arquitetura do sistema inteligente OTDR Predict e fluxo de dados ponta a ponta.",
               "Elaboração própria com base na estrutura de backend e frontend do repositório.")
               
    add_p("No pipeline de aprendizagem automática, foram formalmente testados dois algoritmos supervisionados de ensemble: Random Forest Classifier (n_estimators=300, min_samples_leaf=5, max_features='sqrt', class_weight='balanced_subsample') e XGBoost Classifier (n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric='aucpr', scale_pos_weight=n_neg/n_pos). Como referência de controlo, foi formulada uma baseline pericial determinística por regras (backend/ml/models/baseline.py). A seleção dos limiares de decisão e a calibração de probabilidades com regressão isotónica foram executadas exclusivamente sobre previsões fora-da-dobra (OOF) geradas por StratifiedGroupKFold(n_splits=4) no treino, sem qualquer contacto com o teste. O modelo final XGBoost foi serializado em model_xgboost.joblib acompanhado do ficheiro model_xgboost.json, registando limiares calibrados de 0,3571 (alto) e 0,1786 (médio), com Brier OOF de 0,008376 e ECE OOF de 1,45 x 10^-18.")
    add_p("Por desenho de segurança (fail-safe), se a variável RISK_METHOD na configuração da API for rules ou se ocorrer qualquer erro de carregamento ou incompatibilidade de horizonte no modelo treinado, o serviço retrocede imediatamente para a baseline de regras sem interrupção do serviço. Fibras cuja medição aponte corte ou perda superior a 3,0 dB mantêm sempre a saída determinística das regras.")
    
    add_source("backend/app/config.py, backend/ml/train.py, backend/ml/serving.py, backend/requirements.txt, otdr-predict-front/package.json, start-dev.sh.")

    # 3.5
    add_h2("3.5 Métricas de Avaliação e Validação do Modelo")
    add_p("A avaliação quantitativa do desempenho preditivo não recorre à acurácia global devido à extrema raridade da classe de falha (1,26% de positivos), adotando antes uma matriz multidimensional composta por precisão por medição, recall, F1-score, área sob a curva Precision-Recall (AUC-PR), taxa de deteção por fibra a 30 dias, antecedência mediana do primeiro alarme, taxa de falsos alarmes por fibra saudável e falsos alarmes por 1.000 registos. A Tabela 3.4 apresenta os resultados reais consolidados em 20 divisões estocásticas na partição temporal com embargo (split=fiber_time).")
    
    # Tabela 3.2 no Word (Resultados fiber_time)
    p_t2 = doc.add_paragraph()
    p_t2.paragraph_format.space_before = Pt(10)
    p_t2.paragraph_format.space_after = Pt(2)
    r_t2 = p_t2.add_run("Tabela 3.2: Resultados empíricos médios (20 seeds) para a Partição Temporal com Embargo (split=fiber_time).")
    r_t2.bold = True
    r_t2.font.size = Pt(10)
    
    table2_data = [
        ["Modelo / Limiar", "Precisão (P)", "Recall (R)", "F1-Score", "AUC-PR", "Taxa Deteção", "Antecedência", "FA / 1.000 Reg."],
        ["Random Forest (F1 máx.)", "0,373 ± 0,128", "0,659 ± 0,142", "0,465 ± 0,063", "0,415 ± 0,075", "0,756 ± 0,083", "13,52 ± 2,67 d", "7,88 ± 6,10"],
        ["XGBoost (F1 máx.)", "0,371 ± 0,166", "0,576 ± 0,183", "0,415 ± 0,097", "0,362 ± 0,074", "0,731 ± 0,120", "12,42 ± 3,57 d", "9,14 ± 7,02"],
        ["RF @ FA Regras", "0,456 ± 0,327", "0,171 ± 0,188", "0,210 ± 0,187", "0,415 ± 0,075", "0,377 ± 0,223", "6,12 ± 2,61 d", "1,32 ± 2,30"],
        ["XGB @ FA Regras", "0,491 ± 0,278", "0,210 ± 0,180", "0,259 ± 0,177", "0,362 ± 0,074", "0,442 ± 0,186", "7,08 ± 3,32 d", "2,04 ± 2,52"],
        ["Regras (Baseline)", "0,582 ± 0,259", "0,396 ± 0,121", "0,458 ± 0,068", "0,384 ± 0,070", "0,655 ± 0,081", "5,55 ± 1,74 d", "2,31 ± 2,50"]
    ]
    t2 = doc.add_table(rows=len(table2_data), cols=8)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, row in enumerate(table2_data):
        for c_idx, val in enumerate(row):
            cell = t2.cell(r_idx, c_idx)
            cell.text = val
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p_cell = cell.paragraphs[0]
            p_cell.paragraph_format.line_spacing = 1.15
            p_cell.paragraph_format.space_after = Pt(2)
            p_cell.paragraph_format.space_before = Pt(2)
            run_c = p_cell.runs[0]
            run_c.font.size = Pt(8.5)
            run_c.font.name = 'Arial'
            if r_idx == 0:
                run_c.bold = True
                set_cell_border(cell, top={"sz": 12, "val": "single", "color": "000000"},
                                       bottom={"sz": 8, "val": "single", "color": "000000"})
            elif r_idx == len(table2_data) - 1:
                set_cell_border(cell, bottom={"sz": 12, "val": "single", "color": "000000"})
                
    p_t2_s = doc.add_paragraph()
    p_t2_s.paragraph_format.space_before = Pt(2)
    p_t2_s.paragraph_format.space_after = Pt(10)
    r_t2_s = p_t2_s.add_run("Fonte: backend/ml/artifacts/results_fiber_time.csv.")
    r_t2_s.italic = True
    r_t2_s.font.size = Pt(8.5)

    add_figure(FIG_DIR / "figura_3_7_comparacao_metricas_modelos.png",
               "Figura 3.7: Comparação gráfica do desempenho entre modelos de Machine Learning e baseline por regras.",
               "Elaboração própria com base em results_fiber.csv e results_fiber_time.csv.")

    add_p("A análise rigorosa dos resultados comprova que não existe superioridade uniforme do Machine Learning: sob o limiar de F1 ótimo, os modelos de ML alcançam uma antecedência de alerta muito superior (12,4 a 13,5 dias face a 5,5 dias das regras) e maior taxa de deteção (73% a 76% vs. 65%), mas sofrem uma redução significativa na precisão (0,37 face a 0,58) e um aumento acentuado de falsos alarmes (7,9 a 9,1 por milhar de registos contra 2,3 das regras). Ademais, ao fixar a taxa de falsos alarmes dos modelos no mesmo patamar das regras (@FA_regras), o sistema determinístico de regras supera ambos os modelos em recall e taxa de deteção.")
    add_p("A análise de importância de características (Figura 3.8) confirma a forte dominância da perda localizada pontual e das variações face à referência (ev_now com 27,7%, ev_minus_ref com 14,3% e ev_med com 7,0%), refletindo a física do simulador.")
    
    add_figure(FIG_DIR / "figura_3_8_importancia_caracteristicas_xgboost.png",
               "Figura 3.8: Importância relativa das características no modelo final XGBoost.",
               "Elaboração própria com base em importance_xgboost.csv.")

    add_figure(FIG_DIR / "figura_3_9_curvas_avaliacao_matriz_confusao.png",
               "Figura 3.9: Curvas ROC, Precision-Recall e Matrizes de Confusão na validação temporal.",
               "Elaboração própria a partir de execução empírica do pipeline de modelação.")

    add_p("A verificação formal do sistema foi efetuada através da execução da suíte automatizada de testes do backend (pytest backend/tests -v), a qual executou com sucesso 53 testes automatizados (53 aprovados, 0 falhas, 100% de sucesso). As interfaces visuais do sistema desenvolvido são ilustradas na Figura 3.10 (Dashboard principal) e na Figura 3.11 (módulos de inventário e alertas).")
    
    add_figure(FIG_DIR / "figura_3_interface_dashboard.png",
               "Figura 3.10: Painel de controlo executivo (Dashboard) da interface do sistema OTDR Predict.",
               "Captura direta da aplicação em execução local (http://localhost:3000).")

    add_figure(FIG_DIR / "figura_3_interface_fibras.png",
               "Figura 3.11: Módulo de inventário de enlaces de fibra óptica e estado de atenuação.",
               "Captura direta da aplicação em execução local (http://localhost:3000/fibers).")

    add_source("backend/ml/evaluate.py, backend/ml/artifacts/results_fiber_time.csv, backend/ml/artifacts/comparison_fiber_time.txt, backend/tests/, docs/limitacoes.md.")

    # 3.6
    add_h2("3.6 Aspetos Éticos e Conformidade de Dados")
    add_p("Na sua versão atual assente em dados sintéticos, o sistema OTDR Predict não processa dados de natureza pessoal ou sensível, manipulando exclusivamente métricas físicas de atenuação óptica e metadados de engenharia de rede. Contudo, na perspetiva imperativa da futura transição para dados reais recolhidos em operadoras de telecomunicações, estabelecem-se requisitos mandatórios de conformidade: pseudonimização unívoca de identificadores de cabos (docs/contrato-de-dados.md); implementação de encriptação em trânsito (HTTPS/TLS 1.3) e em repouso (AES-256); conceção de camada robusta de autenticação e controlo de acessos baseado em papéis (RBAC); conformidade com a Lei de Proteção de Dados Pessoais de Angola (Lei n.º 22/11, de 17 de junho) e com o Regulamento Geral sobre a Proteção de Dados (RGPD - Regulamento UE 2016/679); segregação de chaves em ficheiros locais protegidos por .gitignore; e transparência algorítmica através do mecanismo de justificações técnicas em texto compreensível (reasons) para mitigar enviesamentos operacionais decorrentes de falsos alarmes.")
    
    add_source("docs/contrato-de-dados.md, docs/protocolo-laboratorio.md, docs/limitacoes.md, backend/.gitignore, otdr-predict-front/package.json.")

    # Salvar
    doc.save(str(DOCX_OUT))
    print(f"Documento Word salvo com sucesso em: {DOCX_OUT}")

if __name__ == "__main__":
    create_document()

