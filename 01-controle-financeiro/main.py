"""Controle Financeiro Pessoal - programa principal (menu do terminal).

Execute com:  python main.py
"""

from datetime import date

import banco
import exemplos
import planilha
import relatorio
from utilidades import (
    data_para_br,
    data_para_iso,
    mes_atual,
    mes_por_extenso,
    moeda,
    texto_para_valor,
)

LARGURA = 62


def titulo(texto):
    """Imprime um cabecalho separando as secoes na tela."""
    print()
    print("=" * LARGURA)
    print(texto.center(LARGURA))
    print("=" * LARGURA)


def mes_valido(texto):
    """Confere se o texto esta no formato AAAA-MM (ex.: 2026-03)."""
    partes = texto.split("-")
    if len(partes) != 2:
        return False
    ano, mes = partes
    if not (ano.isdigit() and mes.isdigit()):
        return False
    return len(ano) == 4 and 1 <= int(mes) <= 12


def escolher_mes(pergunta="Mês (AAAA-MM, Enter = mês atual): ", permitir_tudo=False):
    """Pergunta um mes ao usuario, mostrando os que existem no banco."""
    meses = banco.meses_disponiveis()
    if meses:
        print("Meses com lançamentos:", ", ".join(meses))

    while True:
        resposta = input(pergunta).strip()
        if not resposta:
            return mes_atual()
        if permitir_tudo and resposta.lower() == "tudo":
            return None
        if mes_valido(resposta):
            return resposta
        print("Formato inválido. Use AAAA-MM, por exemplo 2026-03.")


def novo_lancamento():
    titulo("NOVO LANÇAMENTO")

    hoje = date.today().strftime("%d/%m/%Y")
    entrada_data = input(f"Data (dd/mm/aaaa) [{hoje}]: ").strip() or hoje
    data_iso = data_para_iso(entrada_data)
    if data_iso is None:
        print("Data inválida. Lançamento cancelado.")
        return

    descricao = input("Descrição: ").strip()
    if not descricao:
        print("A descrição não pode ficar vazia. Lançamento cancelado.")
        return

    print("\nCategorias:")
    for numero, categoria in enumerate(banco.CATEGORIAS, start=1):
        print(f"  {numero} - {categoria}")
    escolha = input("Número da categoria: ").strip()
    if not escolha.isdigit() or not 1 <= int(escolha) <= len(banco.CATEGORIAS):
        print("Categoria inválida. Lançamento cancelado.")
        return
    categoria = banco.CATEGORIAS[int(escolha) - 1]

    tipo_digitado = input("Tipo - [E]ntrada ou [S]aída: ").strip().lower()
    if tipo_digitado.startswith("e"):
        tipo = "entrada"
    elif tipo_digitado.startswith("s"):
        tipo = "saida"
    else:
        print("Tipo inválido. Lançamento cancelado.")
        return

    valor = texto_para_valor(input("Valor: R$ "))
    if valor is None or valor <= 0:
        print("Valor inválido. Lançamento cancelado.")
        return

    novo_id = banco.inserir_lancamento(data_iso, descricao, categoria, tipo, valor)
    print(f"\nLançamento #{novo_id} salvo: {descricao} - {moeda(valor)} ({tipo}).")


def listar():
    mes = escolher_mes()
    lancamentos = banco.listar_lancamentos(mes)

    titulo(f"LANÇAMENTOS DE {mes_por_extenso(mes).upper()}")
    if not lancamentos:
        print("Nenhum lançamento nesse mês.")
        return

    print(f"{'ID':<5}{'DATA':<12}{'DESCRIÇÃO':<28}{'CATEGORIA':<14}{'VALOR':>12}")
    print("-" * LARGURA)
    for lancamento in lancamentos:
        sinal = "+" if lancamento["tipo"] == "entrada" else "-"
        descricao = lancamento["descricao"][:26]
        print(
            f"{lancamento['id']:<5}"
            f"{data_para_br(lancamento['data']):<12}"
            f"{descricao:<28}"
            f"{lancamento['categoria']:<14}"
            f"{sinal + moeda(lancamento['valor']):>12}"
        )
    print("-" * LARGURA)
    print(f"Total de {len(lancamentos)} lançamentos.")


def resumo():
    mes = escolher_mes()
    numeros = banco.totais(mes)

    titulo(f"RESUMO DE {mes_por_extenso(mes).upper()}")
    if numeros["quantidade"] == 0:
        print("Nenhum lançamento nesse mês.")
        return

    print(f"  Entradas ... {moeda(numeros['entradas']):>14}")
    print(f"  Saídas ..... {moeda(numeros['saidas']):>14}")
    print(f"  Saldo ...... {moeda(numeros['saldo']):>14}")
    print()

    saidas_por_categoria = banco.resumo_por_categoria(mes, tipo="saida")
    if not saidas_por_categoria:
        return

    print("  Para onde foi o dinheiro:")
    total_saidas = numeros["saidas"]
    for categoria, valor in saidas_por_categoria:
        percentual = valor / total_saidas * 100 if total_saidas else 0
        barra = "#" * int(percentual / 4)
        print(f"  {categoria:<14}{moeda(valor):>12}  {percentual:5.1f}%  {barra}")


def exportar_planilha():
    mes = escolher_mes(
        "Mês (AAAA-MM, Enter = mês atual, 'tudo' = todos): ", permitir_tudo=True
    )
    try:
        caminho = planilha.exportar(mes)
    except ValueError as erro:
        print(f"\n{erro}")
        return
    print(f"\nPlanilha criada em: {caminho}")


def gerar_relatorio():
    mes = escolher_mes()
    try:
        caminho = relatorio.gerar(mes)
    except ValueError as erro:
        print(f"\n{erro}")
        return
    print(f"\nRelatório criado em: {caminho}")


def remover():
    listar()
    escolha = input("\nID do lançamento a remover (Enter cancela): ").strip()
    if not escolha:
        return
    if not escolha.isdigit():
        print("ID inválido.")
        return

    if banco.remover_lancamento(int(escolha)):
        print(f"Lançamento #{escolha} removido.")
    else:
        print(f"Não existe lançamento com o ID {escolha}.")


def carregar_exemplos():
    if banco.contar_lancamentos() > 0:
        confirmacao = input("Já existem lançamentos. Adicionar exemplos mesmo assim? (s/n) ")
        if not confirmacao.strip().lower().startswith("s"):
            return

    criados = exemplos.popular()
    print(f"\n{criados} lançamentos de exemplo foram criados.")


def menu():
    banco.criar_tabela()

    opcoes = {
        "1": ("Novo lançamento", novo_lancamento),
        "2": ("Listar lançamentos do mês", listar),
        "3": ("Resumo do mês", resumo),
        "4": ("Exportar planilha Excel", exportar_planilha),
        "5": ("Gerar relatório PDF", gerar_relatorio),
        "6": ("Remover lançamento", remover),
        "7": ("Carregar dados de exemplo", carregar_exemplos),
    }

    while True:
        titulo("CONTROLE FINANCEIRO PESSOAL")
        for chave, (rotulo, _) in opcoes.items():
            print(f"  {chave} - {rotulo}")
        print("  0 - Sair")

        escolha = input("\nEscolha uma opção: ").strip()
        if escolha == "0":
            print("\nAté mais!")
            break

        if escolha in opcoes:
            opcoes[escolha][1]()
        else:
            print("\nOpção inválida.")

        input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\n\nPrograma encerrado.")
