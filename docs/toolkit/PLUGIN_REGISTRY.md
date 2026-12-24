# Plugin registry

**Approved by chumo on 24 December 2026.** Full records are in `TOOLKIT_AUDIT.md`.

## Decision
**Install one plugin: Pyright LSP.** Everything else you need is already on your PC.

| Plugin | CapitalWorld setting |
|---|---|
| Pyright LSP | **Install** |
| TypeScript LSP, Security Guidance, Superpowers, Frontend Design, Context7 | Keep on |
| Skill Creator | Already on your account |
| UI/UX Pro Max | Off here until the design phase |
| pydantic-ai, example-skills | Off here |
| Code Review copy | Stay off |
| Feature Dev, Code Simplifier | Do not install |
| PR Review Toolkit | Later, if you use pull requests |

## Overlaps settled
| Job | Keep | Leave out |
|---|---|---|
| Working method | Superpowers | Feature Dev |
| Code review | Built-in `/code-review` | Code Review plugin, PR Review Toolkit |
| Simplifying code | Built-in `/simplify` | Code Simplifier |
| Security review | Security Guidance and built-in `/security-review` | Semgrep plugin |
| Visual design | Frontend Design | UI/UX Pro Max, impeccable |

The official marketplace file listed 316 plugins on 24 December 2026. Anthropic's own README says it cannot verify what third-party plugins contain, so being listed is not a security check. User-folder skills such as the three.js set load by description and can stay where they are.

## All candidates

| Tool name | Maintainer | Licence | Release | Classification | Recommendation |
|---|---|---|---|---|---|
| Pyright LSP | Anthropic (plugin), Microsoft (Pyright) | Apache-2.0 repository; Pyright is MIT | pyright 1.1.414 (10 Sep 2026) | **Essential** | **The one new plugin to install.** Python is the calculation language and has no language server yet |
| TypeScript LSP | Anthropic | Apache-2.0 repository | typescript-language-server 6.1.0 (12 Nov 2026) | **Essential** | Already working for you |
| Security Guidance | Anthropic | Apache-2.0 | 2.0.27 on your PC | **Essential** | A good fit for a finance app. Keep on |
| Superpowers | Jesse Vincent | MIT | 7.1.0 | **Recommended** | Already on and suits calculation work. Keep it and skip Feature Dev |
| Frontend Design | Anthropic | Apache-2.0 repository | Not versioned in what was read | **Recommended** | Keep one design voice. This is the lightest |
| Skill Creator | Anthropic | Apache-2.0 repository | Not versioned in what was read | **Recommended** | No install needed |
| UI/UX Pro Max | nextlevelbuilder | MIT | 2.15.0 | **Optional** | Useful look-up tables, but two design skills give conflicting advice. Off for this project until the design phase |
| Anthropic Skills (documents and examples) | Anthropic | README states Apache-2.0 for many skills | No release number seen | **Optional** | The PDF and spreadsheet skills are already available. The example bundle adds nothing here |
| Claude Scientific Skills (now Scientific Agent Skills) | K-Dense Inc. | MIT for the repository; a skill can state its own | v2.71.0 is the version its README pins; newer ones were not checked | **Optional** | Never install the whole set. Mostly biology and chemistry. Borrow from single skills after reading them |
| PR Review Toolkit | Anthropic | Apache-2.0 repository | Not versioned in what was read | **Optional** | Only worth it once the project uses pull requests |
| Code Review plugin | Anthropic | Apache-2.0 repository | Not versioned in what was read | **Rejected** | Same job as the built-in. Leave it off |
| Code Simplifier | Anthropic | Apache-2.0 repository | Not versioned in what was read | **Rejected** | Same job as the built-in |
| Feature Dev | Anthropic | Apache-2.0 repository | Not versioned in what was read | **Rejected** | Two competing workflows would confuse each session |
| Other plugins and skills on your PC | Various | Not checked | pydantic-ai, example-skills, 13 three.js skills, impeccable, Vercel skills | **Rejected** | The game is 2D. Switch plugins off for this project only |
