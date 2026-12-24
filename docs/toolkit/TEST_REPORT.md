# Test report

**Setup on chumo's PC, 24 December 2026.** Project folder `D:\Mo.Finance`.

## Installed
| Item | Version |
|---|---|
| Python | Standard CPython 3.13.5, not free-threaded |
| Python packages | 145 pinned in `uv.lock`, 35 of them chosen directly |
| Web packages | 14 pinned in `package-lock.json` |
| Playwright test browser | Playwright 1.65.2, Chrome for Testing 159.0.8154.6 |
| Pyright LSP plugin | 1.0.0, project scope |

## Results of the first run
| Check | Result |
|---|---|
| Imports, GJR-GARCH recovery, CVXPY against a hand formula, encrypted database | Pass, 32 of 32 |
| Bank Negara Malaysia policy-rate request | Pass |
| data.gov.my request | **Failed.** The service redirects to the address with a final slash. The test now uses that address |
| Phaser scene and accessibility in a browser | Pass |
| Ruff, Biome, TypeScript | Pass |
| Pyright | **Failed** with 8 type errors in the test file. No calculation was wrong. The file has been corrected |
| Bandit, npm audit | Pass |
| pip-audit | Only the known Pillow 13.0.0 advisory, with no fixed version listed |
| Local model qwen3.5:4b | Answered in 7.8 seconds, mostly loading |
| Claude's Read tool outside the project, and on `data/private/` | Refused, as intended |
| Custom skills | All 27 load |

## Retest after the two fixes
Run on the PC the same day, on local commit `795f11e`. Only the affected checks were repeated.

| Check | Result |
|---|---|
| Pyright | Pass, 0 errors |
| data.gov.my and Bank Negara requests | Pass, 2 of 2 |
| GJR-GARCH, CVXPY and encrypted database | Pass, 4 of 4 |
| Ruff | Pass |
| Custom skills | All 27 have valid headers and matching names |

## Not tested
- Whether shell commands can reach files outside the project. They can, by design of Windows without a sandbox.
- The local model with the network off.
- The data.gov.my request queue. It is not built yet.
- The real-to-virtual isolation tests. They need the ledger and sync code.

## Open items
| Item | State |
|---|---|
| Pyright LSP plugin | Pyright 1.1.414 is installed for the Windows account. The plugin answered when `C:\Users\henry\.local\bin` was on PATH for one run. That folder still has to be added to the user PATH, followed by an app restart |
| Unrelated MCP servers | Their tools are blocked here, but the servers still connect until switched off in `/mcp` |
| Chrome DevTools | Runs with `--no-usage-statistics --isolated`. `--no-performance-crux` still to add, so trace addresses may go to Google |
| Context7 | Needs sign-in |
