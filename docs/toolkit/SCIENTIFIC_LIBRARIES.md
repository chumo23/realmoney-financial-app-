# Scientific libraries

**Approved by chumo on 24 December 2026.** Check here before adding any calculation library.

## Decision

| Need | Library |
|---|---|
| Arrays, random numbers, optimisation | NumPy, SciPy |
| Dated tables and large files | pandas, DuckDB, PyArrow |
| Regression, time series, VAR benchmark | statsmodels |
| Volatility and block bootstrap (FIN-01, PRT-02) | ARCH |
| Portfolio lessons (PRT-04) | CVXPY, scikit-learn |
| Which parameters matter | SALib |
| Checking typed-in equations | SymPy |
| Stock-flow core | Our own NumPy code with generated balance tests. No package was verified for this |

Every calculation runs in tested library code. A language model never estimates a result.

## Compatibility test
35 chosen packages and their dependencies, 145 in total, were resolved for **Windows with standard Python 3.13**. All have ready-made Windows files, about 230 MB to download. The exact list with hashes is in `uv.lock`. `TEST_REPORT.md` says what has run on the PC.

- **Python:** use the standard 3.13 build. Your PC's `py` picks the free-threaded build (3.13t) by default, and that was not tested.
- **14-day delay:** only versions published up to 10 December 2026 were allowed. New releases are where a hijacked package would first appear.
- **Known vulnerabilities:** one. Pillow 13.0.0, used by Matplotlib and pdfplumber, can be crashed by a crafted TIFF (GHSA-rr9w-vmjp-9cg9). No fix is out yet. Do not open image files from strangers.
- **Licences:** no GPL or AGPL package in the list. Three are MPL-2.0 or partly so (certifi, tqdm, fqdn) plus Hypothesis, which is for testing. `sqlcipher3` states no licence in its metadata, so confirm it before any release.
- **pandas 3 and TypeScript 7** are recent major versions. Older examples online may not work.

## Comparison

