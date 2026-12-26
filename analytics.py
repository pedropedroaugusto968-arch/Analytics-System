"""Análise de vendas a partir de CSV; gera relatório HTML e gráficos."""
from __future__ import annotations
import argparse
from pathlib import Path
import html
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

REQUIRED = {"data", "categoria", "produto", "quantidade", "preco_unitario", "custo_unitario"}
def load_sales(source):
    raw = pd.read_csv(source, encoding="utf-8-sig")
    missing = REQUIRED - set(raw.columns)
    if missing:
        raise ValueError("Colunas ausentes: " + ", ".join(sorted(missing)))
    df = raw.copy()
    df["data"] = pd.to_datetime(df["data"], errors="coerce", format="%Y-%m-%d")
    for col in ("quantidade", "preco_unitario", "custo_unitario"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    valid = df[list(REQUIRED)].notna().all(axis=1)
    valid &= (df["quantidade"] > 0) & (df["quantidade"] % 1 == 0) & (df["preco_unitario"] >= 0) & (df["custo_unitario"] >= 0)
    valid &= df["categoria"].astype(str).str.strip().ne("") & df["produto"].astype(str).str.strip().ne("")
    result = df.loc[valid].copy()
    if result.empty:
        raise ValueError("Nenhum registro válido.")
    result["receita"] = result["quantidade"] * result["preco_unitario"]
    result["lucro_bruto"] = result["receita"] - result["quantidade"] * result["custo_unitario"]
    return result, {"linhas":len(raw), "validas":len(result), "invalidas":int((~valid).sum()), "duplicadas":int(raw.duplicated().sum())}

def summarize(df):
    rev=float(df.receita.sum())
    profit=float(df.lucro_bruto.sum())
    return dict(receita=rev,lucro_bruto=profit,margem=profit/rev*100 if rev else 0,unidades=int(df.quantidade.sum()),ticket_por_linha=rev/len(df))

def format_brl(n):
    return "R$ " + f"{n:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")

def make_plot(series, title, ylabel, path, kind="bar"):
    fig, ax=plt.subplots(figsize=(9,4.2), layout="constrained")
    fig.patch.set_facecolor("#101827")
    ax.set_facecolor("#161f30")
    if kind=="line":
        ax.plot(range(len(series)),series.values,marker="o",color="#68d9e5",linewidth=2.5)
        ax.set_xticks(range(len(series)),series.index,rotation=30,ha="right")
    else:
        ax.barh(series.index,series.values,color="#68d9e5")
        ax.invert_yaxis()
    ax.set_title(title,loc="left",color="white",fontweight="bold")
    ax.set_ylabel(ylabel,color="#a7b5cb")
    ax.tick_params(colors="#d0d9e7")
    ax.grid(axis="x" if kind=="bar" else "y",alpha=.16)
    for spine in ax.spines.values(): spine.set_visible(False)
    fig.savefig(path,dpi=130)
    plt.close(fig)

def generate(source,output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    df,quality=load_sales(source);k=summarize(df)
    monthly=df.groupby(df.data.dt.to_period("M"))[["receita","lucro_bruto"]].sum()
    monthly.index=monthly.index.astype(str)
    categories=df.groupby("categoria")[["receita","lucro_bruto","quantidade"]].sum().sort_values("receita",ascending=False)
    products=df.groupby("produto")["receita"].sum().nlargest(10)
    make_plot(monthly.receita,"Receita mensal","Receita (R$)",output/"mensal.png","line")
    make_plot(categories.receita,"Receita por categoria","",output/"categorias.png")
    make_plot(products,"Top 10 produtos por receita","",output/"produtos.png")
    monthly.to_csv(output/"mensal.csv")
    categories.to_csv(output/"categorias.csv")
    df.to_csv(output/"dados_tratados.csv",index=False)
    (output/"indicadores.json").write_text(json.dumps({"indicadores":k,"qualidade":quality},indent=2,ensure_ascii=False),encoding="utf-8")
    cards=[("Receita",format_brl(k["receita"])),("Lucro bruto",format_brl(k["lucro_bruto"])),("Margem bruta",f'{k["margem"]:.1f}%'),("Unidades",str(k["unidades"])),("Receita média por linha",format_brl(k["ticket_por_linha"]))]
    card_html="".join(f'<div class="card"><span>{label}</span><strong>{value}</strong></div>' for label,value in cards)
    cat_rows="".join(f'<tr><td>{html.escape(str(name))}</td><td>{format_brl(row.receita)}</td><td>{format_brl(row.lucro_bruto)}</td><td>{(row.lucro_bruto/row.receita*100 if row.receita else 0):.1f}%</td></tr>' for name,row in categories.iterrows())
    report=f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>APEX Data Analytics</title><style>
    *{{box-sizing:border-box}}body{{background:#101827;color:#edf3fc;font:16px/1.5 system-ui;margin:0}}main{{max-width:1280px;margin:auto;padding:36px 24px}}header{{margin-bottom:30px}}h1{{font-size:clamp(30px,5vw,50px);letter-spacing:-.05em;margin:4px 0}}p,span{{color:#acbbd1}}small{{color:#68d9e5;font-weight:700;letter-spacing:.12em}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px}}.card,section{{border:1px solid #2d3d55;border-radius:14px;background:#161f30;padding:18px}}strong{{display:block;font-size:25px;line-height:1.4}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:16px;margin-top:20px}}img{{width:100%;display:block}}section{{margin-top:18px}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:10px;border-bottom:1px solid #2d3d55}}.scroll{{overflow:auto}}a{{color:#68d9e5}}</style><main><header><small>APEX DEV / DATA ANALYTICS</small><h1>Inteligência de vendas</h1><p>Fonte: {html.escape(Path(source).name)} · {df.data.min():%d/%m/%Y} a {df.data.max():%d/%m/%Y}</p></header><div class="cards">{card_html}</div><div class="grid"><section><img src="mensal.png" alt="Gráfico da receita mensal"></section><section><img src="categorias.png" alt="Receita por categoria"></section></div><section><img src="produtos.png" alt="Produtos com maior receita"></section><section><h2>Rentabilidade por categoria</h2><div class="scroll"><table><thead><tr><th>Categoria</th><th>Receita</th><th>Lucro bruto</th><th>Margem</th></tr></thead><tbody>{cat_rows}</tbody></table></div></section><section><h2>Qualidade dos dados</h2><p>{quality['validas']} linhas válidas de {quality['linhas']}; {quality['invalidas']} inválidas excluídas; {quality['duplicadas']} linhas idênticas sinalizadas (mantidas para revisão).</p><p>Receita = quantidade × preço. Lucro bruto = receita − custo das unidades. A média por linha não é ticket por pedido, pois não há ID de pedido.</p><a href="dados_tratados.csv">CSV tratado</a> · <a href="indicadores.json">Indicadores JSON</a> · <a href="mensal.csv">Série mensal</a> · <a href="categorias.csv">Categorias</a></section></main></html>"""
    (output/"relatorio.html").write_text(report,encoding="utf-8")
    return output/"relatorio.html"

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path);parser.add_argument("--output",type=Path,default=Path("relatorio"))
    args=parser.parse_args()
    try: print("Relatório gerado:",generate(args.csv,args.output))
    except (ValueError,OSError) as exc: parser.exit(1,f"Erro: {exc}\n")
