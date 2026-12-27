"""
MAPE e sMAPE no periodo de teste a partir das previsoes mensais guardadas (formato longo, um arquivo por estacao).

Como rodar (na pasta do projeto, no computador onde estao as previsoes da rodada principal):
    python metricas_mape.py
ou, indicando a pasta da rodada:
    python metricas_mape.py caminho\\da\\pasta\\de\\resultados

Procura todos os previsoes.csv e observacoes.csv nas subpastas (ex.: ...\\bacias\\TUCURUI_275\\previsoes.csv),
junta previsao e observacao por estacao, comprimento de treino e mes, e calcula por ajuste:
MAPE, MAPE sem os 5% de meses mais secos de cada estacao, e sMAPE.
Pastas da segunda origem (nome com "origem2015") ficam de fora, a menos que a pasta indicada seja uma delas.
Grava mape_por_ajuste.csv e mape_resumo.csv na pasta onde o script foi chamado. Nao treina nada.
"""
import os, sys
import numpy as np
import pandas as pd

RAIZ = sys.argv[1] if len(sys.argv) > 1 else "."
INCLUIR_ORIGEM2015 = "origem2015" in os.path.abspath(RAIZ).lower()


def procurar(nome):
    achados = []
    for raiz, _, arqs in os.walk(RAIZ):
        if not INCLUIR_ORIGEM2015 and "origem2015" in raiz.lower():
            continue
        for a in arqs:
            if a.lower() == nome:
                achados.append(os.path.join(raiz, a))
    return sorted(achados)


fp, fo = procurar("previsoes.csv"), procurar("observacoes.csv")
if not fp or not fo:
    print(f"Nao achei previsoes.csv e observacoes.csv em {os.path.abspath(RAIZ)}"
          + ("" if INCLUIR_ORIGEM2015 else " (fora das pastas origem2015)") + ".")
    print("Arquivos .csv com nome parecido:")
    for raiz, _, arqs in os.walk(RAIZ):
        for a in arqs:
            if a.lower().endswith(".csv") and any(t in a.lower() for t in ("prev", "obs", "forecast")):
                print("   ", os.path.join(raiz, a))
    sys.exit("Mande esta lista para o Claude.")
print(f"{len(fp)} arquivos de previsoes e {len(fo)} de observacoes em {os.path.abspath(RAIZ)}")

P = pd.concat((pd.read_csv(f) for f in fp), ignore_index=True)
O = pd.concat((pd.read_csv(f) for f in fo), ignore_index=True)
print("colunas previsoes:", list(P.columns))
print("colunas observacoes:", list(O.columns))

# coluna observada e coluna prevista
col_obs = "q_obs" if "q_obs" in O.columns else [c for c in O.columns if "obs" in c.lower()][0]
cand = [c for c in P.columns if c != col_obs and pd.api.types.is_numeric_dtype(P[c])
        and any(t in c.lower() for t in ("prev", "pred", "hat", "q_"))]
if not cand:
    sys.exit(f"Nao achei a coluna da previsao em {list(P.columns)}; mande esta linha para o Claude.")
col_prev = cand[0]
chave = [c for c in ("bacia", "anos_treino", "data") if c in P.columns and c in O.columns]
print("previsao:", col_prev, "| observacao:", col_obs, "| ligacao por:", chave)

if col_obs in P.columns:
    P = P.drop(columns=[col_obs])
O = O[chave + [col_obs]].drop_duplicates(chave)
D = P.merge(O, on=chave, how="inner")
if D.empty:
    sys.exit("Nenhuma previsao foi ligada a sua observacao; mande as colunas acima para o Claude.")

if "data" in D.columns:
    D["data"] = pd.to_datetime(D["data"])
    print("periodo das previsoes:", D["data"].min().date(), "a", D["data"].max().date())

# identificador de cada ajuste: todas as colunas que nao sao data nem valores
id_ajuste = [c for c in P.columns if c not in ("data", col_prev)]
print("ajuste identificado por:", id_ajuste)

D = D[np.isfinite(D[col_prev]) & np.isfinite(D[col_obs]) & (D[col_obs] > 0)].copy()
# limiar dos 5% de meses mais secos de cada estacao e comprimento de treino (sobre os meses observados)
g_lim = [c for c in ("bacia", "anos_treino") if c in D.columns]
lim = O[O[col_obs] > 0].groupby(g_lim)[col_obs].quantile(0.05).rename("q05").reset_index()
D = D.merge(lim, on=g_lim, how="left")
D["ape"] = 100 * (D[col_prev] - D[col_obs]).abs() / D[col_obs]
D["sape"] = 100 * 2 * (D[col_prev] - D[col_obs]).abs() / (D[col_prev].abs() + D[col_obs].abs())
D["ape_umido"] = D["ape"].where(D[col_obs] > D["q05"])

A = D.groupby(id_ajuste).agg(mape=("ape", "mean"), mape_sem_5pct_mais_secos=("ape_umido", "mean"),
                             smape=("sape", "mean"), meses=("ape", "size")).reset_index()
A.to_csv("mape_por_ajuste.csv", index=False)

braco = "braco" if "braco" in A.columns else None
g_est = [c for c in ("bacia", "anos_treino", braco) if c and c in A.columns]
E = A.groupby(g_est)[["mape", "mape_sem_5pct_mais_secos", "smape"]].mean().reset_index()
g_res = [c for c in ("anos_treino", braco) if c and c in E.columns]
S = E.groupby(g_res)[["mape", "mape_sem_5pct_mais_secos", "smape"]].median().reset_index()
S.to_csv("mape_resumo.csv", index=False)

pd.set_option("display.width", 200)
print(S.round(1).to_string(index=False))
n_est = E["bacia"].nunique() if "bacia" in E.columns else "?"
print(f"\n{len(A)} ajustes, {n_est} estacoes")
print("Mande para o Claude: mape_resumo.csv e mape_por_ajuste.csv (gravados nesta pasta)")
