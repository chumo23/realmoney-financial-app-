# CapitalWorld research prototype

Reference version of the eight stock and portfolio models, and stages 1 to 6 of the virtual economy, with the shop price rule that the game added (`run_shop_prices.py`). Research code, not the app engine.

**Every parameter in the tests is a made-up test value. Nothing here is fitted to a real market, and no output is a forecast.**

    pip install numpy scipy pytest
    python -m pytest -q                 # fast tests
    python run_validation.py            # simulated-data study, about 2.5 minutes, writes results.json

    python run_stage1.py                # virtual economy, about 20 minutes on 4 cores; name parts to run fewer
    python run_stage2.py                # with banks and government, about 40 minutes on 4 cores; writes results_stage2_repaired.json
    python run_stage3.py                # with the share market, about 75 minutes on 4 cores; writes results_stage3_repaired.json
    python run_stage4.py                # with homes and mortgages, about 60 minutes on 4 cores; writes results_stage4_repaired.json
    python run_stage5.py                # with several banks and research, about 90 minutes on 4 cores; writes results_slump_fix.json
    python run_stage6.py                # you as the player, about 80 minutes on 4 cores; writes results_stage6.json
    python run_stage5_followup.py 86038 1800  # run one world past the end of its test
    python run_stage4_recheck.py homes long  # stage 4 main results after the lease fix

| Module | Models |
|---|---|
| `market.py` | FIN-01 index returns, fitting |
| `shares.py` | FIN-02 shares |
| `costs.py` | FIN-03 trading costs |
| `performance.py` | PRT-01 performance |
| `projection.py` | PRT-02 long-term ranges |
| `risk.py` | PRT-03 VaR, CVaR and breach tests |
| `allocation.py` | PRT-04 allocation |
| `valuation.py` | PRT-05 discounted cash flow |
| `economy.py` | ECO-01 to ECO-04: households, firms, jobs, goods, exact accounts |
| `credit.py` | ECO-05 to ECO-09: machines, bank, failures, central bank, taxes and benefits |
| `equity.py` | MKT-01, MKT-03 to MKT-05: investors, company value, dealer, spending from share wealth |
| `housing.py` | HOU-05 to HOU-07: buying, selling, renting, mortgages, personal crises |
| `banking.py` | ECO-11: several banks, loans between them, failures and rescues |
| `innovation.py` | ECO-10: research, better machines, growth |
| `player.py` | PLY-01 to PLY-04: your account, shares, homes, business, score, scenarios |
| `ledger.py` | One-way sync rules from the Economic Rulebook |

Equations and sources: `docs/research/MATHEMATICAL_SPECIFICATIONS.md`.

`study_trader_market.py` compares a published trader-based market with FIN-01. Run it from this folder.
