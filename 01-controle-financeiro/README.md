# Controle Financeiro Pessoal

Aplicativo de terminal que registra entradas e saídas de dinheiro em um banco
**SQLite** e transforma esses dados em duas saídas prontas para usar: uma
**planilha Excel** com fórmulas e gráficos e um **relatório PDF** mensal.

Fiz esse projeto para juntar em um lugar só as três coisas que mais pratiquei em
Python: banco de dados, manipulação de planilhas e geração de PDF.

---

## O que ele faz

- Cadastra lançamentos (data, descrição, categoria, tipo e valor) em SQLite
- Lista e remove lançamentos, filtrando por mês
- Mostra no terminal o resumo do mês com um gráfico de barras em texto
- Exporta uma planilha `.xlsx` com:
  - aba **Lançamentos**: tabela formatada, filtro automático e cabeçalho fixo
  - aba **Resumo**: totais por categoria calculados com `SUMIFS` (fórmula de
    verdade, não valor colado), gráfico de barras e gráfico de pizza
- Gera um relatório `.pdf` do mês com os totais em destaque, gastos por
  categoria com barra de proporção e a lista dos maiores gastos
- Tem um gerador de dados de exemplo, para quem baixar o projeto ver tudo
  funcionando sem precisar digitar nada

---

## Como rodar

```bash
pip install -r requirements.txt
```

```bash
python main.py
```

Na primeira execução, use a opção **7 - Carregar dados de exemplo** para popular
o banco com três meses de lançamentos fictícios. Depois disso, as opções 4 e 5
já geram a planilha e o PDF dentro da pasta `saidas/`.

---

## Estrutura do projeto

```
01-controle-financeiro/
├── main.py           # menu do terminal (a parte que conversa com o usuário)
├── banco.py          # tudo que é SQL fica aqui (SELECT, INSERT, DELETE, GROUP BY)
├── planilha.py       # exportação para Excel com openpyxl
├── relatorio.py      # geração do PDF com fpdf2
├── exemplos.py       # dados fictícios para demonstração
├── utilidades.py     # formatação de datas e de dinheiro
├── dados/            # criada na primeira execução (guarda o financas.db)
└── saidas/           # criada ao exportar (guarda os .xlsx e .pdf)
```

A ideia de separar em arquivos foi não deixar SQL, Excel e PDF misturados com o
menu. Assim, se um dia eu quiser trocar o terminal por uma interface gráfica,
só o `main.py` precisa mudar.

---

## Detalhes que valem comentar

**Datas guardadas em ISO.** No banco a data fica como `2026-03-15`, e não
`15/03/2026`. Isso permite ordenar e filtrar por mês direto no SQL
(`substr(data, 1, 7) = '2026-03'`). A conversão para o formato brasileiro
acontece só na hora de mostrar na tela.

**Consultas parametrizadas.** Todo valor vai como `?` no SQL, nunca concatenado
na string, que é a forma de evitar SQL injection.

**Fórmulas em vez de valores fixos.** A aba de resumo escreve `=SUMIFS(...)`
apontando para a aba de lançamentos. Se a pessoa editar um valor na planilha, o
resumo e os gráficos se atualizam sozinhos.

---

## Tecnologias

| O quê | Para quê |
|---|---|
| `sqlite3` (biblioteca padrão) | banco de dados |
| `openpyxl` | criar a planilha, os estilos e os gráficos |
| `fpdf2` | montar o relatório em PDF |
| `datetime` | conversão e formatação de datas |
