"""Setup checks for the CapitalWorld toolkit. Synthetic data only."""

import importlib
import sys
from typing import Any

import numpy as np
import pytest

PACKAGES = [
    "numpy",
    "scipy",
    "pandas",
    "pyarrow",
    "duckdb",
    "sympy",
    "statsmodels",
    "arch",
    "cvxpy",
    "SALib",
    "sklearn",
    "matplotlib",
    "pydantic",
    "pandera",
    "sqlalchemy",
    "alembic",
    "sqlcipher3",
    "keyring",
    "httpx",
    "feedparser",
    "pyalex",
    "habanero",
    "arxiv",
    "pdfplumber",
    "fastapi",
    "uvicorn",
    "hypothesis",
    "pytest",
]


def test_standard_python_313():
    assert sys.version_info[:2] == (3, 13)
    assert getattr(sys, "_is_gil_enabled", lambda: True)(), "free-threaded build in use"


@pytest.mark.parametrize("name", PACKAGES)
def test_import(name):
    importlib.import_module(name)


def test_gjr_garch_recovers_known_parameters():
    from arch.univariate import GARCH, ConstantMean, StudentsT, arch_model

    true = np.array([0.03, 0.02, 0.05, 0.10, 0.85, 8.0])  # mean, omega, alpha, gamma, beta, dof
    rng = np.random.default_rng(20261224)
    model = ConstantMean(volatility=GARCH(1, 1, 1), distribution=StudentsT(seed=rng))
    returns = model.simulate(true, 20_000)["data"]
    fit = arch_model(returns, p=1, o=1, q=1, dist="t", mean="constant").fit(disp="off")
    z = (np.asarray(fit.params) - true) / np.asarray(fit.std_err)
    assert np.all(np.abs(z) < 4), z
    assert abs(fit.params["beta[1]"] - 0.85) < 0.03


def test_cvxpy_matches_two_asset_formula():
    import cvxpy as cp

    s1, s2, rho = 0.20, 0.10, 0.25
    cov = np.array([[s1**2, rho * s1 * s2], [rho * s1 * s2, s2**2]])
    exact = (s2**2 - cov[0, 1]) / (s1**2 + s2**2 - 2 * cov[0, 1])
    w = cp.Variable(2)
    constraints: Any = [cp.sum(w) == 1, w >= 0]
    problem = cp.Problem(cp.Minimize(cp.quad_form(w, cov)), constraints)
    problem.solve()
    assert problem.status == "optimal"
    assert w.value is not None
    assert w.value[0] == pytest.approx(exact, abs=1e-5)


def test_encrypted_database(tmp_path):
    sql: Any = importlib.import_module("sqlcipher3.dbapi2")

    path = tmp_path / "ledger.db"
    con = sql.connect(str(path))
    assert con.execute("PRAGMA cipher_version").fetchone(), "SQLCipher missing"
    con.execute("PRAGMA key = 'synthetic-test-key'")
    con.execute("CREATE TABLE t(sen INTEGER)")
    con.execute("INSERT INTO t VALUES (12345)")
    con.commit()
    con.close()
    assert not path.read_bytes().startswith(b"SQLite format 3")

    con = sql.connect(str(path))
    con.execute("PRAGMA key = 'synthetic-test-key'")
    assert con.execute("SELECT sen FROM t").fetchone() == (12345,)
    con.close()

    con = sql.connect(str(path))
    con.execute("PRAGMA key = 'wrong-key'")
    with pytest.raises(sql.DatabaseError):
        con.execute("SELECT sen FROM t").fetchone()
    con.close()


@pytest.mark.network
def test_data_gov_my():
    import httpx

    r = httpx.get(
        "https://api.data.gov.my/data-catalogue/", params={"id": "epf_dividend", "limit": 3}, timeout=30
    )
    r.raise_for_status()
    rows = r.json()
    assert len(rows) == 3 and rows[0]["date"] == "1952-01-01"


@pytest.mark.network
def test_bnm_policy_rate():
    import httpx

    r = httpx.get(
        "https://api.bnm.gov.my/public/opr", headers={"Accept": "application/vnd.BNM.API.v1+json"}, timeout=30
    )
    r.raise_for_status()
    assert "data" in r.json()
