# Installation plan

**Approved by chumo on 24 December 2026. Results go in `TEST_REPORT.md`.**

## What your PC already has
Inspected read-only on 24 December 2026.

| Item | Found | Action |
|---|---|---|
| Windows 11 Home, i7-14650HX, 32 GB, RTX 4060 8 GB | Fine | None |
| D: drive, 134 GB free | Fine | None |
| Python 3.13.5, standard and free-threaded | `py` picks free-threaded by default | Pin standard 3.13 for this project |
| uv 0.13.15, Node 24.13.0, npm 11.6.2, Git 2.56.1, VS Code | Fine | None |
| Ollama 0.40.25 with qwen3.5:4b | Fine | None |
| Claude Code 2.1.346 | Works, not on PATH | Optional PATH fix |
| Docker, WSL2, Rust, `gh` | Absent | Not needed |
| `D:\Mo.Finance` | Empty | Use as the project folder |
| `D:\workspace\companion` | A separate app: React, Vite, FastAPI, encrypted local database | Use as a reference, never edit it |

**Separate from this project:** `companion` has 43 commits and no remote copy. If that disk fails, the work is lost.

## The minimum toolkit

| Part | Choice |
|---|---|
| Install on the PC | One plugin (Pyright LSP). No new MCP server |
| Python, project only | 35 pinned packages |
| Web and game, project only | 14 pinned packages |
| Switch off for this project | Unrelated MCP servers, connectors and two or three plugins |
| Local AI | What you already have |

## Steps

### 1. Project folder
```powershell
cd D:\Mo.Finance
git init
```
Copy in `CLAUDE.md` and `docs/`, then add `.gitignore` and `.claude/settings.json` from `SECURITY_POLICY.md`.

### 2. Python, inside the project
```powershell
uv sync --frozen --no-build
```
`pyproject.toml` pins the 35 packages and `uv.lock` fixes every dependency with its hash. `.python-version` selects standard 3.13.

### 3. Web and game packages
```powershell
npm ci --ignore-scripts
npx playwright install chromium
```

### 4. Claude Code
```text
/plugin install pyright-lsp@claude-plugins-official
/mcp        (switch off the servers listed in MCP_REGISTRY.md, for this project)
/plugin     (switch off ui-ux-pro-max, pydantic-ai and example-skills, project scope)
```
Sign in to Context7 when asked. Your other plugins were recorded under a marketplace called `anthropic-plugin-directory`, so the plugin name may need that suffix instead.

### 5. Tests before calling it done

| Area | Test | Pass |
|---|---|---|
| Python | Import every package, check it is not the free-threaded build | No errors |
| Calculation | Fit GJR-GARCH to made-up data with known parameters | Recovered within stated error |
| Calculation | Solve a two-asset portfolio by hand and in CVXPY | Match |
| Database | Create, close and reopen an encrypted file; try a wrong key | Opens, then refuses |
| Web | Build a blank Phaser scene and run one browser test | Passes |
| BNM | One policy-rate request with the header in the data registry | Valid response |
| data.gov.my | One request, and the queue holds at 4 a minute | Valid response |
| Local AI | One prompt with the network off | Answers |
| Security | `pip-audit`, `npm audit`, Bandit | Only the known Pillow notice |
| Isolation | Claude's file tools try to read outside the project | Refused |
| MCP | `/mcp` list | Only approved servers on |

Results go in `docs/toolkit/TEST_REPORT.md`, failures included.

### 6. Afterwards
Phase 9 builds the custom skills in the order given in `SKILLS_REGISTRY.md`. Phase 10 settles the application architecture with the model thread.

## Undo
Project packages live in `.venv` and `node_modules`, so deleting those two folders removes them. Remove the plugin with `/plugin`. Turn servers back on in `/mcp`. No global setting is changed, apart from the plugin and the per-project MCP switches that Claude Code keeps in your user profile.

## Missing capabilities
| Gap | Plan |
|---|---|
| Agent-based economy framework | Mesa or plain NumPy. The model thread compares them, then you approve |
| NAPIC reuse terms | Email NAPIC before publishing anything |
| Automatic equation reading | Manual, checked in SymPy |
| Stock-flow package | Own code with balance tests |
| Ready-made Malaysian data server | Build our own small module |
| Command sandbox on Windows | Keep real data outside the project; WSL2 later if wanted |
