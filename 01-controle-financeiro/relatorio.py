"""Gera o relatorio mensal em PDF usando a biblioteca fpdf2.

O relatorio traz: os totais do mes em destaque, a tabela de gastos por
categoria com barra de proporcao e a lista dos maiores gastos.
"""

from datetime import datetime
from pathlib import Path

from fpdf import FPDF

import banco
from utilidades import data_para_br, mes_por_extenso, moeda

PASTA_SAIDA = Path(__file__).parent / "saidas"

AZUL = (31, 56, 100)
VERDE = (39, 124, 79)
VERMELHO = (176, 42, 42)
CINZA = (110, 110, 110)
CINZA_CLARO = (238, 240, 244)


class RelatorioPDF(FPDF):
    """PDF com cabecalho e rodape repetidos em todas as paginas."""

    def __init__(self, periodo):
        super().__init__()
        self.periodo = periodo
        self.set_auto_page_break(auto=True, margin=18)

    def header(self):
        self.set_fill_color(*AZUL)
        self.rect(0, 0, self.w, 26, style="F")

        self.set_xy(self.l_margin, 7)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 17)
        self.cell(0, 8, "Relatório Financeiro", align="L")

        self.set_xy(self.l_margin, 15)
        self.set_font("Helvetica", "", 10)
        self.cell(0, 6, self.periodo, align="L")

        self.set_text_color(0, 0, 0)
        self.set_y(36)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*CINZA)
        gerado_em = datetime.now().strftime("%d/%m/%Y às %H:%M")
        self.cell(0, 6, f"Gerado em {gerado_em}", align="L")
        self.set_y(-14)
        self.cell(0, 6, f"Página {self.page_no()}", align="R")
        self.set_text_color(0, 0, 0)


def _cartao(pdf, x, y, largura, titulo, valor, cor):
    """Desenha um retangulo com um numero em destaque (estilo 'card')."""
    altura = 22
    pdf.set_fill_color(*CINZA_CLARO)
    pdf.rect(x, y, largura, altura, style="F")
    pdf.set_fill_color(*cor)
    pdf.rect(x, y, 2.5, altura, style="F")  # faixa colorida na lateral

    pdf.set_xy(x + 6, y + 4)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*CINZA)
    pdf.cell(largura - 8, 5, titulo)

    pdf.set_xy(x + 6, y + 11)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*cor)
    pdf.cell(largura - 8, 7, moeda(valor))
    pdf.set_text_color(0, 0, 0)


def _secao(pdf, titulo):
    """Escreve o titulo de uma secao do relatorio."""
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(*AZUL)
    pdf.cell(0, 8, titulo)
    pdf.ln(9)
    pdf.set_text_color(0, 0, 0)


def _tabela_categorias(pdf, resumo, total_saidas):
    """Tabela: categoria | valor | % | barra de proporcao."""
    largura_util = pdf.w - pdf.l_margin - pdf.r_margin
    largura_barra = 60

    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*AZUL)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(55, 8, "  Categoria", fill=True)
    pdf.cell(35, 8, "Valor", align="R", fill=True)
    pdf.cell(20, 8, "%", align="R", fill=True)
    pdf.cell(largura_util - 110, 8, "", fill=True)
    pdf.ln(8)
    pdf.set_text_color(0, 0, 0)

    pdf.set_font("Helvetica", "", 9)
    for posicao, (categoria, valor) in enumerate(resumo):
        percentual = (valor / total_saidas * 100) if total_saidas else 0
        y_linha = pdf.get_y()

        if posicao % 2 == 1:
            pdf.set_fill_color(248, 249, 251)
            pdf.rect(pdf.l_margin, y_linha, largura_util, 7, style="F")

        pdf.set_xy(pdf.l_margin, y_linha)
        pdf.cell(55, 7, f"  {categoria}")
        pdf.cell(35, 7, moeda(valor), align="R")
        pdf.cell(20, 7, f"{percentual:.1f}%", align="R")

        # barra proporcional ao percentual
        x_barra = pdf.l_margin + 115
        pdf.set_fill_color(220, 224, 230)
        pdf.rect(x_barra, y_linha + 2, largura_barra, 3, style="F")
        pdf.set_fill_color(*AZUL)
        pdf.rect(x_barra, y_linha + 2, largura_barra * percentual / 100, 3, style="F")

        pdf.set_y(y_linha + 7)

    pdf.ln(2)


def _maiores_gastos(pdf, lancamentos, quantidade=6):
    """Lista os maiores gastos do periodo."""
    saidas = [l for l in lancamentos if l["tipo"] == "saida"]
    saidas.sort(key=lambda l: l["valor"], reverse=True)

    pdf.set_font("Helvetica", "", 9)
    for posicao, lancamento in enumerate(saidas[:quantidade], start=1):
        descricao = lancamento["descricao"]
        if len(descricao) > 45:
            descricao = descricao[:42] + "..."

        pdf.cell(8, 7, f"{posicao}.")
        pdf.cell(24, 7, data_para_br(lancamento["data"]))
        pdf.cell(80, 7, descricao)
        pdf.set_text_color(*CINZA)
        pdf.cell(35, 7, lancamento["categoria"])
        pdf.set_text_color(*VERMELHO)
        pdf.cell(0, 7, moeda(lancamento["valor"]), align="R")
        pdf.set_text_color(0, 0, 0)
        pdf.ln(7)


def gerar(mes, nome_arquivo=None):
    """Monta o PDF do mes informado (AAAA-MM) e devolve o caminho do arquivo."""
    lancamentos = banco.listar_lancamentos(mes)
    if not lancamentos:
        raise ValueError("Nao ha lancamentos nesse periodo.")

    numeros = banco.totais(mes)
    resumo = banco.resumo_por_categoria(mes, tipo="saida")

    pdf = RelatorioPDF(periodo=mes_por_extenso(mes).capitalize())
    pdf.add_page()

    # --- cartoes com os totais ---
    largura_util = pdf.w - pdf.l_margin - pdf.r_margin
    largura_cartao = (largura_util - 10) / 3
    y = pdf.get_y()
    _cartao(pdf, pdf.l_margin, y, largura_cartao, "Entradas", numeros["entradas"], VERDE)
    _cartao(pdf, pdf.l_margin + largura_cartao + 5, y, largura_cartao, "Saídas", numeros["saidas"], VERMELHO)
    cor_saldo = VERDE if numeros["saldo"] >= 0 else VERMELHO
    _cartao(pdf, pdf.l_margin + 2 * (largura_cartao + 5), y, largura_cartao, "Saldo", numeros["saldo"], cor_saldo)
    pdf.set_y(y + 26)

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*CINZA)
    taxa = (numeros["saldo"] / numeros["entradas"] * 100) if numeros["entradas"] else 0
    pdf.cell(
        0,
        6,
        f"{numeros['quantidade']} lançamentos no período  |  taxa de poupança: {taxa:.1f}%",
    )
    pdf.ln(8)
    pdf.set_text_color(0, 0, 0)

    _secao(pdf, "Gastos por categoria")
    _tabela_categorias(pdf, resumo, numeros["saidas"])

    _secao(pdf, "Maiores gastos do período")
    _maiores_gastos(pdf, lancamentos)

    PASTA_SAIDA.mkdir(exist_ok=True)
    if nome_arquivo is None:
        nome_arquivo = f"relatorio_{mes}.pdf"
    caminho = PASTA_SAIDA / nome_arquivo

    pdf.output(str(caminho))
    return caminho
