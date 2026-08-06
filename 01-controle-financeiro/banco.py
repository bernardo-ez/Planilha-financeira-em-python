"""Camada de acesso ao banco de dados (SQLite) do Controle Financeiro.

Todas as funcoes que conversam com o banco ficam aqui, para que o resto
do programa nao precise saber nada de SQL.
"""

import sqlite3
from pathlib import Path

PASTA_DADOS = Path(__file__).parent / "dados"
CAMINHO_BANCO = PASTA_DADOS / "financas.db"

# Tupla: a lista de categorias nao muda durante a execucao do programa.
CATEGORIAS = (
    "Salário",
    "Freelance",
    "Alimentação",
    "Transporte",
    "Moradia",
    "Educação",
    "Lazer",
    "Saúde",
    "Outros",
)


def conectar():
    """Abre a conexao com o banco, criando a pasta 'dados' se preciso."""
    PASTA_DADOS.mkdir(exist_ok=True)
    conexao = sqlite3.connect(CAMINHO_BANCO)
    # row_factory faz o SELECT devolver linhas que funcionam como dicionario
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabela():
    """Cria a tabela de lancamentos na primeira execucao."""
    conexao = conectar()
    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS lancamentos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            data      TEXT NOT NULL,
            descricao TEXT NOT NULL,
            categoria TEXT NOT NULL,
            tipo      TEXT NOT NULL CHECK (tipo IN ('entrada', 'saida')),
            valor     REAL NOT NULL
        )
        """
    )
    conexao.commit()
    conexao.close()


def inserir_lancamento(data, descricao, categoria, tipo, valor):
    """Grava um lancamento e devolve o id gerado.

    'data' deve estar no formato ISO (AAAA-MM-DD), que e o formato que o
    SQLite consegue ordenar e filtrar corretamente como texto.
    """
    conexao = conectar()
    cursor = conexao.execute(
        """
        INSERT INTO lancamentos (data, descricao, categoria, tipo, valor)
        VALUES (?, ?, ?, ?, ?)
        """,
        (data, descricao, categoria, tipo, valor),
    )
    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()
    return novo_id


def listar_lancamentos(mes=None):
    """Devolve uma lista de dicionarios com os lancamentos.

    Se 'mes' for informado (AAAA-MM), filtra apenas aquele mes.
    """
    conexao = conectar()
    if mes:
        cursor = conexao.execute(
            """
            SELECT * FROM lancamentos
            WHERE substr(data, 1, 7) = ?
            ORDER BY data, id
            """,
            (mes,),
        )
    else:
        cursor = conexao.execute("SELECT * FROM lancamentos ORDER BY data, id")

    lancamentos = [dict(linha) for linha in cursor.fetchall()]
    conexao.close()
    return lancamentos


def remover_lancamento(id_lancamento):
    """Apaga um lancamento pelo id. Devolve True se algo foi apagado."""
    conexao = conectar()
    cursor = conexao.execute(
        "DELETE FROM lancamentos WHERE id = ?", (id_lancamento,)
    )
    conexao.commit()
    apagou = cursor.rowcount > 0
    conexao.close()
    return apagou


def totais(mes=None):
    """Calcula entradas, saidas e saldo do periodo.

    Devolve um dicionario: {'entradas': ..., 'saidas': ..., 'saldo': ...}
    """
    lancamentos = listar_lancamentos(mes)

    entradas = sum(l["valor"] for l in lancamentos if l["tipo"] == "entrada")
    saidas = sum(l["valor"] for l in lancamentos if l["tipo"] == "saida")

    return {
        "entradas": entradas,
        "saidas": saidas,
        "saldo": entradas - saidas,
        "quantidade": len(lancamentos),
    }


def resumo_por_categoria(mes=None, tipo="saida"):
    """Soma os valores agrupados por categoria (usando GROUP BY no SQL).

    Devolve uma lista de tuplas (categoria, total), da maior para a menor.
    """
    conexao = conectar()
    if mes:
        cursor = conexao.execute(
            """
            SELECT categoria, SUM(valor) AS total
            FROM lancamentos
            WHERE tipo = ? AND substr(data, 1, 7) = ?
            GROUP BY categoria
            ORDER BY total DESC
            """,
            (tipo, mes),
        )
    else:
        cursor = conexao.execute(
            """
            SELECT categoria, SUM(valor) AS total
            FROM lancamentos
            WHERE tipo = ?
            GROUP BY categoria
            ORDER BY total DESC
            """,
            (tipo,),
        )

    resumo = [(linha["categoria"], linha["total"]) for linha in cursor.fetchall()]
    conexao.close()
    return resumo


def meses_disponiveis():
    """Lista os meses (AAAA-MM) que possuem lancamentos, do mais novo ao mais antigo."""
    conexao = conectar()
    cursor = conexao.execute(
        """
        SELECT DISTINCT substr(data, 1, 7) AS mes
        FROM lancamentos
        ORDER BY mes DESC
        """
    )
    meses = [linha["mes"] for linha in cursor.fetchall()]
    conexao.close()
    return meses


def contar_lancamentos():
    """Quantos lancamentos existem no banco inteiro."""
    conexao = conectar()
    cursor = conexao.execute("SELECT COUNT(*) AS total FROM lancamentos")
    total = cursor.fetchone()["total"]
    conexao.close()
    return total
