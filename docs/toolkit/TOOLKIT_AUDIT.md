# Toolkit audit

**Checked 24 December 2026. Approved by chumo on 24 December 2026.**

117 entries: 31 Essential, 23 Recommended, 33 Optional, 30 Rejected. An entry can cover a few closely related tools. Open `toolkit_audit.csv` in Excel to sort or filter.

## How to read this
- **Essential:** the first build needs it. **Recommended:** clear value, small cost. **Optional:** add only when a named need appears. **Rejected:** do not use in CapitalWorld.
- **Kind** separates open-source software, free-tier cloud services, paid services and public data.
- **Verification** says what was actually read or tested. "Seen on your PC" means the read-only inspection found it there.
- CPU and RAM figures are my estimates unless stated. Most projects do not publish them.
- GitHub star counts and commit dates were not collected, because no GitHub account is linked here. Release dates come from PyPI, npm and the MCP Registry.
- For this audit, Python and npm versions were tested only for whether they fit together on Windows. Later results are in `TEST_REPORT.md`.

## All decisions

### MCP server

| Tool | Kind | Class | Reason |
|---|---|---|---|
| GitHub MCP | Open source, hosted by GitHub | **Recommended** | Already there and read-only. Useful once a repository exists |
| Context7 | Free-tier cloud service with an open-source client | **Recommended** | Several chosen libraries changed major version recently, so current docs prevent errors. The free limit is enough for one person |
| Chrome DevTools MCP | Open source | **Recommended** | Only candidate that gives real performance traces. Turn on only for performance work |
| CapitalWorld Malaysia data server (custom) | To be built in this project | **Recommended** | Feasible at no cost. Build the module first and add the MCP layer only if it helps |
| Serena | Open source | **Optional** | Adds 57 declared dependencies for something the LSP plugins mostly cover. Revisit if the code grows large |
| Playwright MCP | Open source | **Optional** | Its own README says coding agents may do better with the command line version, which uses fewer tokens. Leave off by default |
| Penpot MCP | Open source, with a free hosted service | **Optional** | The best free design tool here, but design in code is enough at first |
| Jupyter MCP | Open source | **Optional** | Scripts are easier to test and reproduce. Revisit if notebooks become central |
| Hugging Face MCP | Free-tier cloud service, open-source server | **Optional** | Needed rarely. Off by default |
| arXiv MCP | Open source | **Optional** | Good server, but the library gives the same data inside a repeatable script |
| Crossref MCP (cyanheads) | Open source | **Optional** | The best community option, but DOI checks should be a repeatable script |
| OpenAlex MCP (official) | Free-tier cloud service | **Optional** | First choice if you later want a literature MCP server |
| Zotero MCP | Open source | **Optional** | Not needed while the reference list is a small CSV |
| Filesystem MCP | Open source | **Rejected** | Duplicate. It would add a second route to files outside the project permission rules |
| Sequential Thinking MCP | Open source | **Rejected** | No added ability |
| Memory MCP | Open source | **Rejected** | A second memory would drift from the reviewed documents, and personal facts could collect there |
| Fetch MCP | Open source | **Rejected** | Duplicate of a built-in |
| Figma MCP | Paid service with a very small free tier | **Rejected** | The free limit is too small, and Penpot covers the need |
| SQLite MCP (reference) | Open source | **Rejected** | Archived, and a direct path from the model to financial records is exactly what must not exist |
| Semantic Scholar MCP | Open source | **Rejected** | No official server, and the API licence covers non-commercial research only |
| Open Finance MCP | Client for a cloud service | **Rejected** | Breaks the rule that real records never reach a third-party MCP server. Other servers with similar names cover Brazil or offer trading, which is also banned |
| Open Markets MCP | Open source | **Rejected** | Beta, copyleft and built on Yahoo and WSJ endpoints with no clear data licence |
| FRED MCP | Open source | **Rejected** | The blocker is FRED’s data terms, not the software. See the FRED API entry |
| SEC EDGAR MCP | Open source | **Rejected** | The library is better licensed and repeatable |
| Yahoo Finance MCP servers | Open source | **Rejected** | None is official, and all carry the `yfinance` licence problem |
| World Bank, IMF, GDELT and RSS MCP servers | Open source, some hosted | **Rejected** | The APIs are simple. Project code can record source, licence and retrieval time, which these cannot guarantee |
| OpenDOSM and BNM community servers | Hosted by individuals | **Rejected** | Adds a middleman to free official APIs |
| Other MCP servers already on your PC | Mixed | **Rejected** | Switch off for this project only. Your other projects keep them |
| claude.ai connectors (Canva, Google Drive, Docs, Personal Finance) | Connected cloud services | **Rejected** | Development must run on synthetic data. Turn off for the project with `disableClaudeAiConnectors` |

### Claude plugin or skill

| Tool | Kind | Class | Reason |
|---|---|---|---|
| Pyright LSP | Open source | **Essential** | **The one new plugin to install.** Python is the calculation language and has no language server yet |
| TypeScript LSP | Open source | **Essential** | Already working for you |
| Security Guidance | Open source | **Essential** | A good fit for a finance app. Keep on |
| Superpowers | Open source | **Recommended** | Already on and suits calculation work. Keep it and skip Feature Dev |
| Frontend Design | Open source | **Recommended** | Keep one design voice. This is the lightest |
| Skill Creator | Open source | **Recommended** | No install needed |
| UI/UX Pro Max | Open source | **Optional** | Useful look-up tables, but two design skills give conflicting advice. Off for this project until the design phase |
| Anthropic Skills (documents and examples) | Open source | **Optional** | The PDF and spreadsheet skills are already available. The example bundle adds nothing here |
| Claude Scientific Skills (now Scientific Agent Skills) | Open source | **Optional** | Never install the whole set. Mostly biology and chemistry. Borrow from single skills after reading them |
| PR Review Toolkit | Open source | **Optional** | Only worth it once the project uses pull requests |
| Code Review plugin | Open source | **Rejected** | Same job as the built-in. Leave it off |
| Code Simplifier | Open source | **Rejected** | Same job as the built-in |
| Feature Dev | Open source | **Rejected** | Two competing workflows would confuse each session |
| Other plugins and skills on your PC | Mixed | **Rejected** | The game is 2D. Switch plugins off for this project only |

### Scientific library

| Tool | Kind | Class | Reason |
|---|---|---|---|
| NumPy | Open source | **Essential** | Base of every other library |
| SciPy | Open source | **Essential** | Needed to fit and test models |
| pandas | Open source | **Essential** | statsmodels, arch and most data clients expect it |
| SymPy | Open source | **Essential** | Turns an extracted equation into something testable |
| statsmodels | Open source | **Essential** | Standard Python econometrics |
| ARCH | Open source | **Essential** | Directly supports proposed models FIN-01 and PRT-02 |
| DuckDB | Open source | **Recommended** | No server, no cost. 2.0.0 is already on your PC. Research data only, never the ledger |
| PyArrow | Open source | **Recommended** | data.gov.my publishes Parquet |
| CVXPY | Open source | **Recommended** | Every constraint is visible, which suits teaching |
| SALib | Open source | **Recommended** | Needed for honest model limits |
| scikit-learn | Open source | **Recommended** | Small and well tested |
| Matplotlib | Open source | **Recommended** | Needed for diagnostics |
| Polars | Open source | **Optional** | Fast, but a second table library adds conversion bugs. DuckDB covers large files |
| linearmodels | Open source | **Optional** | No proposed model needs panel data yet |
| Riskfolio-Lib | Open source | **Optional** | Useful as an independent check, not as the engine. A new major version came out two days ago |
| Mesa | Open source | **Optional** | Now the leading candidate for the agent-based economy, as an option beside plain NumPy. The model thread compares them, and the owner approves before it is installed |
| SimPy | Open source | **Optional** | Add when the business models are approved |
| PyMC | Open source | **Optional** | Heavy, and slow without a C compiler. Add when a model needs priors |
| QuantLib | Open source | **Optional** | Large and complex. No proposed model needs it |
| Jupyter | Open source | **Optional** | Add when you want to explore by hand. Final results come from tested scripts |
| PyPortfolioOpt | Open source | **Rejected** | Thin layer over CVXPY. It hides the maths you want to show |
| Backtrader | Open source | **Rejected** | No release since 2023, GPL, and it includes live broker connections, which are banned |
| vectorbt | Source available | **Rejected** | Not open source by the usual definition, and it blocks any later sale of the app |
| PyTorch | Open source | **Rejected** | No proposed model uses a neural network. Local AI runs through Ollama, which does not need it |

### Data, storage and engineering

| Tool | Kind | Class | Reason |
|---|---|---|---|
| SQLite with SQLCipher | Open source | **Essential** | Encryption at rest without a server |
| SQLAlchemy and Alembic | Open source | **Essential** | Controlled migrations matter for financial records |
| Pydantic and Pandera | Open source | **Essential** | Validates every external response |
| keyring | Open source | **Essential** | Keeps secrets out of files |
| HTTPX and feedparser | Open source | **Essential** | Replaces most data MCP servers |
| pyalex, habanero and arxiv | Open source | **Essential** | Meets the research policy rule that every DOI is checked |
| pytest, Hypothesis, pytest-cov, pytest-benchmark | Open source | **Essential** | Generated tests suit accounting identities |
| Ruff | Open source | **Essential** | One fast tool |
| pip-audit, Bandit and CycloneDX | Open source | **Essential** | Free, offline apart from the advisory lookup |
| uv | Open source | **Essential** | Already installed. Locks exact versions with hashes |
| FastAPI and Uvicorn | Open source | **Recommended** | You already use it in `companion` |
| pdfplumber | Open source | **Recommended** | Permissive licence, no model download |
| Docling | Open source | **Optional** | Brings in PyTorch and models. Use only if arXiv source files are not available |
| Semgrep | Open source | **Optional** | Overlaps with two tools already chosen |
| Docker | Free for personal use; terms not re-read | **Optional** | Not needed by any chosen tool |
| Nougat and pix2tex | Open source | **Rejected** | Dormant. A wrongly read equation is worse than none |

### Interface and 2D game

