# quantumhidrology

Code, decision rules, data and results for the paper "Hybrid Quantum–Classical Models for Monthly Reservoir Inflow Forecasting: A Parameter-Matched Benchmark across 156 Brazilian Gauging Stations", *Water* (MDPI), 2026.

The study compares three hybrid quantum–classical model families with classical twins of the same size, trained under the same search space, budget and protocol, on monthly natural inflows to 156 reservoirs of the Brazilian National Interconnected System.

| Pair | Hybrid | Classical twins |
| --- | --- | --- |
| P1 recurrent | QLSTM | LSTM, Fourier-LSTM |
| P2 feed-forward | HQNN (data re-uploading) | MLP, random Fourier feature surrogate |
| P3 reservoir | QRC | Echo state network |

Each hybrid is also run without entangling gates. References: monthly climatology and a ridge autoregression. Twins are matched approximately in trainable parameters (within 12%) or, for the reservoirs, in readout dimension; this is not a claim of representational equivalence.

## Contents

```
decision_rules.json                     rules registered before the runs
pre_registro_*.json                     registration files with timestamps (main run and reservoir rerun)
environment.json                        software versions, hardware and checksums
code/verify_protocol_hash.py            recomputes the SHA-256 of the registered rules and parameters
code/obter_produtibilidade.py           downloads daily ENA by reservoir from the ONS open data portal and estimates plant productivity
code/metricas_mape.py                   percentage errors from stored monthly forecasts
data/vazoes_mensais.csv                 monthly natural inflows of the 161 ONS gauging points, 1931-2024
data/meses_imputados.csv                months filled by interpolation
data/completude_postos.csv              completeness of each gauging point
data/descritores.csv                    hydrological descriptors of each station
data/estacoes.csv                       stations with code, river basin and gauge-to-plant mapping
data/produtibilidade_*.csv, RESERVATORIOS.csv   plant productivity (test period, 2000-2004, ONS register)
results/fits_main.csv.gz                one row per fitted model of the main run (52,416 rows)
results/configuration_search.csv.gz     validation MSE of every configuration evaluated in the search
results/parameter_matching.csv          trainable parameters or readout dimension of each configuration
results/fit_accounting.csv              fits and CPU-hours of every run
results/simulator_validation.csv        state-vector simulator against PennyLane
results/energy_*.csv                    aggregated ENA errors by seed, summaries, tests and refit reconciliation
results/second_origin/                  fits and registered tests at the second time origin (training to Dec 2014, test 2015-2024)
results/supplementary/                  comparisons without the selection seed
results/revision/                       river-basin tests, alternative productivities, standardisation statistics, validation and test metrics, sensitivity estimates
figures/                                figures of the paper and of the supplementary material
paper/supplementary_materials.pdf       Supplementary Tables S1-S16 and Figure S1
```

The registered rules can be checked with `python code/verify_protocol_hash.py pre_registro_resultados_fase2.json`, which prints `2ad4b5489c8145f69a54e81b45ef7f7de8b0142de875b8eddc261a1989ddb0f7` for the main run.

Code comments and some column names are in Portuguese (`bacia` = basin, `braco` = arm, `semente` = seed, `anos_treino` = training years, `par` = pair).

## Reproducing the statistics

The registered statistics (paired Wilcoxon tests with Benjamini-Hochberg correction, Hodges-Lehmann estimates with bootstrap intervals and TOST equivalence tests) can be recomputed from `results/fits_main.csv.gz` by averaging the 10 seeds of each station, training length and arm. The final fits of the main run add up to about 177 CPU-hours, without the search.

## Data sources

- Natural inflows: Operador Nacional do Sistema Elétrico (ONS).
- Daily ENA by reservoir: ONS Open Data Portal, https://registry.opendata.aws/ons-opendata-portal/ (CC BY 4.0).

## License

MIT for the code. Derived data follow the licence of the ONS sources.
