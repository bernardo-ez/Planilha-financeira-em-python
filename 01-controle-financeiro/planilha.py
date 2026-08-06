"""Exporta os lancamentos para uma planilha Excel (.xlsx).

A planilha gerada tem duas abas:
  - "Lançamentos": a tabela completa, com filtro e formatacao de moeda;
  - "Resumo": totais por categoria calculados com FORMULAS do Excel
    (SUMIFS), mais um grafico de barras e um de pizza.
"""

from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import banco

PASTA_SAIDA = Path(__file__).parent / "saidas"

# Estilos reaproveitados nas duas abas
FONTE_TITULO = Font(name="Calibri", size=14, bold=True, color="1F3864")
FONTE_CABECALHO = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FUNDO_CABECALHO = PatternFill("solid", fgColor="1F3864")
FUNDO_ZEBRA = PatternFill("solid", fgColor="F2F5FA")
_LINHA = Side(style="thin", color="BFBFBF")
BORDA_FINA = Border(left=_LINHA, right=_LINHA, top=_LINHA, bottom=_LINHA)
FORMATO_MOEDA = 'R$ #,##0.00'


def _escrever_cabecalho(aba, titulos, linha=1):
    """Escreve a linha de cabecalho da tabela ja formatada."""
    for coluna, titulo in enumerate(titulos, start=1):
        celula = aba.cell(row=linha, column=coluna, value=titulo)
        celula.font = FONTE_CABECALHO
        celula.fill = FUNDO_CABECALHO
        celula.alignment = Alignment(horizontal="center", vertical="center")
        celula.border = BORDA_FINA
    aba.row_dimensions[linha].height = 22


def _aba_lancamentos(aba, lancamentos):
    """Monta a aba com a tabela de lancamentos."""
    aba.title = "Lançamentos"
    _escrever_cabecalho(aba, ["ID", "Data", "Descrição", "Categoria", "Tipo", "Valor"])

    for indice, lancamento in enumerate(lancamentos):
        linha = indice + 2
        data = datetime.strptime(lancamento["data"], "%Y-%m-%d")

        aba.cell(row=linha, column=1, value=lancamento["id"])
        aba.cell(row=linha, column=2, value=data).number_format = "DD/MM/YYYY"
        aba.cell(row=linha, column=3, value=lancamento["descricao"])
        aba.cell(row=linha, column=4, value=lancamento["categoria"])
        aba.cell(row=linha, column=5, value=lancamento["tipo"])
        aba.cell(row=linha, column=6, value=lancamento["valor"]).number_format = FORMATO_MOEDA

        for coluna in range(1, 7):
            celula = aba.cell(row=linha, column=coluna)
            celula.border = BORDA_FINA
            if indice % 2 == 1:  # zebra: pinta uma linha sim, uma nao
                celula.fill = FUNDO_ZEBRA

    larguras = {"A": 6, "B": 12, "C": 34, "D": 16, "E": 10, "F": 14}
    for coluna, largura in larguras.items():
        aba.column_dimensions[coluna].width = largura

    ultima_linha = max(2, len(lancamentos) + 1)
    aba.auto_filter.ref = f"A1:F{ultima_linha}"
    aba.freeze_panes = "A2"  # o cabecalho fica fixo ao rolar a planilha


def _aba_resumo(aba, quantidade_lancamentos):
    """Monta a aba de resumo usando formulas do proprio Excel."""
    aba.title = "Resumo"
    ultima = max(2, quantidade_lancamentos + 1)
    faixa_valor = f"'Lançamentos'!$F$2:$F${ultima}"
    faixa_categoria = f"'Lançamentos'!$D$2:$D${ultima}"
    faixa_tipo = f"'Lançamentos'!$E$2:$E${ultima}"

    aba["A1"] = "Resumo por categoria"
    aba["A1"].font = FONTE_TITULO

    _escrever_cabecalho(aba, ["Categoria", "Entradas", "Saídas", "Saldo"], linha=3)

    primeira = 4
    for indice, categoria in enumerate(banco.CATEGORIAS):
        linha = primeira + indice
        aba.cell(row=linha, column=1, value=categoria)
        aba.cell(
            row=linha,
            column=2,
            value=f'=SUMIFS({faixa_valor},{faixa_categoria},$A{linha},{faixa_tipo},"entrada")',
        )
        aba.cell(
            row=linha,
            column=3,
            value=f'=SUMIFS({faixa_valor},{faixa_categoria},$A{linha},{faixa_tipo},"saida")',
        )
        aba.cell(row=linha, column=4, value=f"=B{linha}-C{linha}")

        for coluna in range(1, 5):
            celula = aba.cell(row=linha, column=coluna)
            celula.border = BORDA_FINA
            if coluna > 1:
                celula.number_format = FORMATO_MOEDA

    ultima_categoria = primeira + len(banco.CATEGORIAS) - 1
    linha_total = ultima_categoria + 1

    aba.cell(row=linha_total, column=1, value="TOTAL").font = Font(bold=True)
    for coluna in ("B", "C", "D"):
        celula = aba[f"{coluna}{linha_total}"]
        celula.value = f"=SUM({coluna}{primeira}:{coluna}{ultima_categoria})"
        celula.number_format = FORMATO_MOEDA
        celula.font = Font(bold=True)
        celula.border = BORDA_FINA
    aba[f"A{linha_total}"].border = BORDA_FINA

    for coluna, largura in {"A": 20, "B": 15, "C": 15, "D": 15}.items():
        aba.column_dimensions[coluna].width = largura

    # --- Grafico de barras: entradas x saidas por categoria ---
    grafico_barras = BarChart()
    grafico_barras.title = "Entradas x Saídas por categoria"
    grafico_barras.y_axis.title = "R$"
    grafico_barras.height = 9
    grafico_barras.width = 18

    dados = Reference(aba, min_col=2, max_col=3, min_row=3, max_row=ultima_categoria)
    rotulos = Reference(aba, min_col=1, min_row=primeira, max_row=ultima_categoria)
    grafico_barras.add_data(dados, titles_from_data=True)
    grafico_barras.set_categories(rotulos)
    aba.add_chart(grafico_barras, "F3")

    # --- Grafico de pizza: para onde foi o dinheiro ---
    grafico_pizza = PieChart()
    grafico_pizza.title = "Distribuição das saídas"
    grafico_pizza.height = 9
    grafico_pizza.width = 12

    dados_pizza = Reference(aba, min_col=3, min_row=3, max_row=ultima_categoria)
    grafico_pizza.add_data(dados_pizza, titles_from_data=True)
    grafico_pizza.set_categories(rotulos)
    aba.add_chart(grafico_pizza, "F22")


def exportar(mes=None, nome_arquivo=None):
    """Gera o arquivo .xlsx e devolve o caminho dele.

    Levanta ValueError quando nao ha lancamentos para exportar.
    """
    lancamentos = banco.listar_lancamentos(mes)
    if not lancamentos:
        raise ValueError("Nao ha lancamentos para exportar.")

    planilha = Workbook()
    _aba_lancamentos(planilha.active, lancamentos)
    _aba_resumo(planilha.create_sheet(), len(lancamentos))

    PASTA_SAIDA.mkdir(exist_ok=True)
    if nome_arquivo is None:
        sufixo = mes if mes else "completo"
        nome_arquivo = f"financas_{sufixo}.xlsx"
    caminho = PASTA_SAIDA / nome_arquivo

    planilha.save(caminho)
    return caminho