| Tool name | Licence | Release | CapitalWorld use cases | CPU and RAM requirements | Classification | Recommendation |
|---|---|---|---|---|---|---|
| NumPy | BSD-3-Clause and others | 2.5.5 (15 Nov 2026) | All array maths and seeded random numbers | Light. Runs on one CPU core (estimate) | **Essential** | Base of every other library |
| SciPy | BSD | 1.18.1 (21 Aug 2026) | Optimisers, distributions, statistical tests | Light. Runs on one CPU core (estimate) | **Essential** | Needed to fit and test models |
| pandas | BSD-3-Clause | 3.1.2 (30 Nov 2026) | Dated economic and price series | Light. Runs on one CPU core (estimate) | **Essential** | statsmodels, arch and most data clients expect it |
| SymPy | BSD | 1.14.0 (27 Apr 2025) | Check typed-in equations, derivatives and units | Light. Runs on one CPU core (estimate) | **Essential** | Turns an extracted equation into something testable |
| statsmodels | BSD-3-Clause | 0.15.0 (30 Aug 2026) | Regression, time series, VAR benchmark, diagnostics | Light. Runs on one CPU core (estimate) | **Essential** | Standard Python econometrics |
| ARCH | NCSA (permissive) | 9.0.0 (11 Nov 2026) | GJR-GARCH with Student-t shocks, block bootstrap | Light. Runs on one CPU core (estimate) | **Essential** | Directly supports proposed models FIN-01 and PRT-02 |
| DuckDB | MIT | 2.0.1 (20 Nov 2026) | Query downloaded public data files without a server | Light. Runs on one CPU core (estimate) | **Recommended** | No server, no cost. 2.0.0 is already on your PC. Research data only, never the ledger |
| PyArrow | Apache-2.0 | 26.0.1 (27.0.0 is newer, 21 Dec 2026) | Reading official Parquet files | Light. Runs on one CPU core (estimate) | **Recommended** | data.gov.my publishes Parquet |
| CVXPY | Apache-2.0 | 1.9.4 (1.10.0 is newer, 20 Dec 2026) | Portfolio lessons with written-out constraints | Light. Runs on one CPU core (estimate) | **Recommended** | Every constraint is visible, which suits teaching |
| SALib | MIT | 1.6.0 (19 Sep 2026) | Which parameters drive the results | Light. Runs on one CPU core (estimate) | **Recommended** | Needed for honest model limits |
| scikit-learn | BSD-3-Clause | 1.10.0 (9 Dec 2026) | Shrunk covariance (PRT-04), out-of-sample splits | Light. Runs on one CPU core (estimate) | **Recommended** | Small and well tested |
| Matplotlib | Matplotlib (PSF-style) | 3.11.2 (11 Sep 2026) | Validation charts | Light. Runs on one CPU core (estimate) | **Recommended** | Needed for diagnostics |
| Polars | MIT | 2.2.0 (24 Nov 2026) | Very large tables | Light. Runs on one CPU core (estimate) | **Optional** | Fast, but a second table library adds conversion bugs. DuckDB covers large files |
| linearmodels | NCSA (permissive) | 7.1 (16 Oct 2026) | Panel data and asset-pricing tests | Light. Runs on one CPU core (estimate) | **Optional** | No proposed model needs panel data yet |
| Riskfolio-Lib | BSD-3-Clause | 8.0.0 (22 Dec 2026) | Cross-check of CVaR portfolios | Light. Runs on one CPU core (estimate) | **Optional** | Useful as an independent check, not as the engine. A new major version came out two days ago |
| Mesa | Apache-2.0 | 3.5.5 (21 Dec 2026) | Agent-based comparison model and “how bubbles form” lesson | Light. Runs on one CPU core (estimate) | **Optional** | Now the leading candidate for the agent-based economy, as an option beside plain NumPy. The model thread compares them, and the owner approves before it is installed |
| SimPy | MIT | 4.1.2 (24 May 2026) | Queues and stock for business simulation (BUS-04) | Light. Runs on one CPU core (estimate) | **Optional** | Add when the business models are approved |
| PyMC | Apache-2.0 | 6.5.1 (19 Dec 2026) | Bayesian calibration with uncertain parameters | Minutes to hours per fit, 2 to 8 GB (estimate) | **Optional** | Heavy, and slow without a C compiler. Add when a model needs priors |
| QuantLib | BSD-3-Clause | 1.44.1 (17 Dec 2026) | Bond and sukuk pricing checks | Light. Runs on one CPU core (estimate) | **Optional** | Large and complex. No proposed model needs it |
| Jupyter | BSD-3-Clause | 4.7.0 (14 Dec 2026) | Exploration | Light. Runs on one CPU core (estimate) | **Optional** | Add when you want to explore by hand. Final results come from tested scripts |
| PyPortfolioOpt | MIT | 1.6.0 (26 Feb 2026) | None | Light. Runs on one CPU core (estimate) | **Rejected** | Thin layer over CVXPY. It hides the maths you want to show |
| Backtrader | GPLv3+ | 1.9.78.123 (19 Apr 2023) | None | Light. Runs on one CPU core (estimate) | **Rejected** | No release since 2023, GPL, and it includes live broker connections, which are banned |
| vectorbt | Commons Clause: may not be sold | 1.2.3 (24 Dec 2026) | None | Light. Runs on one CPU core (estimate) | **Rejected** | Not open source by the usual definition, and it blocks any later sale of the app |
| PyTorch | Mostly BSD-3-Clause | 2.16.0 (17 Dec 2026) | None | Windows CPU wheel is 132 MB; GPU builds are larger | **Rejected** | No proposed model uses a neural network. Local AI runs through Ollama, which does not need it |

## Not solved by any library
- **The agent-based economy itself.** Mesa supplies scheduling and data collection, not economics. Established models must be found and checked first.
- **Reading equations from PDFs.** Automatic tools are dormant or heavy. Use the arXiv source, rebuild in SymPy and compare by eye.
