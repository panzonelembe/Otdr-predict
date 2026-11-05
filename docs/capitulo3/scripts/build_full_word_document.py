#!/usr/bin/env python3
"""
Script de conversão integral de docs/capitulo3/CAPITULO_III_METODOLOGIA.md para .docx.
Preserva integralmente o texto académico, todas as 5 tabelas formatadas segundo
as normas ABNT/APA, e todas as 11 figuras de alta resolução incorporadas.
Gera o ficheiro nas pastas:
1. docs/capitulo3/CAPITULO_III_METODOLOGIA.docx
2. otdr-predict-front/CAPITULO_III_METODOLOGIA.docx
3. /home/noelmy/Música/otdr-predict/CAPITULO_III_METODOLOGIA.docx
"""
import re
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DOCS_CAP3 = PROJECT_ROOT / "docs" / "capitulo3"
FIG_DIR = DOCS_CAP3 / "figuras"
MD_PATH = DOCS_CAP3 / "CAPITULO_III_METODOLOGIA.md"

DESTINATIONS = [
    DOCS_CAP3 / "CAPITULO_III_METODOLOGIA.docx",
    PROJECT_ROOT / "CAPITULO_III_METODOLOGIA.docx",
    PROJECT_ROOT / "otdr-predict-front" / "CAPITULO_III_METODOLOGIA.docx"
]

def set_cell_border(cell, **kwargs):
    """Define bordas elegantes em tabelas (estilo ABNT: borda superior e inferior)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = f'w:{edge}'
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn(f'w:{key}'), str(val))

def set_cell_shading(cell, color_hex):
    """Aplica sombreado de fundo numa célula."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.first_child_found_in("w:shd")
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)

def add_formatted_runs(paragraph, text, base_font_size=12, base_italic=False, base_color=(0, 0, 0)):
    """Divide texto com marcações markdown básicas (**negrito**, *itálico*, `código`, links) em runs."""
    # Remover links markdown [texto](url) -> texto
    clean_text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    # Substituir símbolos matemáticos KaTeX simples para texto legível
    clean_text = clean_text.replace(r'\mathcal{Y}', 'Y').replace(r'\in', '∈').replace(r'\mathbb{R}', 'R')
    clean_text = clean_text.replace(r'\le', '≤').replace(r'\ge', '≥').replace(r'\times', '×')
    clean_text = clean_text.replace(r'\pm', '±').replace(r'\alpha', 'α').replace(r'\theta', 'θ')
    clean_text = clean_text.replace(r'\text{', '').replace(r'}', '')
    clean_text = clean_text.replace('$', '')
    
    # Padrão para tokens: **bold**, *italic*, `code`
    pattern = re.compile(r'(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)')
    tokens = pattern.split(clean_text)
    
    for token in tokens:
        if not token:
            continue
        if token.startswith('**') and token.endswith('**'):
            run = paragraph.add_run(token[2:-2])
            run.bold = True
            run.italic = base_italic
        elif token.startswith('*') and token.endswith('*'):
            run = paragraph.add_run(token[1:-1])
            run.italic = True
        elif token.startswith('`') and token.endswith('`'):
            run = paragraph.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(base_font_size - 1.0)
            run.font.color.rgb = RGBColor(160, 20, 20)
            continue
        else:
            run = paragraph.add_run(token)
            run.italic = base_italic
            
        run.font.name = 'Arial'
        run.font.size = Pt(base_font_size)
        run.font.color.rgb = RGBColor(*base_color)

def parse_markdown_table(lines):
    """Converte linhas markdown em matriz de strings limpas."""
    rows = []
    for line in lines:
        line = line.strip()
        if not line.startswith('|'):
            continue
        # Ignorar linhas divisórias |---|---|
        if re.match(r'^\|[\s\-:|]+\|$', line):
            continue
        cells = [c.strip() for c in line.split('|')[1:-1]]
        rows.append(cells)
    return rows

