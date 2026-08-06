"""Dados de exemplo, para quem abrir o projeto ver algo pronto na tela."""

import random
from datetime import date, timedelta

import banco

# Cada item e uma tupla: (descricao, categoria, tipo, valor_minimo, valor_maximo)
MODELOS = (
    ("Salário mensal", "Salário", "entrada", 1800.00, 1800.00),
    ("Freela de site", "Freelance", "entrada", 250.00, 900.00),
    ("Mercado do mês", "Alimentação", "saida", 320.00, 480.00),
    ("Lanche na escola", "Alimentação", "saida", 12.00, 28.00),
    ("Passe de ônibus", "Transporte", "saida", 90.00, 140.00),
    ("Uber para o estágio", "Transporte", "saida", 18.00, 35.00),
    ("Aluguel", "Moradia", "saida", 700.00, 700.00),
    ("Conta de luz", "Moradia", "saida", 95.00, 180.00),
    ("Internet", "Moradia", "saida", 99.90, 99.90),
    ("Curso de programação", "Educação", "saida", 49.90, 89.90),
    ("Livro técnico", "Educação", "saida", 45.00, 120.00),
    ("Cinema com os amigos", "Lazer", "saida", 30.00, 65.00),
    ("Assinatura de streaming", "Lazer", "saida", 21.90, 39.90),
    ("Farmácia", "Saúde", "saida", 25.00, 90.00),
    ("Presente de aniversário", "Outros", "saida", 40.00, 150.00),
)


def popular(meses=3, por_mes=14):
    """Insere lancamentos falsos nos ultimos meses. Devolve quantos criou."""
    hoje = date.today()
    criados = 0

    for recuo in range(meses):
        # primeiro dia do mes de referencia
        referencia = hoje.replace(day=1)
        for _ in range(recuo):
            referencia = (referencia - timedelta(days=1)).replace(day=1)

        for _ in range(por_mes):
            descricao, categoria, tipo, minimo, maximo = random.choice(MODELOS)
            dia = random.randint(1, 28)
            data = referencia.replace(day=dia).strftime("%Y-%m-%d")
            valor = round(random.uniform(minimo, maximo), 2)

            banco.inserir_lancamento(data, descricao, categoria, tipo, valor)
            criados += 1

        # garante pelo menos um salario em cada mes
        banco.inserir_lancamento(
            referencia.replace(day=5).strftime("%Y-%m-%d"),
            "Salário mensal",
            "Salário",
            "entrada",
            1800.00,
        )
        criados += 1

    return criados
