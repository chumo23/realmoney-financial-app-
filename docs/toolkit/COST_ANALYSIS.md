# Cost analysis

**Checked 24 December 2026.**

## Bottom line
**RM0 a month beyond the Claude plan you already have.** Nothing in the proposed toolkit needs a paid subscription or a card.

| Item | Cost | Limit |
|---|---|---|
| Python, TypeScript, Phaser and all libraries | RM0 | None |
| Ollama with qwen3.5:4b | RM0, plus electricity | Your 8 GB graphics card |
| data.gov.my, OpenDOSM, BNM, World Bank | RM0 | 4 requests a minute at data.gov.my |
| OpenAlex | RM0 | $1 of use a day free, about 1,000 searches |
| Crossref, arXiv | RM0 | Rate limits |
| Context7 | RM0 | 1,000 calls a month, then 20 a day |
| GitHub read-only server | RM0 | Normal API limits |
| Disk space | RM0 | About 230 MB of Python downloads, plus npm packages and a test browser. Allow 3 GB (estimate) |

## Costs to watch
| Item | Why it matters |
|---|---|
| Claude plan usage | Security Guidance, Superpowers and review tools use your allowance. If you hit limits, first set `ENABLE_STOP_REVIEW=0`, which keeps commit checks |
| **Bursa Malaysia price data** | The one real cost if you want genuine KLSE replay. No quote obtained. The 2019 guidelines mention discretionary waivers for students and academics |
| OpenAlex past the free allowance | Prepaid, and only if you choose to add funds |
| Code signing for a Windows installer | Only if you share the app publicly. Not priced |

## Avoided
| Avoided | Instead |
|---|---|
| Figma paid seat | Penpot or design in code |
| Paid market data services | Official statistics and your own imports |
| Cloud hosting and databases | Local files |
| Cloud AI for personal data | Ollama |

## Computing needs
Your PC (16 cores, 32 GB memory, 8 GB graphics) is well above what the first build needs. The model thread measured 10,000 ten-year daily market paths in 1.1 seconds on one core. Only optional Bayesian fitting or larger AI models would strain it.