def build_docx():
    print(f"Lendo markdown de: {MD_PATH}")
    md_content = MD_PATH.read_text(encoding="utf-8")
    lines = md_content.splitlines()

    doc = Document()

    # 1. Margens Normalizadas (Superior e Esquerda 3 cm; Inferior e Direita 2 cm)
    for section in doc.sections:
        section.top_margin = Cm(3.0)
        section.left_margin = Cm(3.0)
        section.bottom_margin = Cm(2.0)
        section.right_margin = Cm(2.0)
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)

    # 2. Configuração de Estilo Base Normal
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Arial'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.5
    normal_style.paragraph_format.space_after = Pt(6)
    normal_style.paragraph_format.space_before = Pt(0)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    idx = 0
    in_mermaid = False
    in_carousel = False
    carousel_images = []

    while idx < len(lines):
        line = lines[idx].strip()

        # Linhas vazias ou separadores
        if not line or line == '---':
            idx += 1
            continue

        # Blocos Mermaid (apresentar como caixa técnica de diagrama editável)
        if line.startswith('```mermaid'):
            in_mermaid = True
            mermaid_lines = []
            idx += 1
            while idx < len(lines) and not lines[idx].strip().startswith('```'):
                mermaid_lines.append(lines[idx])
                idx += 1
            idx += 1 # pula o fechamento ```
            in_mermaid = False
            
            p_box = doc.add_paragraph()
            p_box.paragraph_format.first_line_indent = Cm(0)
            p_box.paragraph_format.left_indent = Cm(0.8)
            p_box.paragraph_format.right_indent = Cm(0.8)
            p_box.paragraph_format.space_before = Pt(6)
            p_box.paragraph_format.space_after = Pt(8)
            p_box.paragraph_format.line_spacing = 1.15
            run_title = p_box.add_run("[Código Fonte Mermaid do Diagrama Estrutural]:\n")
            run_title.bold = True
            run_title.font.size = Pt(8.5)
            run_title.font.color.rgb = RGBColor(31, 78, 121)
            
            run_code = p_box.add_run("\n".join(mermaid_lines))
            run_code.font.name = 'Consolas'
            run_code.font.size = Pt(8.0)
            run_code.font.color.rgb = RGBColor(80, 80, 80)
            continue

        # Blocos de Carousel de Imagens
        if line.startswith('````carousel'):
            idx += 1
            c_imgs = []
            while idx < len(lines) and not lines[idx].strip().startswith('````'):
                cl = lines[idx].strip()
                m_img = re.search(r'!\[([^\]]*)\]\(([^)]+)\)', cl)
                if m_img:
                    cap, path = m_img.group(1), m_img.group(2)
                    c_imgs.append((cap, path))
                idx += 1
            idx += 1 # pular ````
            for cap, path in c_imgs:
                fname = Path(path).name
                img_f = FIG_DIR / fname
                if img_f.exists():
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.paragraph_format.space_before = Pt(8)
                    p_img.paragraph_format.space_after = Pt(2)
                    run_img = p_img.add_run()
                    run_img.add_picture(str(img_f), width=Inches(5.8))
                    
                    p_c = doc.add_paragraph()
                    p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_c.paragraph_format.space_before = Pt(1)
                    p_c.paragraph_format.space_after = Pt(6)
                    r_c = p_c.add_run(cap)
                    r_c.italic = True
                    r_c.font.size = Pt(9.5)
            continue

        # Imagens isoladas com legenda e fonte
        m_single_img = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)$', line)
        if m_single_img:
            cap, path = m_single_img.group(1), m_single_img.group(2)
            fname = Path(path).name
            img_f = FIG_DIR / fname
            if img_f.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(12)
                p_img.paragraph_format.space_after = Pt(4)
                run_img = p_img.add_run()
                # Ajustar largura
                run_img.add_picture(str(img_f), width=Inches(6.0))
            idx += 1
            # Verificar se a linha seguinte é legenda/fonte em itálico
            if idx < len(lines) and lines[idx].strip().startswith('*Figura'):
                f_cap = lines[idx].strip().strip('*')
                p_cap = doc.add_paragraph()
                p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_cap.paragraph_format.space_before = Pt(2)
                p_cap.paragraph_format.space_after = Pt(12)
                p_cap.paragraph_format.line_spacing = 1.15
                add_formatted_runs(p_cap, f_cap, base_font_size=9.5, base_italic=True, base_color=(50, 50, 50))
                idx += 1
            continue

        # Título Principal do Capítulo (# ...)
        if line.startswith('# '):
            title_text = line[2:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(24)
            p.paragraph_format.space_after = Pt(20)
            run = p.add_run(title_text)
            run.bold = True
            run.font.size = Pt(16)
            run.font.name = 'Arial'
            idx += 1
            continue

        # Títulos de Secção (## 3.1, ## 3.2, ...)
        if line.startswith('## '):
            h_text = line[3:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run(h_text)
            run.bold = True
            run.font.size = Pt(13.5)
            run.font.name = 'Arial'
            idx += 1
            continue

        # Subtítulos (### ...)
        if line.startswith('### '):
            h_text = line[4:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(h_text)
            run.bold = True
            run.font.size = Pt(12)
            run.font.name = 'Arial'
            idx += 1
            continue

        # Título de Tabela (*Tabela 3.X...*)
        if line.startswith('*Tabela 3.') and line.endswith('*'):
            t_cap = line.strip('*')
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(t_cap)
            run.bold = True
            run.font.size = Pt(10)
            run.font.name = 'Arial'
            idx += 1
            continue

        # Tabelas Markdown (| ... |)
        if line.startswith('|'):
            tbl_lines = []
            while idx < len(lines) and lines[idx].strip().startswith('|'):
                tbl_lines.append(lines[idx])
                idx += 1
            table_data = parse_markdown_table(tbl_lines)
            if table_data:
                n_rows = len(table_data)
                n_cols = max(len(r) for r in table_data)
                # Criar tabela docx
                table = doc.add_table(rows=n_rows, cols=n_cols)
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                for r_i, r_data in enumerate(table_data):
                    for c_i in range(n_cols):
                        val = r_data[c_i] if c_i < len(r_data) else ""
                        cell = table.cell(r_i, c_i)
                        cell.text = ""
                        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                        p_c = cell.paragraphs[0]
                        p_c.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_i == 0 else WD_ALIGN_PARAGRAPH.CENTER
                        p_c.paragraph_format.space_before = Pt(2)
                        p_c.paragraph_format.space_after = Pt(2)
                        p_c.paragraph_format.line_spacing = 1.15
                        
                        add_formatted_runs(p_c, val, base_font_size=8.5, base_italic=False)
                        
                        # Formatação de bordas e cabeçalho
                        if r_i == 0:
                            for run in p_c.runs:
                                run.bold = True
                            set_cell_shading(cell, "F2F2F2")
                            set_cell_border(cell, top={"sz": 12, "val": "single", "color": "000000"},
                                                  bottom={"sz": 8, "val": "single", "color": "000000"})
                        elif r_i == n_rows - 1:
                            set_cell_border(cell, bottom={"sz": 12, "val": "single", "color": "000000"})
                        else:
                            set_cell_border(cell, bottom={"sz": 4, "val": "dotted", "color": "D0D0D0"})
                # Espaço após tabela
                p_sp = doc.add_paragraph()
                p_sp.paragraph_format.space_before = Pt(0)
                p_sp.paragraph_format.space_after = Pt(6)
            continue

        # Linha de Fontes
        if line.startswith('Fontes:') or line.startswith('**Fontes:**'):
            p_f = doc.add_paragraph()
            p_f.paragraph_format.first_line_indent = Cm(0)
            p_f.paragraph_format.space_before = Pt(2)
            p_f.paragraph_format.space_after = Pt(12)
            p_f.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p_f, line, base_font_size=9.5, base_italic=True, base_color=(80, 80, 80))
            idx += 1
            continue

        # Legenda ou Fonte solta (*Fonte: ...*)
        if line.startswith('*Fonte:') and line.endswith('*'):
            p_s = doc.add_paragraph()
            p_s.paragraph_format.first_line_indent = Cm(0)
            p_s.paragraph_format.space_before = Pt(2)
            p_s.paragraph_format.space_after = Pt(10)
            p_s.paragraph_format.line_spacing = 1.15
            run = p_s.add_run(line.strip('*'))
            run.italic = True
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(90, 90, 90)
            idx += 1
            continue

        # Lista de Itens (1. ... ou - ...)
        if re.match(r'^(\d+\.|\-|\*)\s+', line):
            p_li = doc.add_paragraph()
            p_li.paragraph_format.first_line_indent = Cm(0)
            p_li.paragraph_format.left_indent = Cm(0.8)
            p_li.paragraph_format.space_before = Pt(2)
            p_li.paragraph_format.space_after = Pt(4)
            p_li.paragraph_format.line_spacing = 1.35
            add_formatted_runs(p_li, line, base_font_size=11.5)
            idx += 1
            continue

        # Parágrafo Normal de Texto Corrido
        p_norm = doc.add_paragraph()
        p_norm.paragraph_format.first_line_indent = Cm(1.25)
        p_norm.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_norm.paragraph_format.space_before = Pt(0)
        p_norm.paragraph_format.space_after = Pt(6)
        p_norm.paragraph_format.line_spacing = 1.5
        add_formatted_runs(p_norm, line, base_font_size=12.0)
        idx += 1

    # Gravar nas pastas destino
    for dest in DESTINATIONS:
        dest.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(dest))
        print(f"Salvo com sucesso em: {dest} (Tamanho: {dest.stat().st_size / 1024:.1f} KB)")

if __name__ == "__main__":
    build_docx()