| Tool | Kind | Class | Reason |
|---|---|---|---|
| React and React DOM | Open source | **Essential** | You already use it in `companion` |
| TypeScript | Open source | **Essential** | Type safety for money and units |
| Vite | Open source | **Essential** | Already used in `companion` |
| Phaser | Open source | **Essential** | Full 2D engine that shares the TypeScript stack, so no second language or export step |
| decimal.js and Zod | Open source | **Essential** | Ordinary numbers in JavaScript lose sen. Store money as whole sen |
| Vitest and fast-check | Open source | **Essential** | Shares the Vite setup |
| Playwright Test and axe | Open source | **Essential** | Repeatable, unlike browser MCP sessions |
| Biome | Open source | **Essential** | One tool, few dependencies |
| Apache ECharts | Open source | **Recommended** | One library covers finance and simulation charts |
| Tiled | Open source | **Recommended** | Install when game work starts, not now |
| PixiJS | Open source | **Optional** | Would mean writing scenes, input and audio ourselves |
| Godot | Open source | **Optional** | Excellent and free, but it splits the app into two technologies |
| Krita | Open source | **Optional** | Free drawing tool for original art. Install only if you will draw |
| Tauri | Open source | **Optional** | A packaging choice for later |
| Three.js, Unity, Unreal, Blender | Open source | **Rejected** | Your brief rules out heavy 3D graphics |
| Electron | Open source | **Rejected** | Ships a full browser for no gain here |

### Local AI

| Tool | Kind | Class | Reason |
|---|---|---|---|
| Ollama with qwen3.5:4b | Open source | **Recommended** | Private, free and already working. Code computes every figure and the model only explains |

### Data source

| Tool | Kind | Class | Reason |
|---|---|---|---|
| data.gov.my and OpenDOSM | Public data | **Essential** | Best Malaysian source: free, licensed and machine-readable |
| Bank Negara Malaysia OpenAPI | Public data | **Essential** | Primary source for monetary data. Needs the header `Accept: application/vnd.BNM.API.v1+json` |
| Your own CSV imports | Your data | **Essential** | The safest way to bring in real finances. No bank or broker login is stored |
| OpenAlex, Crossref and arXiv | Public data | **Essential** | Free, and enough for the research policy |
| NAPIC / JPPH | Public data | **Recommended** | The only detailed housing source. Download by hand and email NAPIC to confirm reuse before publishing anything |
| EPF (KWSP) | Public data | **Recommended** | Use the open dataset. Never automate login to a member account |
| World Bank | Public data | **Recommended** | Clear open licence |
| BIS statistics | Public data | **Recommended** | Usable terms for housing and credit |
| RSS feeds | Public data | **Recommended** | Free and simple with `feedparser`. Individual feed addresses still need checking |
| Securities Commission Malaysia | Public data | **Optional** | Do not copy tables into the app without permission |
| IMF data | Public data | **Optional** | World Bank terms are easier. Do not use for AI training |
| SEC EDGAR | Public data | **Optional** | US companies only. Add with `edgartools` (MIT, 6.7.0) when that lesson is built |
| GDELT | Public data | **Optional** | Noisy. News must not drive simulated prices without evidence |
| Semantic Scholar API | Public data | **Optional** | The licence blocks later commercial use |
| Bursa Malaysia market data | Paid licence | **Rejected** | The 2019 guidelines require a licence for distribution and for any use beyond display, end-of-day data included. No scraping. The simulation does not need it, and the owner decided on 24 Dec 2026 not to buy data or contact Bursa at this stage |
| FRED API | Public data | **Rejected** | **Its terms bar storing or caching data, and bar any use in developing or training machine learning**, without written consent. A reproducible model has to store its inputs |
| Yahoo Finance through yfinance | Unofficial access | **Rejected** | Its README says the Yahoo API is meant for personal use only. Prices with no licence cannot be the base of the app |

## Full records

### MCP server: records

#### GitHub MCP: Recommended

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source, hosted by GitHub |
| Official source | https://github.com/github/github-mcp-server |
| Developer or maintainer | GitHub |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.4.2 (22 Dec 2026, MCP Registry) |
| Installation requirements | Already connected on your PC at the read-only address |
| API key requirements | GitHub sign-in |
| Free-tier limitations | GitHub API limits apply |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | GitHub sees repository queries. Finance records must never be in a repository |
| Required permissions | Keep the read-only address. Limit to the CapitalWorld repository |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | `gh` command line (not installed) |
| CapitalWorld use cases | Read issues, pull requests and library source |
| Alternatives | `gh`, plain git |
| Recommendation | Already there and read-only. Useful once a repository exists |
| Verification status | Registry and licence read; seen connected on your PC, though its tool list timed out in one check |

#### Context7: Recommended

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Free-tier cloud service with an open-source client |
| Official source | https://github.com/upstash/context7 |
| Developer or maintainer | Upstash |
| Licence | MIT (client) |
| Maintenance status | Active |
| Latest verified release | 4.9.19 (22 Dec 2026) |
| Installation requirements | Plugin already on your PC; it needs you to sign in |
| API key requirements | Sign-in or API key |
| Free-tier limitations | 1,000 calls a month, then 20 a day. Private repositories need a paid plan |
| Hidden or recurring costs | None on the free plan |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Upstash sees each documentation question. Never include figures, names or real code with secrets |
| Required permissions | Outbound HTTPS only |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Reading official docs with web fetch |
| CapitalWorld use cases | Current docs for Phaser 4, TypeScript 7, NumPy 2.5 and other fast-moving libraries |
| Alternatives | Official docs sites |
| Recommendation | Several chosen libraries changed major version recently, so current docs prevent errors. The free limit is enough for one person |
| Verification status | Package contents inspected, plan page read, npm audit clean |

