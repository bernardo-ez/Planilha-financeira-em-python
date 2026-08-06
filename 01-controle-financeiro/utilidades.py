"""Funcoes pequenas usadas em varios lugares do projeto."""

from datetime import date, datetime

MESES_PT = (
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
)


def moeda(valor):
    """Formata um numero no padrao brasileiro: 1234.5 -> 'R$ 1.234,50'."""
    texto = f"{valor:,.2f}"
    # troca os separadores do padrao americano pelo brasileiro
    texto = texto.replace(",", "#").replace(".", ",").replace("#", ".")
    return f"R$ {texto}"


def data_para_iso(texto):
    """Converte 'dd/mm/aaaa' para 'aaaa-mm-dd'. Devolve None se for invalida."""
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return None


def data_para_br(iso):
    """Converte 'aaaa-mm-dd' para 'dd/mm/aaaa'."""
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%d/%m/%Y")


def mes_por_extenso(mes_iso):
    """Converte '2026-03' para 'março de 2026'."""
    ano, mes = mes_iso.split("-")
    return f"{MESES_PT[int(mes) - 1]} de {ano}"


def mes_atual():
    """Devolve o mes de hoje no formato AAAA-MM."""
    return date.today().strftime("%Y-%m")


def texto_para_valor(texto):
    """Aceita '1.234,56', '1234,56' ou '1234.56' e devolve float.

    Devolve None quando o texto nao e um numero valido.
    """
    texto = texto.strip().replace("R$", "").strip()
    if "," in texto:
        # padrao brasileiro: o ponto e separador de milhar
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None
