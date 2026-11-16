# quantumhidrology

Code, decision rules and results for the paper "Hybrid Quantum–Classical Models for Monthly Reservoir Inflow Forecasting: A Parameter-Matched Benchmark across 156 Brazilian Reservoirs" (submitted to *Water*).

The study compares three hybrid quantum–classical model families with classical twins of the same size, trained under the same search space, budget and protocol, on monthly natural inflows to 156 reservoirs of the Brazilian National Interconnected System.

| Pair | Hybrid | Classical twins |
| --- | --- | --- |
| P1 recurrent | QLSTM | LSTM, Fourier-LSTM |
| P2 feed-forward | HQNN (data re-uploading) | MLP, random Fourier feature surrogate |
| P3 reservoir | QRC | Echo state network |

Each hybrid is also run without entangling gates. References: monthly climatology and a ridge autoregression. Twins are matched approximately in trainable parameters (within 12%) or, for the reservoirs, in readout dimension; this is not a claim of representational equivalence.

## Contents

```
decision_rules.json            rules registered before the runs
pre_registro_*.json            registration files with timestamps (main run and reservoir rerun)
environment.json               software versions, hardware and checksums
code/hqaudit.py                data handling, state-vector simulator, models, search, statistics, energy conversion
code/rodar_fase2.py            main run (all basins, three training lengths, 10 seeds)
code/refazer_p3.py             rerun of the reservoir pair with the unstandardised ridge readout
code/rodar_robustez_hqnn.py    fourfold budget ablation for the HQNN on 20 basins
code/obter_produtibilidade.py  downloads daily ENA by reservoir from the ONS open data portal and estimates plant productivity
code/make_relatorio_fase2.py   builds the Jupyter report
code/make_figures.py           reproduces the figures of the paper
code/refazer_previsoes.py      regenerates the monthly test forecasts with the selected configurations
code/rodar_origem2015.py       second time origin (training to Dec 2014, test 2015-2024)
code/rodar_normalizacao.py     standardisation fitted on the weight-estimation block only
code/dados_revisao.py          river basins, coordinates, river-basin inference, environment and accounting
data/                          stations (codes, river basin, coordinates), descriptors, similarity groups, gauge-to-plant mapping, plant productivity
results/fits_main.csv.gz       one row per fitted model (52,416 rows)
results/fits_hqnn_budget_ablation.csv
results/registered_tests.csv   paired tests on NSE
results/energy_*.csv           energy conversion
results/supplementary/         tables behind Supplementary Tables S1-S13
results/fit_accounting.csv     fits and CPU-hours of every run
figures/
```

Code comments and some column names are in Portuguese (`bacia` = basin, `braco` = arm, `semente` = seed, `anos_treino` = training years, `par` = pair).

## Reproducing

```
pip install -r requirements.txt
python code/rodar_fase2.py --xlsx <ONS daily inflow workbook 1931-2024>
python code/refazer_p3.py
python code/rodar_robustez_hqnn.py
python code/obter_produtibilidade.py
python code/make_figures.py
```

The natural inflow workbook is distributed by the ONS. The final fits of the main run add up to about 177 CPU-hours, without the search.

## Data sources

- Natural inflows: Operador Nacional do Sistema Elétrico (ONS).
- Daily ENA by reservoir: ONS Open Data Portal, https://registry.opendata.aws/ons-opendata-portal/ (CC BY 4.0).

## License

MIT for the code. Derived data follow the licence of the ONS sources.