#### Serena: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/oraios/serena |
| Developer or maintainer | Oraios AI |
| Licence | GPL-3.0-or-later (SolidLSP part is MIT) |
| Maintenance status | Active |
| Latest verified release | 2.1.0 (19 Oct 2026, PyPI) |
| Installation requirements | `uvx` or `uv tool install serena-agent` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | Several hundred MB with language servers (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Local |
| Required permissions | Can read and edit code, so restrict it to the project folder |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Pyright LSP and TypeScript LSP plugins |
| CapitalWorld use cases | Symbol-level navigation in a large codebase |
| Alternatives | LSP plugins |
| Recommendation | Adds 57 declared dependencies for something the LSP plugins mostly cover. Revisit if the code grows large |
| Verification status | PyPI, registry and licence read |

#### Filesystem MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/modelcontextprotocol/servers |
| Developer or maintainer | MCP steering group |
| Licence | MIT moving to Apache-2.0 |
| Maintenance status | Active, reference implementation |
| Latest verified release | 2.5.0 (18 Dec 2026) |
| Installation requirements | `npx @modelcontextprotocol/server-filesystem <folder>` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | See security |
| Required permissions | Folders passed on the command line |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Fully covered by Claude Code file tools |
| CapitalWorld use cases | None |
| Alternatives | Claude Code Read, Edit and Write with permission rules |
| Recommendation | Duplicate. It would add a second route to files outside the project permission rules |
| Verification status | npm metadata and README read |

#### Sequential Thinking MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/modelcontextprotocol/servers |
| Developer or maintainer | MCP steering group |
| Licence | MIT moving to Apache-2.0 |
| Maintenance status | Active, reference implementation |
| Latest verified release | 2.2.2 (18 Dec 2026) |
| Installation requirements | `npx @modelcontextprotocol/server-sequential-thinking` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | See security |
| Required permissions | None |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Built-in reasoning and plan mode |
| CapitalWorld use cases | None |
| Alternatives | Plan mode |
| Recommendation | No added ability |
| Verification status | npm metadata and README read |

#### Memory MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/modelcontextprotocol/servers |
| Developer or maintainer | MCP steering group |
| Licence | MIT moving to Apache-2.0 |
| Maintenance status | Active, reference implementation |
| Latest verified release | 2.2.4 (18 Dec 2026) |
| Installation requirements | `npx @modelcontextprotocol/server-memory` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | See security |
| Required permissions | Writes one local file |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | CLAUDE.md, docs/ and built-in memory |
| CapitalWorld use cases | None |
| Alternatives | The registries in docs/ |
| Recommendation | A second memory would drift from the reviewed documents, and personal facts could collect there |
| Verification status | npm metadata and README read |

#### Fetch MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/modelcontextprotocol/servers |
| Developer or maintainer | MCP steering group |
| Licence | MIT moving to Apache-2.0 |
| Maintenance status | Active, reference implementation |
| Latest verified release | 2026.12.18 (18 Dec 2026) |
| Installation requirements | `uvx mcp-server-fetch` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Its README warns that it can reach local addresses, though private addresses are blocked by default |
| Data privacy implications | See security |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Built-in web fetch |
| CapitalWorld use cases | None |
| Alternatives | Built-in web fetch |
| Recommendation | Duplicate of a built-in |
| Verification status | PyPI metadata and README read |

#### Playwright MCP: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/microsoft/playwright-mcp |
| Developer or maintainer | Microsoft |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 0.0.88 (17 Dec 2026); your PC has 0.0.87 |
| Installation requirements | Already on your PC |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | 300 MB or more while a browser is open (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Local, but the browser reaches any site it opens. Use an isolated profile |
| Required permissions | Controls a browser |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Playwright Test, Chrome DevTools MCP |
| CapitalWorld use cases | Occasional interactive checks |
| Alternatives | Playwright Test, `@playwright/cli` |
| Recommendation | Its own README says coding agents may do better with the command line version, which uses fewer tokens. Leave off by default |
| Verification status | README and npm metadata read; seen connected on your PC |

#### Chrome DevTools MCP: Recommended

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/ChromeDevTools/chrome-devtools-mcp |
| Developer or maintainer | Google Chrome team |
| Licence | BSD-3-Clause (npm metadata) |
| Maintenance status | Active |
| Latest verified release | 1.17.0 (17 Dec 2026); your PC has 1.16.0 |
| Installation requirements | Already on your PC. Change its launch flags |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | 300 MB or more while a browser is open (estimate) |
| Security risks | Can read any page in the browser it controls |
| Data privacy implications | Usage statistics are on by default and trace URLs may go to Google. Add `--no-usage-statistics --no-performance-crux --isolated` |
| Required permissions | Controls a browser |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Playwright MCP |
| CapitalWorld use cases | Frame rate, memory and load profiling of the 2D game |
| Alternatives | Chrome DevTools by hand |
| Recommendation | Only candidate that gives real performance traces. Turn on only for performance work |
| Verification status | README, flags and npm metadata read; seen connected on your PC |

#### Penpot MCP: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source, with a free hosted service |
| Official source | https://help.penpot.app/mcp/ |
| Developer or maintainer | Penpot (Kaleido) |
| Licence | MPL-2.0 (Penpot repository) |
| Maintenance status | Active |
| Latest verified release | @penpot/mcp 2.15.4 (2 Jun 2026) |
| Installation requirements | Already connected on your PC |
| API key requirements | Personal MCP key or sign-in |
| Free-tier limitations | None stated on the MCP page |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Design files only. Use invented figures in mockups |
| Required permissions | Can change design files |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Figma, Canva, HTML prototypes |
| CapitalWorld use cases | Editable screen designs |
| Alternatives | HTML prototypes in the repository |
| Recommendation | The best free design tool here, but design in code is enough at first |
| Verification status | Official help page read; seen connected on your PC |

#### Figma MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Paid service with a very small free tier |
| Official source | https://developers.figma.com/docs/figma-mcp-server/ |
| Developer or maintainer | Figma |
| Licence | Proprietary service |
| Maintenance status | Active |
| Latest verified release | 1.0.3 (registry) |
| Installation requirements | `claude mcp add --transport http ...` |
| API key requirements | Figma sign-in |
| Free-tier limitations | 20 read calls a month on Starter with a View or Collab seat; the Starter plan lists none for Full and Dev seats |
| Hidden or recurring costs | A paid seat for real use |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Design files go to Figma |
| Required permissions | Reads and writes design files |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Penpot |
| CapitalWorld use cases | None |
| Alternatives | Penpot |
| Recommendation | The free limit is too small, and Penpot covers the need |
| Verification status | Official rate-limit page read |

#### SQLite MCP (reference): Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/modelcontextprotocol/servers-archived |
| Developer or maintainer | Archived |
| Licence | MIT |
| Maintenance status | **Archived, no security updates** |
| Latest verified release | 2025.4.25 (25 Apr 2025) |
| Installation requirements | `uvx mcp-server-sqlite` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Unmaintained code with write access to a database |
| Data privacy implications | Would let the model query the real ledger |
| Required permissions | Reads and writes the database |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Python `sqlite3`, DuckDB |
| CapitalWorld use cases | None |
| Alternatives | Project scripts against a synthetic database |
| Recommendation | Archived, and a direct path from the model to financial records is exactly what must not exist |
| Verification status | Official README and PyPI metadata read |

#### Jupyter MCP: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/datalayer/jupyter-mcp-server |
| Developer or maintainer | Datalayer |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 2.2.7 (16 Dec 2026) |
| Installation requirements | `uvx jupyter-mcp-server` with a running JupyterLab |
| API key requirements | Local Jupyter token |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 200 MB plus kernels (estimate) |
| Security risks | Runs any code in the kernel |
| Data privacy implications | Local |
| Required permissions | Same as the kernel |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Claude Code notebook editing and shell |
| CapitalWorld use cases | Live calibration notebooks |
| Alternatives | Scripts and tests |
| Recommendation | Scripts are easier to test and reproduce. Revisit if notebooks become central |
| Verification status | PyPI metadata read |

#### Hugging Face MCP: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Free-tier cloud service, open-source server |
| Official source | https://github.com/huggingface/hf-mcp-server |
| Developer or maintainer | Hugging Face |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 0.2.33 (registry) |
| Installation requirements | Already connected on your PC |
| API key requirements | Hugging Face sign-in |
| Free-tier limitations | Account limits apply; not checked |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Queries go to Hugging Face. Its app tools run in other people’s Spaces |
| Required permissions | Read-only token |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Website search |
| CapitalWorld use cases | Finding small local models |
| Alternatives | huggingface.co |
| Recommendation | Needed rarely. Off by default |
| Verification status | Registry and licence read; seen connected on your PC |

#### arXiv MCP: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/blazickjp/arxiv-mcp-server |
| Developer or maintainer | Joseph Blazick (one maintainer) |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 0.8.2 (8 Oct 2026) |
| Installation requirements | `uv tool install arxiv-mcp-server==0.8.2` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Has a clear security policy. Papers are untrusted text |
| Data privacy implications | Queries go to arXiv and Semantic Scholar |
| Required permissions | Writes downloaded papers to one folder |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | `arxiv` library |
| CapitalWorld use cases | Reading quantitative finance and econometrics preprints |
| Alternatives | `arxiv` Python library |
| Recommendation | Good server, but the library gives the same data inside a repeatable script |
| Verification status | Package contents and SECURITY.md inspected |

#### Semantic Scholar MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/smaniches/semantic-scholar-mcp |
| Developer or maintainer | Single community maintainers |
| Licence | MIT for a similar package, `semantic-scholar-mcp`; this one was not checked |
| Maintenance status | Active |
| Latest verified release | 1.7.16 (8 Dec 2026, registry) |
| Installation requirements | pip or uvx |
| API key requirements | Free API key |
| Free-tier limitations | 1 request a second with a key |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Queries go to a third party |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | OpenAlex, Crossref |
| CapitalWorld use cases | None |
| Alternatives | OpenAlex |
| Recommendation | No official server, and the API licence covers non-commercial research only |
| Verification status | Registry, API page and API licence read. Server code not inspected |

#### Crossref MCP (cyanheads): Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/cyanheads/crossref-mcp-server |
| Developer or maintainer | One community maintainer |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 0.6.1 (22 Dec 2026) |
| Installation requirements | `npx @cyanheads/crossref-mcp-server@0.6.1` (Node 24) |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | 38 packages, audit clean. Usage reports are off by default |
| Data privacy implications | Queries go to Crossref |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | `habanero` library |
| CapitalWorld use cases | Interactive DOI checks |
| Alternatives | `habanero` |
| Recommendation | The best community option, but DOI checks should be a repeatable script |
| Verification status | Package contents inspected, npm audit clean |

#### OpenAlex MCP (official): Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Free-tier cloud service |
| Official source | https://registry.modelcontextprotocol.io (org.openalex/openalex) |
| Developer or maintainer | OpenAlex, under its own domain name in the registry |
| Licence | Service. Data is CC0 |
| Maintenance status | Active |
| Latest verified release | 0.5.0 (21 Sep 2026, registry) |
| Installation requirements | `claude mcp add --transport http ...` |
| API key requirements | Free account for heavier use |
| Free-tier limitations | Free API budget of $1 a day with a key |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Queries go to OpenAlex |
| Required permissions | Outbound HTTPS |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | `pyalex` library |
| CapitalWorld use cases | Interactive literature search |
| Alternatives | `pyalex` |
| Recommendation | First choice if you later want a literature MCP server |
| Verification status | Registry entry read. Not connected or tested |

#### Zotero MCP: Optional

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/54yyyu/zotero-mcp |
| Developer or maintainer | One community maintainer |
| Licence | MIT AND AGPL-3.0-or-later |
| Maintenance status | Active |
| Latest verified release | 0.18.0 (9 Dec 2026) |
| Installation requirements | Zotero desktop plus `uv tool install zotero-mcp-server` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Local mode keeps your library on the PC |
| Required permissions | Can change your library |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | `references.csv` in docs/research/ |
| CapitalWorld use cases | Managing a large PDF library |
| Alternatives | `references.csv`, `kujenga/zotero-mcp` (MIT) |
| Recommendation | Not needed while the reference list is a small CSV |
| Verification status | Registry and PyPI metadata read |

#### Open Finance MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Client for a cloud service |
| Official source | https://github.com/Openfinanceorg/openfinance-app |
| Developer or maintainer | openfinance.sh |
| Licence | MIT (client) |
| Maintenance status | Active |
| Latest verified release | 0.2.0 (12 Oct 2026) |
| Installation requirements | `npx @openfinance-sh/mcp` |
| API key requirements | Account with the service |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | 2 high-severity advisories in its dependency tree on 24 Dec 2026 |
| Data privacy implications | **Sends linked bank data through api.openfinance.sh** |
| Required permissions | Reads linked financial accounts |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | CapitalWorld itself |
| CapitalWorld use cases | None |
| Alternatives | Manual entry or CSV import |
| Recommendation | Breaks the rule that real records never reach a third-party MCP server. Other servers with similar names cover Brazil or offer trading, which is also banned |
| Verification status | Package contents inspected, npm audit run |

#### Open Markets MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/danchev/openmarkets |
| Developer or maintainer | Dobri Danchev (one maintainer) |
| Licence | AGPL-3.0-or-later |
| Maintenance status | Active, beta |
| Latest verified release | 0.1.0b7 (30 Nov 2026) |
| Installation requirements | `uvx openmarkets` |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Queries go to Yahoo, WSJ and others |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Direct official sources |
| CapitalWorld use cases | None |
| Alternatives | Direct official sources |
| Recommendation | Beta, copyleft and built on Yahoo and WSJ endpoints with no clear data licence |
| Verification status | Package contents inspected |

#### FRED MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/stefanoamorelli/fred-mcp-server |
| Developer or maintainer | Stefano Amorelli (one maintainer) |
| Licence | AGPL-3.0 |
| Maintenance status | Active |
| Latest verified release | 1.2.0 (20 Aug 2026) |
| Installation requirements | `npx fred-mcp-server` |
| API key requirements | Free FRED key |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Queries go to FRED |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Original publishers |
| CapitalWorld use cases | None |
| Alternatives | Original publishers, World Bank |
| Recommendation | The blocker is FRED’s data terms, not the software. See the FRED API entry |
| Verification status | npm metadata read |

#### SEC EDGAR MCP: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://github.com/stefanoamorelli/sec-edgar-mcp |
| Developer or maintainer | Stefano Amorelli (one maintainer) |
| Licence | AGPL-3.0 |
| Maintenance status | Active |
| Latest verified release | 1.1.0 (20 Aug 2026) |
| Installation requirements | `uvx sec-edgar-mcp` |
| API key requirements | None; EDGAR wants a contact in the request header |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Queries go to the SEC |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | `edgartools` |
| CapitalWorld use cases | None |
| Alternatives | `edgartools` (MIT) |
| Recommendation | The library is better licensed and repeatable |
| Verification status | PyPI metadata read |

#### Yahoo Finance MCP servers: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source |
| Official source | https://registry.modelcontextprotocol.io (search: yahoo) |
| Developer or maintainer | Many unrelated authors |
| Licence | Varies |
| Maintenance status | Varies |
| Latest verified release | Many |
| Installation requirements | Varies |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Queries go to Yahoo |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | `yfinance` |
| CapitalWorld use cases | None |
| Alternatives | User-imported CSV |
| Recommendation | None is official, and all carry the `yfinance` licence problem |
| Verification status | Registry listing read |

#### World Bank, IMF, GDELT and RSS MCP servers: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Open source, some hosted |
| Official source | https://registry.modelcontextprotocol.io |
| Developer or maintainer | Community. No publisher-run server was found in the registry |
| Licence | Mostly Apache-2.0 or MIT |
| Maintenance status | Mostly active |
| Latest verified release | For example cyanheads worldbank 0.7.0, imf 0.6.2, gdelt 0.10.3 |
| Installation requirements | `claude mcp add --transport http ...` |
| API key requirements | Mostly none |
| Free-tier limitations | Upstream limits |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Hosted versions add another party |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Direct APIs |
| CapitalWorld use cases | None |
| Alternatives | A few lines of project code per source |
| Recommendation | The APIs are simple. Project code can record source, licence and retrieval time, which these cannot guarantee |
| Verification status | Registry listing read. Code not inspected |

#### OpenDOSM and BNM community servers: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Hosted by individuals |
| Official source | https://registry.modelcontextprotocol.io (search: opendosm, malaysia) |
| Developer or maintainer | pipeworx, theluckystrike |
| Licence | MIT (pipeworx client) |
| Maintenance status | Active |
| Latest verified release | pipeworx OpenDOSM 0.2.1 (4 Nov 2026) |
| Installation requirements | `claude mcp add --transport http ...` |
| API key requirements | None stated |
| Free-tier limitations | Not stated |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | The pipeworx package refers to its own gateway, gateway.pipeworx.io |
| Required permissions | Outbound network |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Official APIs |
| CapitalWorld use cases | None |
| Alternatives | CapitalWorld Malaysia data module |
| Recommendation | Adds a middleman to free official APIs |
| Verification status | pipeworx package contents inspected; the other was read in the registry only |

#### CapitalWorld Malaysia data server (custom): Recommended

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | To be built in this project |
| Official source | `services/data/` (proposed) |
| Developer or maintainer | CapitalWorld |
| Licence | Your choice |
| Maintenance status | Proposed |
| Latest verified release | None yet |
| Installation requirements | Build after the data module works, using the MCP Python SDK (MIT, 2.4.1) |
| API key requirements | None |
| Free-tier limitations | 4 requests a minute at data.gov.my, handled by a queue and cache |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Read-only tools, a fixed host list and no access to any ledger |
| Data privacy implications | Sends only public series names |
| Required permissions | Outbound HTTPS to two hosts, and one cache folder |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | None found |
| CapitalWorld use cases | Give Claude checked Malaysian statistics with source and date |
| Alternatives | Call the data module from scripts |
| Recommendation | Feasible at no cost. Build the module first and add the MCP layer only if it helps |
| Verification status | Both data.gov.my and BNM returned live data on 24 Dec 2026 |

#### Other MCP servers already on your PC: Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Mixed |
| Official source | Various |
| Developer or maintainer | Various |
| Licence | Not checked |
| Maintenance status | Installed for other projects |
| Latest verified release | Magic UI 2.1.1, a11y 1.1.1, Blender 2.5.2 |
| Installation requirements | Already installed |
| API key requirements | Slack, Linear, Atlassian, Notion and Intercom need sign-in |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local process |
| CPU and RAM requirements | About 50 to 150 MB RAM (estimate) |
| Security risks | Runs outside the Claude Code sandbox with your full user rights |
| Data privacy implications | Each is another party that could receive project text |
| Required permissions | Broad |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, stdio MCP |
| Overlap with existing tools | Not needed |
| CapitalWorld use cases | None in CapitalWorld |
| Alternatives | None |
| Recommendation | Switch off for this project only. Your other projects keep them |
| Verification status | Seen on your PC. Not audited |

#### claude.ai connectors (Canva, Google Drive, Docs, Personal Finance): Rejected

| Field | Finding |
|---|---|
| Tool category | MCP server |
| Kind | Connected cloud services |
| Official source | https://claude.ai |
| Developer or maintainer | Various |
| Licence | Proprietary services |
| Maintenance status | Connected or listed on your account |
| Latest verified release | Not applicable |
| Installation requirements | Already on your account |
| API key requirements | Signed in |
| Free-tier limitations | Not checked |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud |
| CPU and RAM requirements | None on your PC |
| Security risks | Third party sees every query. Results can carry prompt injection |
| Data privacy implications | Drive may hold personal files. Personal Finance reads real linked accounts |
| Required permissions | Your account data |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, HTTP MCP |
| Overlap with existing tools | Not needed for development |
| CapitalWorld use cases | None during development |
| Alternatives | Local files |
| Recommendation | Development must run on synthetic data. Turn off for the project with `disableClaudeAiConnectors` |
| Verification status | Seen in your account list and on your PC |

### Claude plugin or skill: records

#### Pyright LSP: Essential

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic (plugin), Microsoft (Pyright) |
| Licence | Apache-2.0 repository; Pyright is MIT |
| Maintenance status | Active |
| Latest verified release | pyright 1.1.414 (10 Sep 2026) |
| Installation requirements | `/plugin install pyright-lsp@claude-plugins-official` plus `pyright` from the lock file |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | 200 to 500 MB on a large project (estimate) |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | None on your PC |
| CapitalWorld use cases | Catches type and unit mistakes in calculation code |
| Alternatives | `mypy` |
| Recommendation | **The one new plugin to install.** Python is the calculation language and has no language server yet |
| Verification status | Official marketplace file read |

#### TypeScript LSP: Essential

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | typescript-language-server 6.1.0 (12 Nov 2026) |
| Installation requirements | Already on |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | 200 to 500 MB (estimate) |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | None |
| CapitalWorld use cases | Interface and game code |
| Alternatives | Compiler only |
| Recommendation | Already working for you |
| Verification status | Marketplace file read; seen on your PC |

#### Security Guidance: Essential

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 2.0.27 on your PC |
| Installation requirements | Already on |
| API key requirements | None |
| Free-tier limitations | Its reviews use your Claude plan allowance |
| Hidden or recurring costs | None extra on a Claude plan; metered if you use an API key |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | Sends code changes to Claude, as Claude Code already does. The key scan is local |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Built-in `/security-review` |
| CapitalWorld use cases | Blocks risky patterns and committed secrets |
| Alternatives | Bandit, `/security-review` |
| Recommendation | A good fit for a finance app. Keep on |
| Verification status | README read; seen on your PC |

#### Superpowers: Recommended

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/obra/superpowers |
| Developer or maintainer | Jesse Vincent |
| Licence | MIT |
| Maintenance status | Active, verified publisher |
| Latest verified release | 7.1.0 |
| Installation requirements | Already on |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Feature Dev, plan mode, Code Review |
| CapitalWorld use cases | Test-first work, debugging and planning discipline |
| Alternatives | Feature Dev |
| Recommendation | Already on and suits calculation work. Keep it and skip Feature Dev |
| Verification status | Manifest, licence and marketplace page read; seen on your PC |

#### Frontend Design: Recommended

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | Not versioned in what was read |
| Installation requirements | Already on |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | UI/UX Pro Max, impeccable, web-design-guidelines |
| CapitalWorld use cases | Finance screens and game interface |
| Alternatives | UI/UX Pro Max |
| Recommendation | Keep one design voice. This is the lightest |
| Verification status | Marketplace file read; seen on your PC |

#### UI/UX Pro Max: Optional

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill |
| Developer or maintainer | nextlevelbuilder |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.15.0 |
| Installation requirements | Already on |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Frontend Design |
| CapitalWorld use cases | Palette, font and chart lookups |
| Alternatives | Frontend Design |
| Recommendation | Useful look-up tables, but two design skills give conflicting advice. Off for this project until the design phase |
| Verification status | Manifest and licence read; seen on your PC |

#### Anthropic Skills (documents and examples): Optional

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/skills |
| Developer or maintainer | Anthropic |
| Licence | README states Apache-2.0 for many skills |
| Maintenance status | Active |
| Latest verified release | No release number seen |
| Installation requirements | Document skills are already on your account |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | None |
| CapitalWorld use cases | Reading PDF papers, exporting spreadsheets |
| Alternatives | `pdfplumber` |
| Recommendation | The PDF and spreadsheet skills are already available. The example bundle adds nothing here |
| Verification status | README read; seen on your PC |

#### Skill Creator: Recommended

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | Not versioned in what was read |
| Installation requirements | Already on your account and synced to your PC |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | None |
| CapitalWorld use cases | Building and testing the custom skills in Phase 9 |
| Alternatives | Write by hand |
| Recommendation | No install needed |
| Verification status | Seen on your account and PC |

#### Claude Scientific Skills (now Scientific Agent Skills): Optional

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/K-Dense-AI/scientific-agent-skills |
| Developer or maintainer | K-Dense Inc. |
| Licence | MIT for the repository; a skill can state its own |
| Maintenance status | Active, 177 skills |
| Latest verified release | v2.71.0 is the version its README pins; newer ones were not checked |
| Installation requirements | One skill at a time, pinned: `gh skill install K-Dense-AI/scientific-agent-skills <skill> --pin v2.71.0` |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Its README warns that skills can run code and that not all contributions get equal review |
| Data privacy implications | Some skills call outside services |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Custom CapitalWorld skills |
| CapitalWorld use cases | statsmodels, sympy, pymc, scikit-learn, statistical-analysis |
| Alternatives | Custom skills in section 5 |
| Recommendation | Never install the whole set. Mostly biology and chemistry. Borrow from single skills after reading them |
| Verification status | README, licence and 11 skill files confirmed at v2.71.0 |

#### Code Review plugin: Rejected

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | Not versioned in what was read |
| Installation requirements | A copy is on your PC, switched off |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Built-in `/code-review` |
| CapitalWorld use cases | None |
| Alternatives | Built-in `/code-review` |
| Recommendation | Same job as the built-in. Leave it off |
| Verification status | Marketplace file read; seen on your PC |

#### Code Simplifier: Rejected

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | Not versioned in what was read |
| Installation requirements | Not installed |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Built-in `/simplify` |
| CapitalWorld use cases | None |
| Alternatives | Built-in `/simplify` |
| Recommendation | Same job as the built-in |
| Verification status | Marketplace file read |

#### PR Review Toolkit: Optional

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | Not versioned in what was read |
| Installation requirements | `/plugin install pr-review-toolkit@claude-plugins-official` |
| API key requirements | None |
| Free-tier limitations | Several agents per review, so it uses more of your plan |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | `/code-review`, Superpowers |
| CapitalWorld use cases | Silent-failure and test-coverage review |
| Alternatives | Built-in `/code-review` |
| Recommendation | Only worth it once the project uses pull requests |
| Verification status | Marketplace file read |

#### Feature Dev: Rejected

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Open source |
| Official source | https://github.com/anthropics/claude-plugins-official |
| Developer or maintainer | Anthropic |
| Licence | Apache-2.0 repository |
| Maintenance status | Active |
| Latest verified release | Not versioned in what was read |
| Installation requirements | Not installed |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | Superpowers |
| CapitalWorld use cases | None |
| Alternatives | Superpowers |
| Recommendation | Two competing workflows would confuse each session |
| Verification status | Marketplace file read |

#### Other plugins and skills on your PC: Rejected

| Field | Finding |
|---|---|
| Tool category | Claude plugin or skill |
| Kind | Mixed |
| Official source | Various |
| Developer or maintainer | Various |
| Licence | Not checked |
| Maintenance status | Installed for other projects |
| Latest verified release | pydantic-ai, example-skills, 13 three.js skills, impeccable, Vercel skills |
| Installation requirements | Already installed |
| API key requirements | None |
| Free-tier limitations | None, but it uses your Claude plan allowance |
| Hidden or recurring costs | None beyond the Claude plan |
| Local or cloud execution | Local instructions |
| CPU and RAM requirements | None beyond Claude Code |
| Security risks | Plugins can run hooks and commands. Review before each update |
| Data privacy implications | No new party beyond Anthropic |
| Required permissions | Same as Claude Code |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Native |
| Overlap with existing tools | 3D and web-portfolio work |
| CapitalWorld use cases | None in CapitalWorld |
| Alternatives | None |
| Recommendation | The game is 2D. Switch plugins off for this project only |
| Verification status | Seen on your PC. Not audited |

### Scientific library: records

#### NumPy: Essential

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://numpy.org |
| Developer or maintainer | NumPy team |
| Licence | BSD-3-Clause and others |
| Maintenance status | Active |
| Latest verified release | 2.5.5 (15 Nov 2026) |
| Installation requirements | `uv add numpy==2.5.5` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | All array maths and seeded random numbers |
| Alternatives | None |
| Recommendation | Base of every other library |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### SciPy: Essential

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://scipy.org |
| Developer or maintainer | SciPy team |
| Licence | BSD |
| Maintenance status | Active |
| Latest verified release | 1.18.1 (21 Aug 2026) |
| Installation requirements | `uv add scipy==1.18.1` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Optimisers, distributions, statistical tests |
| Alternatives | None |
| Recommendation | Needed to fit and test models |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### pandas: Essential

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://pandas.pydata.org |
| Developer or maintainer | pandas team |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 3.1.2 (30 Nov 2026) |
| Installation requirements | `uv add pandas==3.1.2` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | Polars, DuckDB |
| CapitalWorld use cases | Dated economic and price series |
| Alternatives | Polars |
| Recommendation | statsmodels, arch and most data clients expect it |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Polars: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://pola.rs |
| Developer or maintainer | Ritchie Vink |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.2.0 (24 Nov 2026) |
| Installation requirements | `uv add polars==2.2.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | pandas, DuckDB |
| CapitalWorld use cases | Very large tables |
| Alternatives | DuckDB |
| Recommendation | Fast, but a second table library adds conversion bugs. DuckDB covers large files |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### DuckDB: Recommended

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://duckdb.org |
| Developer or maintainer | DuckDB Foundation |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.0.1 (20 Nov 2026) |
| Installation requirements | `uv add duckdb==2.0.1` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | SQLite |
| CapitalWorld use cases | Query downloaded public data files without a server |
| Alternatives | SQLite |
| Recommendation | No server, no cost. 2.0.0 is already on your PC. Research data only, never the ledger |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### PyArrow: Recommended

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://arrow.apache.org |
| Developer or maintainer | Apache Arrow |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 26.0.1 (27.0.0 is newer, 21 Dec 2026) |
| Installation requirements | `uv add pyarrow==26.0.1` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Reading official Parquet files |
| Alternatives | CSV |
| Recommendation | data.gov.my publishes Parquet |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### SymPy: Essential

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://www.sympy.org |
| Developer or maintainer | SymPy team |
| Licence | BSD |
| Maintenance status | Active, slow release pace |
| Latest verified release | 1.14.0 (27 Apr 2025) |
| Installation requirements | `uv add sympy==1.14.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Check typed-in equations, derivatives and units |
| Alternatives | None |
| Recommendation | Turns an extracted equation into something testable |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### statsmodels: Essential

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://www.statsmodels.org |
| Developer or maintainer | statsmodels team |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 0.15.0 (30 Aug 2026) |
| Installation requirements | `uv add statsmodels==0.15.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Regression, time series, VAR benchmark, diagnostics |
| Alternatives | R |
| Recommendation | Standard Python econometrics |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### ARCH: Essential

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/bashtage/arch |
| Developer or maintainer | Kevin Sheppard |
| Licence | NCSA (permissive) |
| Maintenance status | Active |
| Latest verified release | 9.0.0 (11 Nov 2026) |
| Installation requirements | `uv add arch==9.0.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | GJR-GARCH with Student-t shocks, block bootstrap |
| Alternatives | rugarch in R |
| Recommendation | Directly supports proposed models FIN-01 and PRT-02 |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### linearmodels: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/bashtage/linearmodels |
| Developer or maintainer | Kevin Sheppard |
| Licence | NCSA (permissive) |
| Maintenance status | Active |
| Latest verified release | 7.1 (16 Oct 2026) |
| Installation requirements | `uv add linearmodels==7.1` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | statsmodels |
| CapitalWorld use cases | Panel data and asset-pricing tests |
| Alternatives | statsmodels |
| Recommendation | No proposed model needs panel data yet |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### CVXPY: Recommended

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://www.cvxpy.org |
| Developer or maintainer | CVXPY developers |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 1.9.4 (1.10.0 is newer, 20 Dec 2026) |
| Installation requirements | `uv add cvxpy==1.9.4` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Portfolio lessons with written-out constraints |
| Alternatives | SciPy optimisers |
| Recommendation | Every constraint is visible, which suits teaching |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### PyPortfolioOpt: Rejected

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/pyportfolio/pyportfolioopt |
| Developer or maintainer | Robert Martin |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 1.6.0 (26 Feb 2026) |
| Installation requirements | `uv add PyPortfolioOpt==1.6.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | CVXPY |
| CapitalWorld use cases | None |
| Alternatives | CVXPY |
| Recommendation | Thin layer over CVXPY. It hides the maths you want to show |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Riskfolio-Lib: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/dcajasn/Riskfolio-Lib |
| Developer or maintainer | Dany Cajas |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 8.0.0 (22 Dec 2026) |
| Installation requirements | `uv add riskfolio-lib==8.0.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | CVXPY |
| CapitalWorld use cases | Cross-check of CVaR portfolios |
| Alternatives | skfolio (BSD-3-Clause, 1.18.0), CVXPY |
| Recommendation | Useful as an independent check, not as the engine. A new major version came out two days ago |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Mesa: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/mesa/mesa |
| Developer or maintainer | Mesa team |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 3.5.5 (21 Dec 2026) |
| Installation requirements | `uv add mesa==3.5.5` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Agent-based comparison model and “how bubbles form” lesson |
| Alternatives | Plain NumPy |
| Recommendation | Now the leading candidate for the agent-based economy, as an option beside plain NumPy. The model thread compares them, and the owner approves before it is installed |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### SimPy: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://gitlab.com/team-simpy/simpy/ |
| Developer or maintainer | SimPy team |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 4.1.2 (24 May 2026) |
| Installation requirements | `uv add simpy==4.1.2` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Queues and stock for business simulation (BUS-04) |
| Alternatives | Queue formulas |
| Recommendation | Add when the business models are approved |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### PyMC: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://www.pymc.io |
| Developer or maintainer | PyMC developers |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 6.5.1 (19 Dec 2026) |
| Installation requirements | `uv add pymc==6.5.1` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Minutes to hours per fit, 2 to 8 GB (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Bayesian calibration with uncertain parameters |
| Alternatives | statsmodels, SciPy |
| Recommendation | Heavy, and slow without a C compiler. Add when a model needs priors |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### SALib: Recommended

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/SALib/SALib |
| Developer or maintainer | SALib team |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 1.6.0 (19 Sep 2026) |
| Installation requirements | `uv add SALib==1.6.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Which parameters drive the results |
| Alternatives | By hand |
| Recommendation | Needed for honest model limits |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### QuantLib: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://www.quantlib.org |
| Developer or maintainer | QuantLib team |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 1.44.1 (17 Dec 2026) |
| Installation requirements | `uv add QuantLib==1.44.1` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Bond and sukuk pricing checks |
| Alternatives | Own formulas |
| Recommendation | Large and complex. No proposed model needs it |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Backtrader: Rejected

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://github.com/mementum/backtrader |
| Developer or maintainer | Daniel Rodriguez |
| Licence | GPLv3+ |
| Maintenance status | **Dormant since 2023** |
| Latest verified release | 1.9.78.123 (19 Apr 2023) |
| Installation requirements | `uv add backtrader==1.9.78.123` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | None |
| Alternatives | Own replay engine |
| Recommendation | No release since 2023, GPL, and it includes live broker connections, which are banned |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### vectorbt: Rejected

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Source available |
| Official source | https://github.com/polakowo/vectorbt |
| Developer or maintainer | Oleg Polakow |
| Licence | Commons Clause: may not be sold |
| Maintenance status | Active |
| Latest verified release | 1.2.3 (24 Dec 2026) |
| Installation requirements | `uv add vectorbt==1.2.3` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | None |
| Alternatives | Own replay engine |
| Recommendation | Not open source by the usual definition, and it blocks any later sale of the app |
| Verification status | PyPI metadata and licence file read |

#### scikit-learn: Recommended

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://scikit-learn.org |
| Developer or maintainer | scikit-learn team |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 1.10.0 (9 Dec 2026) |
| Installation requirements | `uv add scikit-learn==1.10.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Shrunk covariance (PRT-04), out-of-sample splits |
| Alternatives | None |
| Recommendation | Small and well tested |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### PyTorch: Rejected

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://pytorch.org |
| Developer or maintainer | PyTorch team |
| Licence | Mostly BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 2.16.0 (17 Dec 2026) |
| Installation requirements | `uv add torch==2.16.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Windows CPU wheel is 132 MB; GPU builds are larger |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | None |
| Alternatives | scikit-learn, Ollama |
| Recommendation | No proposed model uses a neural network. Local AI runs through Ollama, which does not need it |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Jupyter: Optional

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://jupyter.org |
| Developer or maintainer | Project Jupyter |
| Licence | BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 4.7.0 (14 Dec 2026) |
| Installation requirements | `uv add jupyterlab==4.7.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Exploration |
| Alternatives | Scripts and pytest |
| Recommendation | Add when you want to explore by hand. Final results come from tested scripts |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Matplotlib: Recommended

| Field | Finding |
|---|---|
| Tool category | Scientific library |
| Kind | Open source |
| Official source | https://matplotlib.org |
| Developer or maintainer | Matplotlib team |
| Licence | Matplotlib (PSF-style) |
| Maintenance status | Active |
| Latest verified release | 3.11.2 (11 Sep 2026) |
| Installation requirements | `uv add matplotlib==3.11.2` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Pulls in Pillow 13.0.0, which has one open crash advisory (GHSA-rr9w-vmjp-9cg9) with no fix released. Do not open untrusted image files |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Validation charts |
| Alternatives | ECharts |
| Recommendation | Needed for diagnostics |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

### Data, storage and engineering: records

#### SQLite with SQLCipher: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/coleifer/sqlcipher3 |
| Developer or maintainer | Charles Leifer and others |
| Licence | Not stated in PyPI metadata; confirm before release |
| Maintenance status | Active |
| Latest verified release | 0.6.5 (0.7.0 is newer, 20 Dec 2026) |
| Installation requirements | `uv add sqlcipher3==0.6.5` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Encrypted real ledger. A separate file for the virtual ledger |
| Alternatives | Plain SQLite with BitLocker |
| Recommendation | Encryption at rest without a server |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### SQLAlchemy and Alembic: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://www.sqlalchemy.org |
| Developer or maintainer | Mike Bayer |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.1.10 (4 Dec 2026; Alembic 1.20.1) |
| Installation requirements | `uv add sqlalchemy==2.1.10` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Ledger tables and tracked schema changes |
| Alternatives | Raw SQL |
| Recommendation | Controlled migrations matter for financial records |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Pydantic and Pandera: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://pydantic.dev |
| Developer or maintainer | Pydantic, Pandera teams |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.14.4 (19 Nov 2026; Pandera 0.36.0 pinned) |
| Installation requirements | `uv add pydantic==2.14.4` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Reject bad data before it reaches a model or ledger |
| Alternatives | Own checks |
| Recommendation | Validates every external response |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### keyring: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/jaraco/keyring |
| Developer or maintainer | Jason R. Coombs and others |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 25.7.0 (16 Nov 2025) |
| Installation requirements | `uv add keyring==25.7.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Uses the Windows credential store on your PC |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Database key and API keys in Windows Credential Manager |
| Alternatives | Environment variables |
| Recommendation | Keeps secrets out of files |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### FastAPI and Uvicorn: Recommended

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://fastapi.tiangolo.com |
| Developer or maintainer | Sebastián Ramírez, Kludex |
| Licence | MIT and BSD-3-Clause |
| Maintenance status | Active |
| Latest verified release | 0.167.0 (0.168.4 is newer, 21 Dec 2026) |
| Installation requirements | `uv add fastapi==0.167.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Bind to 127.0.0.1 only and require a session token |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Local service between the interface and the calculations |
| Alternatives | None |
| Recommendation | You already use it in `companion` |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### HTTPX and feedparser: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://www.python-httpx.org |
| Developer or maintainer | Encode; Kurt McKee |
| Licence | BSD |
| Maintenance status | Active |
| Latest verified release | 0.29.0 (26 Nov 2026; feedparser 6.0.14) |
| Installation requirements | `uv add httpx==0.29.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Outbound HTTPS to a fixed host list |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Official data APIs and RSS feeds |
| Alternatives | requests |
| Recommendation | Replaces most data MCP servers |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### pyalex, habanero and arxiv: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://pypi.org/project/pyalex/ |
| Developer or maintainer | Independent maintainers |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 0.21 / 2.9.2 / 4.1.1 (23 Feb, 17 Jun and 9 Dec 2026) |
| Installation requirements | `uv add pyalex==0.21 habanero==2.9.2 arxiv==4.1.1` |
| API key requirements | Free OpenAlex key recommended |
| Free-tier limitations | OpenAlex $1 a day free; Crossref 10 requests per interval in the polite pool |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Search terms go to OpenAlex, Crossref and arXiv. Crossref’s polite pool asks for a contact email, so use a project address or skip it |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Find papers and confirm DOIs and retractions in a repeatable script |
| Alternatives | Literature MCP servers |
| Recommendation | Meets the research policy rule that every DOI is checked |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### pdfplumber: Recommended

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/jsvine/pdfplumber |
| Developer or maintainer | Jeremy Singer-Vine |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 0.11.11 (21 Nov 2026) |
| Installation requirements | `uv add pdfplumber==0.11.11` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Text and tables from papers and NAPIC or BNM reports |
| Alternatives | PyMuPDF (AGPL) |
| Recommendation | Permissive licence, no model download |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Docling: Optional

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/docling-project/docling |
| Developer or maintainer | IBM Research and contributors |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 2.159.2 (23 Dec 2026) |
| Installation requirements | `uv add docling==2.159.2` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Several GB of disk; 4 GB RAM or more (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Layout and formula extraction from scanned papers |
| Alternatives | arXiv LaTeX source plus manual check |
| Recommendation | Brings in PyTorch and models. Use only if arXiv source files are not available |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Nougat and pix2tex: Rejected

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/facebookresearch/nougat |
| Developer or maintainer | Meta; Lukas Blecher |
| Licence | MIT |
| Maintenance status | **Dormant** |
| Latest verified release | 0.1.17 / 0.1.4 (4 Oct 2023 / 18 Jan 2025) |
| Installation requirements | `uv add nougat-ocr==0.1.17 / 0.1.4` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | None |
| Alternatives | arXiv LaTeX source, SymPy check |
| Recommendation | Dormant. A wrongly read equation is worse than none |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### pytest, Hypothesis, pytest-cov, pytest-benchmark: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://pytest.org |
| Developer or maintainer | pytest and Hypothesis teams |
| Licence | MIT; Hypothesis is MPL-2.0 |
| Maintenance status | Active |
| Latest verified release | 9.2.0 / 6.170.41 (27 Oct 2026) |
| Installation requirements | `uv add pytest==9.2.0 / 6.170.41` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Ledger balance rules on thousands of generated cases, speed checks |
| Alternatives | unittest |
| Recommendation | Generated tests suit accounting identities |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Ruff: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/astral-sh/ruff |
| Developer or maintainer | Astral, OpenAI (as listed on PyPI) |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 0.17.7 (0.17.8 is newer, 17 Dec 2026) |
| Installation requirements | `uv add ruff==0.17.7` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Lint and format |
| Alternatives | flake8, Black |
| Recommendation | One fast tool |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### pip-audit, Bandit and CycloneDX: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://github.com/pypa/pip-audit |
| Developer or maintainer | PyPA, PyCQA, OWASP CycloneDX |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 2.10.1 / 1.9.4 / 9.0.2 (10 Jun, 25 Feb and 1 Dec 2026) |
| Installation requirements | `uv add pip-audit==2.10.1 / 1.9.4 / 9.0.2` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends package names to the advisory service |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Known-vulnerability check, code scan, parts list |
| Alternatives | Semgrep |
| Recommendation | Free, offline apart from the advisory lookup |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### Semgrep: Optional

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://semgrep.dev |
| Developer or maintainer | Semgrep Inc. |
| Licence | LGPL-2.1-or-later |
| Maintenance status | Active |
| Latest verified release | 1.190.0 (17 Dec 2026) |
| Installation requirements | `uv add semgrep==1.190.0` in the project environment, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light. Runs on one CPU core (estimate) |
| Security risks | Normal package supply-chain risk. Pinned by version and hash |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as the Python process |
| Compatibility with Windows | Yes. Windows wheel for Python 3.13 confirmed |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | Bandit, Security Guidance |
| CapitalWorld use cases | Deeper code scan |
| Alternatives | Bandit, Security Guidance |
| Recommendation | Overlaps with two tools already chosen |
| Verification status | PyPI metadata read; Windows + Python 3.13 resolution tested |

#### uv: Essential

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Open source |
| Official source | https://docs.astral.sh/uv/ |
| Developer or maintainer | Astral |
| Licence | MIT or Apache-2.0 (from general knowledge, not re-read) |
| Maintenance status | Active |
| Latest verified release | 0.13.15 on your PC |
| Installation requirements | Already installed |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light |
| Security risks | Normal desktop application risk. Download from the official site only |
| Data privacy implications | Works offline |
| Required permissions | Your user account |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | pip, conda |
| CapitalWorld use cases | One locked Python environment for the project |
| Alternatives | pip and venv |
| Recommendation | Already installed. Locks exact versions with hashes |
| Verification status | Seen on your PC; used for the resolution test |

#### Docker: Optional

| Field | Finding |
|---|---|
| Tool category | Data, storage and engineering |
| Kind | Free for personal use; terms not re-read |
| Official source | https://www.docker.com |
| Developer or maintainer | Docker Inc. |
| Licence | Mixed |
| Maintenance status | Active |
| Latest verified release | Not checked |
| Installation requirements | Not installed. Needs WSL2 on your PC |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | 2 GB RAM or more (estimate) |
| Security risks | Normal desktop application risk. Download from the official site only |
| Data privacy implications | Works offline |
| Required permissions | Your user account |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | uv environment |
| CapitalWorld use cases | Isolating untrusted tools |
| Alternatives | WSL2 alone |
| Recommendation | Not needed by any chosen tool |
| Verification status | Confirmed absent from your PC. Service terms not checked |

### Interface and 2D game: records

#### React and React DOM: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://react.dev |
| Developer or maintainer | Meta and community |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 19.3.1 (14 Oct 2026) |
| Installation requirements | `npm install --ignore-scripts react@19.3.1`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Finance screens and game menus |
| Alternatives | Svelte, Vue |
| Recommendation | You already use it in `companion` |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### TypeScript: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://www.typescriptlang.org |
| Developer or maintainer | Microsoft |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 7.0.2 (7.1.2 is newer, 17 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts typescript@7.0.2`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | All interface and game code |
| Alternatives | None |
| Recommendation | Type safety for money and units |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Vite: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://vite.dev |
| Developer or maintainer | Vite team |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 8.4.2 (8.4.6 is newer, 24 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts vite@8.4.2`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | Bind to localhost only. Same npm controls as the rest |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Build and local dev server |
| Alternatives | None |
| Recommendation | Already used in `companion` |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Phaser: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://phaser.io |
| Developer or maintainer | Phaser Studio |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 4.2.1 (4.3.0 is newer, 10 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts phaser@4.2.1`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Runs on integrated graphics (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | 2D city, characters and property scenes |
| Alternatives | PixiJS, Godot |
| Recommendation | Full 2D engine that shares the TypeScript stack, so no second language or export step |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### PixiJS: Optional

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://pixijs.com |
| Developer or maintainer | PixiJS team |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 8.24.0 (18 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts pixi.js@8.24.0`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | Phaser |
| CapitalWorld use cases | Renderer only |
| Alternatives | Phaser |
| Recommendation | Would mean writing scenes, input and audio ourselves |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Godot: Optional

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://godotengine.org |
| Developer or maintainer | Godot Foundation |
| Licence | MIT (from general knowledge) |
| Maintenance status | Active |
| Latest verified release | 4.8 (December 2026) |
| Installation requirements | Separate editor |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light for 2D (estimate) |
| Security risks | Normal desktop application risk. Download from the official site only |
| Data privacy implications | Works offline |
| Required permissions | Your user account |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | Phaser |
| CapitalWorld use cases | Fallback if the game outgrows the browser |
| Alternatives | Phaser |
| Recommendation | Excellent and free, but it splits the app into two technologies |
| Verification status | Release reported by several news sites; official page not opened |

#### Three.js, Unity, Unreal, Blender: Rejected

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://threejs.org |
| Developer or maintainer | Various |
| Licence | MIT for Three.js; others vary |
| Maintenance status | Active |
| Latest verified release | 0.188.0 (21 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts three@0.188.0`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | None |
| Alternatives | Phaser |
| Recommendation | Your brief rules out heavy 3D graphics |
| Verification status | Three.js metadata read. Others not audited |

#### Apache ECharts: Recommended

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://echarts.apache.org |
| Developer or maintainer | Apache Software Foundation |
| Licence | Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 6.1.0 (19 May 2026) |
| Installation requirements | `npm install --ignore-scripts echarts@6.1.0`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Net worth, allocation, candles and uncertainty bands |
| Alternatives | lightweight-charts (Apache-2.0), Recharts (MIT) |
| Recommendation | One library covers finance and simulation charts |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### decimal.js and Zod: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://github.com/MikeMcl/decimal.js |
| Developer or maintainer | Michael Mclaughlin; Colin McDonnell |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 10.6.0 / 4.6.7 (6 Jul 2025 / 12 Oct 2026) |
| Installation requirements | `npm install --ignore-scripts decimal.js@10.6.0 / 4.6.7`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Exact money display and checked data in the interface |
| Alternatives | big.js |
| Recommendation | Ordinary numbers in JavaScript lose sen. Store money as whole sen |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Vitest and fast-check: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://vitest.dev |
| Developer or maintainer | Vitest and fast-check teams |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 5.1.2 / 4.11.0 (25 Nov 2026) |
| Installation requirements | `npm install --ignore-scripts vitest@5.1.2 / 4.11.0`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Interface unit and generated tests |
| Alternatives | Jest |
| Recommendation | Shares the Vite setup |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Playwright Test and axe: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://playwright.dev |
| Developer or maintainer | Microsoft; Deque |
| Licence | Apache-2.0; axe is MPL-2.0 |
| Maintenance status | Active |
| Latest verified release | 1.65.2 / 4.14.1 (1.66.1 is newer, 17 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts @playwright/test@1.65.2 / 4.14.1`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Browser download of several hundred MB (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | End-to-end and accessibility tests |
| Alternatives | Cypress |
| Recommendation | Repeatable, unlike browser MCP sessions |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Biome: Essential

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://biomejs.dev |
| Developer or maintainer | Biome team |
| Licence | MIT or Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | 2.6.10 (2.6.12 is newer, 22 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts @biomejs/biome@2.6.10`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | None |
| CapitalWorld use cases | Lint and format |
| Alternatives | ESLint with Prettier |
| Recommendation | One tool, few dependencies |
| Verification status | npm metadata read; dependency tree resolved and audited |

#### Tiled: Recommended

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://www.mapeditor.org |
| Developer or maintainer | Thorbjørn Lindeijer |
| Licence | GPL-2.0 editor; maps you make are yours (from general knowledge) |
| Maintenance status | Active |
| Latest verified release | 1.12 (13 Mar 2026) or later |
| Installation requirements | Installer from mapeditor.org |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light |
| Security risks | Normal desktop application risk. Download from the official site only |
| Data privacy implications | Works offline |
| Required permissions | Your user account |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | None |
| CapitalWorld use cases | City and building maps, exported as JSON for Phaser |
| Alternatives | Maps in code |
| Recommendation | Install when game work starts, not now |
| Verification status | Release post and JSON format page found in search. Licence not re-read |

#### Krita: Optional

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://krita.org |
| Developer or maintainer | Krita Foundation, KDE |
| Licence | GPL-3.0 (from general knowledge) |
| Maintenance status | Active |
| Latest verified release | Not checked |
| Installation requirements | Installer from krita.org |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | 2 GB RAM or more (estimate) |
| Security risks | Normal desktop application risk. Download from the official site only |
| Data privacy implications | Works offline |
| Required permissions | Your user account |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | None |
| CapitalWorld use cases | Original anime-style sprites and backgrounds |
| Alternatives | Commissioned or CC0 art |
| Recommendation | Free drawing tool for original art. Install only if you will draw |
| Verification status | Official licence and download pages found, not read in full |

#### Tauri: Optional

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://tauri.app |
| Developer or maintainer | Tauri Programme |
| Licence | MIT or Apache-2.0 |
| Maintenance status | Active |
| Latest verified release | CLI 2.13.1 (12 Dec 2026) |
| Installation requirements | Needs Rust, which your PC does not have |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Lighter than Electron (estimate) |
| Security risks | Normal desktop application risk. Download from the official site only |
| Data privacy implications | Works offline |
| Required permissions | Your user account |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | Browser window |
| CapitalWorld use cases | Package the app as a Windows program later |
| Alternatives | Browser on localhost, Electron |
| Recommendation | A packaging choice for later |
| Verification status | npm metadata read |

#### Electron: Rejected

| Field | Finding |
|---|---|
| Tool category | Interface and 2D game |
| Kind | Open source |
| Official source | https://www.electronjs.org |
| Developer or maintainer | OpenJS Foundation |
| Licence | MIT |
| Maintenance status | Active |
| Latest verified release | 45.8.2 (18 Dec 2026) |
| Installation requirements | `npm install --ignore-scripts electron@45.8.2`, from the lock file |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | Light (estimate) |
| Security risks | npm supply-chain risk. Install scripts off, lock file kept, `npm audit` clean on 24 Dec 2026 |
| Data privacy implications | Sends nothing anywhere |
| Required permissions | Same file access as Node, or browser only once built |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, run through the shell |
| Overlap with existing tools | Tauri |
| CapitalWorld use cases | None |
| Alternatives | Tauri, browser |
| Recommendation | Ships a full browser for no gain here |
| Verification status | npm metadata read; dependency tree resolved and audited |

### Local AI: records

#### Ollama with qwen3.5:4b: Recommended

| Field | Finding |
|---|---|
| Tool category | Local AI |
| Kind | Open source |
| Official source | https://ollama.com |
| Developer or maintainer | Ollama; Alibaba Qwen (model) |
| Licence | Client library MIT; model Apache-2.0 (from a model card that inherits it) |
| Maintenance status | Active |
| Latest verified release | 0.40.25 on your PC |
| Installation requirements | Already installed, with the model |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | 3.3 GB model. Fits your 8 GB graphics card when about 4 GB is free |
| Security risks | Keep it on localhost. Model output is never a market number |
| Data privacy implications | Runs on your PC. Do not use Ollama cloud models for personal data |
| Required permissions | Local port only |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Separate application |
| Overlap with existing tools | None |
| CapitalWorld use cases | Explaining results, sorting transactions, answering questions about your own records |
| Alternatives | No AI, or larger models that spill into RAM |
| Recommendation | Private, free and already working. Code computes every figure and the model only explains |
| Verification status | Seen on your PC; model card read. Quality on your tasks not tested |

### Data source: records

#### data.gov.my and OpenDOSM: Essential

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://developer.data.gov.my |
| Developer or maintainer | Government of Malaysia (Department of Statistics, National Digital Department) |
| Licence | CC BY 4.0 on the datasets checked |
| Maintenance status | Active |
| Latest verified release | Daily to yearly by dataset |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None. A token can be requested by email |
| Free-tier limitations | 4 requests a minute |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | BNM for some series |
| CapitalWorld use cases | Prices, output, jobs, incomes, exchange rates, EPF dividends |
| Alternatives | CSV and Parquet downloads |
| Recommendation | Best Malaysian source: free, licensed and machine-readable |
| Verification status | **Live API call succeeded** (EPF dividends, 24 Dec 2026). Use `/data-catalogue/` with the final slash, because the address without it redirects. Terms and limits read |

#### Bank Negara Malaysia OpenAPI: Essential

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://www.bnm.gov.my/-/bnm-openapi |
| Developer or maintainer | Bank Negara Malaysia |
| Licence | BNM dataset terms: free, commercial use allowed, attribution needed |
| Maintenance status | Active |
| Latest verified release | By series |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None found |
| Free-tier limitations | Not published on the page read |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | data.gov.my |
| CapitalWorld use cases | Policy rate, base rates, exchange rates, interbank rates |
| Alternatives | data.gov.my copies |
| Recommendation | Primary source for monetary data. Needs the header `Accept: application/vnd.BNM.API.v1+json` |
| Verification status | Terms and dataset list read. **Live policy-rate call succeeded** from the PC on 24 Dec 2026 |

#### NAPIC / JPPH: Recommended

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://napic.jpph.gov.my/ms/data-transaksi |
| Developer or maintainer | Valuation and Property Services Department |
| Licence | Copyright reserved. No open licence found on the site |
| Maintenance status | Active |
| Latest verified release | Quarterly index and transactions |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None for published pages |
| Free-tier limitations | No API found |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | BIS |
| CapitalWorld use cases | House price index and transaction prices |
| Alternatives | BIS property prices for the national index |
| Recommendation | The only detailed housing source. Download by hand and email NAPIC to confirm reuse before publishing anything |
| Verification status | Transaction and index pages read. File format and terms not confirmed |

#### EPF (KWSP): Recommended

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://data.gov.my/data-catalogue/epf_dividend |
| Developer or maintainer | Employees Provident Fund |
| Licence | CC BY 4.0 through data.gov.my |
| Maintenance status | Active |
| Latest verified release | Yearly, updated 28 Feb 2026 |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | 4 requests a minute |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | None |
| CapitalWorld use cases | Retirement lessons with real dividend history since 1952 |
| Alternatives | EPF annual reports |
| Recommendation | Use the open dataset. Never automate login to a member account |
| Verification status | Dataset page read and **live API call succeeded** |

#### Securities Commission Malaysia: Optional

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://www.sc.com.my/analytics |
| Developer or maintainer | Securities Commission Malaysia |
| Licence | All rights reserved. Storing in a retrieval system needs written permission |
| Maintenance status | Active |
| Latest verified release | Not stated |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | No API found |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | None |
| CapitalWorld use cases | Read by hand for context; fund and market size |
| Alternatives | BNM and data.gov.my |
| Recommendation | Do not copy tables into the app without permission |
| Verification status | Disclaimer and analytics pages read |

#### Bursa Malaysia market data: Rejected

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Paid licence |
| Official source | https://www.bursamalaysia.com |
| Developer or maintainer | Bursa Malaysia |
| Licence | Information Services Licence Agreement needed |
| Maintenance status | Active |
| Latest verified release | Continuous |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | Licence |
| Free-tier limitations | No free feed found |
| Hidden or recurring costs | Not being bought |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | None |
| CapitalWorld use cases | None. The virtual economy makes its own prices |
| Alternatives | Your own broker statements; simulated prices |
| Recommendation | The 2019 guidelines require a licence for distribution and for any use beyond display, end-of-day data included. No scraping. The simulation does not need it, and the owner decided on 24 Dec 2026 not to buy data or contact Bursa at this stage |
| Verification status | Official 2019 guidelines read. A newer version may exist |

#### Your own CSV imports: Essential

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Your data |
| Official source | Local files |
| Developer or maintainer | You |
| Licence | Your records; check your broker’s terms on price data |
| Maintenance status | Not applicable |
| Latest verified release | When you import |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | None |
| Hidden or recurring costs | None |
| Local or cloud execution | Local |
| CPU and RAM requirements | None |
| Security risks | Parse as untrusted. Never commit to git |
| Data privacy implications | Stays on your PC |
| Required permissions | One import folder |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | None |
| CapitalWorld use cases | Real holdings, transactions and trade prices |
| Alternatives | Manual entry |
| Recommendation | The safest way to bring in real finances. No bank or broker login is stored |
| Verification status | Design choice, nothing to verify |

#### World Bank: Recommended

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://data.worldbank.org/summary-terms-of-use |
| Developer or maintainer | World Bank |
| Licence | CC BY 4.0 unless the series says otherwise |
| Maintenance status | Active |
| Latest verified release | Mostly yearly |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None (from general knowledge) |
| Free-tier limitations | Not checked |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | IMF |
| CapitalWorld use cases | Long-run and cross-country comparison |
| Alternatives | OECD, BIS |
| Recommendation | Clear open licence |
| Verification status | Terms read. API not called |

#### BIS statistics: Recommended

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://www.bis.org/terms_statistics.htm |
| Developer or maintainer | Bank for International Settlements |
| Licence | Free with attribution; no added charge in a paid product |
| Maintenance status | Active |
| Latest verified release | By series |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None (from general knowledge) |
| Free-tier limitations | Not checked |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | NAPIC |
| CapitalWorld use cases | National house prices and credit series |
| Alternatives | NAPIC |
| Recommendation | Usable terms for housing and credit |
| Verification status | Terms read. Malaysian coverage and API not confirmed |

#### IMF data: Optional

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://www.imf.org/en/about/copyright-and-terms |
| Developer or maintainer | International Monetary Fund |
| Licence | Attribution; permission needed for commercial reuse |
| Maintenance status | Active |
| Latest verified release | By series |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | Not checked |
| Free-tier limitations | **Automated bulk download is barred** without permission |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | World Bank |
| CapitalWorld use cases | Manual look-ups |
| Alternatives | World Bank |
| Recommendation | World Bank terms are easier. Do not use for AI training |
| Verification status | Terms read |

#### FRED API: Rejected

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://fred.stlouisfed.org/legal/ |
| Developer or maintainer | Federal Reserve Bank of St. Louis |
| Licence | Custom terms |
| Maintenance status | Active |
| Latest verified release | By series |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | Free key |
| Free-tier limitations | Not needed |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | Original publishers |
| CapitalWorld use cases | Look at charts in the browser only |
| Alternatives | BLS, BEA, US Treasury, World Bank |
| Recommendation | **Its terms bar storing or caching data, and bar any use in developing or training machine learning**, without written consent. A reproducible model has to store its inputs |
| Verification status | Legal page read; the storage clause was also quoted in an independent report |

#### SEC EDGAR: Optional

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://www.sec.gov/developer |
| Developer or maintainer | US Securities and Exchange Commission |
| Licence | US government filings (reuse terms not read) |
| Maintenance status | Active |
| Latest verified release | Continuous |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | 10 requests a second |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | None |
| CapitalWorld use cases | Real financial statements for analysis lessons |
| Alternatives | Company annual reports |
| Recommendation | US companies only. Add with `edgartools` (MIT, 6.7.0) when that lesson is built |
| Verification status | Developer page read. API not called |

#### Yahoo Finance through yfinance: Rejected

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Unofficial access |
| Official source | https://github.com/ranaroussi/yfinance |
| Developer or maintainer | Ran Aroussi |
| Licence | Apache-2.0 code; Yahoo’s data is separate |
| Maintenance status | Active |
| Latest verified release | 1.9.0 (17 Dec 2026) |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | Undocumented, and breaks without notice |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | None |
| CapitalWorld use cases | None in the app |
| Alternatives | Your own CSV imports |
| Recommendation | Its README says the Yahoo API is meant for personal use only. Prices with no licence cannot be the base of the app |
| Verification status | README and PyPI metadata read |

#### GDELT: Optional

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://www.gdeltproject.org |
| Developer or maintainer | GDELT Project |
| Licence | Terms not read directly |
| Maintenance status | Active |
| Latest verified release | Continuous |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | Rate limited; exact number not published on the page read |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | RSS |
| CapitalWorld use cases | News volume by topic |
| Alternatives | RSS feeds |
| Recommendation | Noisy. News must not drive simulated prices without evidence |
| Verification status | Official blog post on limits read |

#### RSS feeds: Recommended

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | BNM, DOSM, SC and publisher feeds |
| Developer or maintainer | Each publisher |
| Licence | Headline and link only, unless the feed allows more |
| Maintenance status | Not applicable |
| Latest verified release | Continuous |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | None |
| Free-tier limitations | Poll hourly at most |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | GDELT |
| CapitalWorld use cases | Technology and economy watch list |
| Alternatives | GDELT |
| Recommendation | Free and simple with `feedparser`. Individual feed addresses still need checking |
| Verification status | Library verified. Feeds not checked |

#### OpenAlex, Crossref and arXiv: Essential

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://help.openalex.org/access/pricing/ |
| Developer or maintainer | OpenAlex; Crossref; arXiv |
| Licence | OpenAlex data is CC0; others not re-read |
| Maintenance status | Active |
| Latest verified release | Continuous |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | Free OpenAlex key recommended |
| Free-tier limitations | OpenAlex $1 a day free, about 1,000 searches; Crossref 5 or 10 requests per interval |
| Hidden or recurring costs | None at this level |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | Each other, by design: two sources confirm a DOI |
| CapitalWorld use cases | Finding and checking papers |
| Alternatives | Semantic Scholar |
| Recommendation | Free, and enough for the research policy |
| Verification status | Pricing, sign-in and rate-limit pages read |

#### Semantic Scholar API: Optional

| Field | Finding |
|---|---|
| Tool category | Data source |
| Kind | Public data |
| Official source | https://semanticscholar.org/product/api |
| Developer or maintainer | Allen Institute for AI |
| Licence | Non-commercial research and education; attribution needed |
| Maintenance status | Active |
| Latest verified release | Continuous |
| Installation requirements | No install. HTTPS request or file download |
| API key requirements | Optional |
| Free-tier limitations | 1 request a second with a key |
| Hidden or recurring costs | None |
| Local or cloud execution | Cloud source, cached locally |
| CPU and RAM requirements | None |
| Security risks | Treat every response as untrusted input. Validate the schema before storing |
| Data privacy implications | The source sees your IP address and which series you ask for. Never put personal figures in a query |
| Required permissions | Outbound HTTPS to that one host |
| Compatibility with Windows | Yes |
| Compatibility with Claude Code | Yes, through project code |
| Overlap with existing tools | OpenAlex |
| CapitalWorld use cases | Citation context |
| Alternatives | OpenAlex |
| Recommendation | The licence blocks later commercial use |
| Verification status | API and licence pages read |
