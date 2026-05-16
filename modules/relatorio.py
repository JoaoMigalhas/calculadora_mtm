# =============================================================================
# modules/relatorio.py
# Gera o relatório Excel formatado em memória e retorna bytes para download
# Sem dependência do Streamlit — função pura que recebe dados e retorna bytes
# =============================================================================

import io
import pandas as pd
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Cores padrão do relatório
VERDE       = "1F6B2E"
VERDE_CLARO = "E8F5E9"
BRANCO      = "FFFFFF"


def _borda():
    """Retorna uma borda fina cinza para todas as células."""
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)


def _estilo_cabecalho(cel, texto: str):
    """Aplica fundo verde escuro com texto branco — usado nos cabeçalhos."""
    cel.value     = texto
    cel.font      = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    cel.fill      = PatternFill("solid", start_color=VERDE)
    cel.alignment = Alignment(horizontal="center", vertical="center")
    cel.border    = _borda()


def _estilo_dado(cel, valor, negrito: bool = False, cor_fundo: str = None):
    """Aplica estilo padrão a células de dados."""
    cel.value     = valor
    cel.font      = Font(name="Arial", bold=negrito, size=10)
    cel.fill      = PatternFill("solid", start_color=cor_fundo or BRANCO)
    cel.alignment = Alignment(horizontal="center", vertical="center")
    cel.border    = _borda()


def gerar_relatorio(historico: list, unidades: list) -> bytes:
    """
    Recebe o histórico de ações e a lista de unidades e gera um Excel
    formatado com duas abas:
      - 'Relatorio MTM':         ações detalhadas + totais + resumo por unidade
      - 'Comparativo por Unidade': tabela de tempo e produtividade por unidade

    Retorna bytes prontos para o st.download_button — sem gravar arquivo em disco.
    """
    wb  = Workbook()
    ws1 = wb.active
    ws1.title = "Relatorio MTM"
    ws2 = wb.create_sheet("Comparativo por Unidade")

    df_hist     = pd.DataFrame(historico)
    tempo_ciclo = df_hist["Min/peca"].sum()

    # =========================================================================
    # ABA 1 — Relatório MTM
    # =========================================================================

    # Título e data de geração
    ws1["A1"]      = "RELATORIO DE ANALISE MTM"
    ws1["A1"].font = Font(name="Arial", bold=True, size=14, color=VERDE)
    ws1["A2"]      = f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    ws1["A2"].font = Font(name="Arial", italic=True, size=9, color="888888")

    # Cabeçalho da tabela de ações na linha 4
    colunas = ["Acao", "Codigo", "Unidade", "Fator", "Freq (%)", "Qtd",
               "TMU/peca", "Seg/peca", "Min/peca"]
    larguras = [35, 10, 12, 8, 10, 8, 10, 10, 10]

    for ci, (nome_col, larg) in enumerate(zip(colunas, larguras), start=1):
        _estilo_cabecalho(ws1.cell(row=4, column=ci), nome_col)
        ws1.column_dimensions[get_column_letter(ci)].width = larg

    # Linhas de dados — cor alternada por linha para facilitar leitura
    for ri, linha in enumerate(historico, start=5):
        cor = VERDE_CLARO if ri % 2 == 0 else None
        for ci, chave in enumerate(colunas, start=1):
            _estilo_dado(ws1.cell(row=ri, column=ci), linha[chave], cor_fundo=cor)

    # Linha de totais
    tot_row = 5 + len(historico)
    _estilo_dado(ws1.cell(row=tot_row, column=1), "TOTAL",
                 negrito=True, cor_fundo=VERDE_CLARO)
    for ci in range(2, 9):
        _estilo_dado(ws1.cell(row=tot_row, column=ci), "", cor_fundo=VERDE_CLARO)
    _estilo_dado(ws1.cell(row=tot_row, column=9),
                 round(tempo_ciclo, 6), negrito=True, cor_fundo=VERDE_CLARO)

    # Bloco de resumo por unidade — duas linhas abaixo da tabela
    res_row = tot_row + 2
    ws1.cell(row=res_row, column=1).value = "RESUMO POR UNIDADE"
    ws1.cell(row=res_row, column=1).font  = Font(name="Arial", bold=True,
                                                  size=11, color=VERDE)

    for ci, titulo in enumerate(["Unidade", "Pecas base", "Tempo/unidade (min)",
                                  "Tempo/unidade (seg)", "Produtividade (un/h)"], start=1):
        _estilo_cabecalho(ws1.cell(row=res_row + 1, column=ci), titulo)

    for ui, u in enumerate(unidades, start=res_row + 2):
        fator_u = u["quantidade"]
        tempo_u = tempo_ciclo * fator_u
        prod_u  = round(60 / tempo_u, 1) if tempo_u > 0 else 0
        cor = VERDE_CLARO if ui % 2 == 0 else None
        _estilo_dado(ws1.cell(row=ui, column=1), u["unidade"],          cor_fundo=cor)
        _estilo_dado(ws1.cell(row=ui, column=2), int(fator_u),          cor_fundo=cor)
        _estilo_dado(ws1.cell(row=ui, column=3), round(tempo_u, 4),     cor_fundo=cor)
        _estilo_dado(ws1.cell(row=ui, column=4), round(tempo_u * 60, 2), cor_fundo=cor)
        _estilo_dado(ws1.cell(row=ui, column=5), prod_u,                cor_fundo=cor)

    ws1.freeze_panes = "A5"

    # =========================================================================
    # ABA 2 — Comparativo por Unidade
    # =========================================================================
    ws2["A1"]      = "COMPARATIVO DE PRODUTIVIDADE POR UNIDADE"
    ws2["A1"].font = Font(name="Arial", bold=True, size=13, color=VERDE)

    for ci, titulo in enumerate(["Unidade", "Pecas base", "Tempo ciclo (min/peca)",
                                  "Tempo/unidade (min)", "Tempo/unidade (seg)",
                                  "Produtividade (un/h)"], start=1):
        _estilo_cabecalho(ws2.cell(row=3, column=ci), titulo)

    for ci, larg in enumerate([18, 14, 26, 22, 22, 22], start=1):
        ws2.column_dimensions[get_column_letter(ci)].width = larg

    for ui, u in enumerate(unidades, start=4):
        fator_u = u["quantidade"]
        tempo_u = tempo_ciclo * fator_u
        prod_u  = round(60 / tempo_u, 1) if tempo_u > 0 else 0
        cor = VERDE_CLARO if ui % 2 == 0 else None
        _estilo_dado(ws2.cell(row=ui, column=1), u["unidade"],           cor_fundo=cor)
        _estilo_dado(ws2.cell(row=ui, column=2), int(fator_u),           cor_fundo=cor)
        _estilo_dado(ws2.cell(row=ui, column=3), round(tempo_ciclo, 6),  cor_fundo=cor)
        _estilo_dado(ws2.cell(row=ui, column=4), round(tempo_u, 4),      cor_fundo=cor)
        _estilo_dado(ws2.cell(row=ui, column=5), round(tempo_u * 60, 2), cor_fundo=cor)
        _estilo_dado(ws2.cell(row=ui, column=6), prod_u,                 cor_fundo=cor)

    # Salva em memória e retorna os bytes — sem criar arquivo em disco
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
