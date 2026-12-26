@echo off
cd /d "%~dp0"
python analytics.py sample/vendas.csv --output relatorio
if not errorlevel 1 start "" "relatorio\relatorio.html"
pause
