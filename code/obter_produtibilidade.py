"""Produtividade implícita do ONS por reservatório (MWmed por m3/s), para levar os erros de vazão a energia.

O ONS publica a ENA bruta diária por reservatório, definida como o produto das vazões naturais pelas
produtividades a 65% dos volumes úteis. Dividindo a ENA bruta mensal pela vazão natural mensal do mesmo
posto (a planilha já usada na fase 2) obtemos a produtividade que o próprio ONS usa, sem depender dos
decks do NEWAVE. O casamento é pelo código: o número entre parênteses no nome do posto
(ex.: "FURNAS (6)") contra cod_resplanejamento do ONS.

Uso (na pasta hqaudit_fase2, com internet):
    python obter_produtibilidade.py
Baixa ENA_DIARIO_RESERVATORIOS_2005..2024 do portal de dados abertos do ONS (uns 20 arquivos pequenos) e
grava resultados_fase2/produtibilidade_ons.csv. Me mande esse arquivo.
"""
import io
import os
import re
import sys
import urllib.request

import numpy as np
import pandas as pd

BASE = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ena_reservatorio_di/ENA_DIARIO_RESERVATORIOS_{ano}.{ext}"
ORIG = "resultados_fase2"
ANOS = range(2005, 2025)


def baixar_ano(ano, pasta_cache):
    os.makedirs(pasta_cache, exist_ok=True)
    for ext in ("parquet", "csv"):
        destino = os.path.join(pasta_cache, f"ENA_DIARIO_RESERVATORIOS_{ano}.{ext}")
        if not os.path.exists(destino):
            try:
                with urllib.request.urlopen(BASE.format(ano=ano, ext=ext), timeout=120) as r:
                    dados = r.read()
                open(destino, "wb").write(dados)
            except Exception as e:  # tenta o outro formato
                print(f"  {ano}.{ext}: {e}")
                continue
        try:
            if ext == "parquet":
                return pd.read_parquet(destino)
            return pd.read_csv(destino, sep=";", decimal=".", encoding="utf-8")
        except Exception as e:
            print(f"  não consegui ler {destino}: {e}")
    raise RuntimeError(f"não consegui baixar a ENA de {ano}")


def main():
    cache = os.path.join(ORIG, "ena_ons")
    partes = []
    for ano in ANOS:
        print(f"ENA por reservatório {ano}…", flush=True)
        partes.append(baixar_ano(ano, cache))
    E = pd.concat(partes, ignore_index=True)
    E.columns = [c.strip().lower() for c in E.columns]
    E["ena_data"] = pd.to_datetime(E["ena_data"], errors="coerce")
    E["ena_bruta_res_mwmed"] = pd.to_numeric(E["ena_bruta_res_mwmed"], errors="coerce")
    E["mes"] = E.ena_data.dt.to_period("M").dt.to_timestamp()
    chaves = ["cod_resplanejamento", "nom_reservatorio", "nom_subsistema", "nom_ree", "nom_bacia"]
    chaves = [c for c in chaves if c in E.columns]
    Em = E.groupby(chaves + ["mes"], dropna=False).ena_bruta_res_mwmed.mean().reset_index()

    Q = pd.read_csv(os.path.join(ORIG, "vazoes_mensais.csv"), index_col=0, parse_dates=True)
    cod_posto = {c: int(re.search(r"\((\d+)\)", c).group(1)) for c in Q.columns if re.search(r"\((\d+)\)", c)}

    linhas = []
    for (cod, *resto), g in Em.groupby(chaves):
        postos = [p for p, k in cod_posto.items() if k == int(cod)]
        info = dict(zip(chaves[1:], resto))
        if not postos:
            linhas.append({"bacia": None, "cod_resplanejamento": int(cod), **info, "casou": False})
            continue
        p = postos[0]
        s = g.set_index("mes").ena_bruta_res_mwmed
        q = Q[p].reindex(s.index)
        ok = (q > 1) & s.notna() & (s > 0)
        rho = (s[ok] / q[ok])
        linhas.append({"bacia": p, "cod_resplanejamento": int(cod), **info, "casou": True,
                       "meses": int(ok.sum()), "rho_mwmed_por_m3s": float(rho.median()) if len(rho) else np.nan,
                       "rho_p10": float(rho.quantile(0.1)) if len(rho) else np.nan,
                       "rho_p90": float(rho.quantile(0.9)) if len(rho) else np.nan,
                       "ena_media_2005_2024_mwmed": float(s.mean())})
    T = pd.DataFrame(linhas).sort_values(["casou", "bacia"], ascending=[False, True])
    out = os.path.join(ORIG, "produtibilidade_ons.csv")
    T.to_csv(out, index=False)
    ok = T[T.casou]
    print(f"\n{len(ok)} reservatórios do ONS casados com postos da fase 2 "
          f"({len(T) - len(ok)} sem posto correspondente). Arquivo: {out}")
    if len(ok):
        var = ((ok.rho_p90 - ok.rho_p10) / ok.rho_mwmed_por_m3s).median()
        print(f"variação mediana da produtividade entre meses (p90 - p10)/mediana: {var:.3f}")


if __name__ == "__main__":
    sys.exit(main())
