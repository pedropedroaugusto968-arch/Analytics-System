# APEX Data Analytics System

Pipeline Python que transforma CSV de vendas em uma análise reproduzível, com Pandas e Matplotlib, exportações e relatório HTML navegável.

## Instalação
Python 3.10+. Em um terminal na pasta:
```
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python analytics.py sample/vendas.csv --output relatorio
```
Abra `relatorio/relatorio.html` no navegador. A pasta `demo/` já traz um relatório gerado com dados fictícios.

## Dados de entrada
CSV UTF-8 separado por vírgula, data ISO (AAAA-MM-DD) e números com ponto decimal. Campos obrigatórios: data, categoria, produto, quantidade, preco_unitario, custo_unitario. Linhas inválidas são excluídas e duplicatas sinalizadas sem exclusão automática. Não há dados de clientes, pedidos ou metas; nenhuma projeção ou comparação inventada.

## Teste
```
python -m unittest discover -s tests
```
