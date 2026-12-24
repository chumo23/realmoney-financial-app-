# MCP registry

**Approved by chumo on 24 December 2026.** Full records are in `TOOLKIT_AUDIT.md`. No MCP server may be added to CapitalWorld without an entry here and chumo's approval.

## Decision
**Add no new third-party MCP server.** Your PC already has more than this project needs. Keep three and switch the rest off for this project only.

| Server | Setting for CapitalWorld |
|---|---|
| GitHub (read-only address) | On once a repository exists |
| Context7 | On after you sign in. 1,000 free calls a month |
| Chrome DevTools | Off by default. On for performance work, with `--no-usage-statistics --no-performance-crux --isolated` |
| Penpot, Playwright, Hugging Face | Off by default. Turn on for a specific task |
| Magic UI, a11y, Blender, Slack, Linear, Atlassian, Notion, Intercom, Figma | Off for this project |
| Canva, Google Drive, Claude Docs and other claude.ai connectors | Off for this project |

Switching off for one project uses the `/mcp` panel. Your other projects are not affected. A project settings file cannot block a server by itself: Claude Code reads `deniedMcpServers` only from user or managed settings ([docs](https://code.claude.com/docs/en/managed-mcp)). The project file therefore also denies those servers' tools.

## Why data sources get code instead of MCP servers
A model must be rebuilt later from the same inputs. Project code can store the source, licence, retrieval time and checksum of each file. A chat tool call leaves none of that behind. It also removes a middleman.

## Malaysia finance server
**Feasible at no licence cost, as our own small server.** No publisher-run server was found. Two community servers exist and are rejected, because they are run by individuals and one package points to its own gateway.

1. Build a normal data module for data.gov.my, OpenDOSM and BNM.
2. Queue requests to stay under 4 a minute at data.gov.my, and cache the results.
3. Store source, licence, observation date and retrieval time with every value.
4. Add NAPIC only as hand-downloaded files, once reuse is confirmed.
5. Leave out Bursa prices and Securities Commission tables. Both need permission.
6. Wrap the module as a read-only MCP server if it proves useful.

**Still to confirm:** BNM's API did not answer from the research environment, so it needs one test call from your PC.

## All candidates

| Tool name | Maintainer | Licence | Release | Local or cloud execution | Classification | Recommendation |
|---|---|---|---|---|---|---|
| GitHub MCP | GitHub | MIT | 2.4.2 (22 Dec 2026, MCP Registry) | Cloud | **Recommended** | Already there and read-only. Useful once a repository exists |
| Context7 | Upstash | MIT (client) | 4.9.19 (22 Dec 2026) | Cloud | **Recommended** | Several chosen libraries changed major version recently, so current docs prevent errors. The free limit is enough for one person |
| Chrome DevTools MCP | Google Chrome team | BSD-3-Clause (npm metadata) | 1.17.0 (17 Dec 2026); your PC has 1.16.0 | Local process | **Recommended** | Only candidate that gives real performance traces. Turn on only for performance work |
| CapitalWorld Malaysia data server (custom) | CapitalWorld | Your choice | None yet | Local process | **Recommended** | Feasible at no cost. Build the module first and add the MCP layer only if it helps |
| Serena | Oraios AI | GPL-3.0-or-later (SolidLSP part is MIT) | 2.1.0 (19 Oct 2026, PyPI) | Local process | **Optional** | Adds 57 declared dependencies for something the LSP plugins mostly cover. Revisit if the code grows large |
| Playwright MCP | Microsoft | Apache-2.0 | 0.0.88 (17 Dec 2026); your PC has 0.0.87 | Local process | **Optional** | Its own README says coding agents may do better with the command line version, which uses fewer tokens. Leave off by default |
| Penpot MCP | Penpot (Kaleido) | MPL-2.0 (Penpot repository) | @penpot/mcp 2.15.4 (2 Jun 2026) | Cloud | **Optional** | The best free design tool here, but design in code is enough at first |
| Jupyter MCP | Datalayer | BSD-3-Clause | 2.2.7 (16 Dec 2026) | Local process | **Optional** | Scripts are easier to test and reproduce. Revisit if notebooks become central |
| Hugging Face MCP | Hugging Face | MIT | 0.2.33 (registry) | Cloud | **Optional** | Needed rarely. Off by default |
| arXiv MCP | Joseph Blazick (one maintainer) | Apache-2.0 | 0.8.2 (8 Oct 2026) | Local process | **Optional** | Good server, but the library gives the same data inside a repeatable script |
| Crossref MCP (cyanheads) | One community maintainer | Apache-2.0 | 0.6.1 (22 Dec 2026) | Local process | **Optional** | The best community option, but DOI checks should be a repeatable script |
| OpenAlex MCP (official) | OpenAlex, under its own domain name in the registry | Service. Data is CC0 | 0.5.0 (21 Sep 2026, registry) | Cloud | **Optional** | First choice if you later want a literature MCP server |
| Zotero MCP | One community maintainer | MIT AND AGPL-3.0-or-later | 0.18.0 (9 Dec 2026) | Local process | **Optional** | Not needed while the reference list is a small CSV |
| Filesystem MCP | MCP steering group | MIT moving to Apache-2.0 | 2.5.0 (18 Dec 2026) | Local process | **Rejected** | Duplicate. It would add a second route to files outside the project permission rules |
| Sequential Thinking MCP | MCP steering group | MIT moving to Apache-2.0 | 2.2.2 (18 Dec 2026) | Local process | **Rejected** | No added ability |
| Memory MCP | MCP steering group | MIT moving to Apache-2.0 | 2.2.4 (18 Dec 2026) | Local process | **Rejected** | A second memory would drift from the reviewed documents, and personal facts could collect there |
| Fetch MCP | MCP steering group | MIT moving to Apache-2.0 | 2026.12.18 (18 Dec 2026) | Local process | **Rejected** | Duplicate of a built-in |
| Figma MCP | Figma | Proprietary service | 1.0.3 (registry) | Cloud | **Rejected** | The free limit is too small, and Penpot covers the need |
| SQLite MCP (reference) | Archived | MIT | 2025.4.25 (25 Apr 2025) | Local process | **Rejected** | Archived, and a direct path from the model to financial records is exactly what must not exist |
| Semantic Scholar MCP | Single community maintainers | MIT for a similar package, `semantic-scholar-mcp`; this one was not checked | 1.7.16 (8 Dec 2026, registry) | Local process | **Rejected** | No official server, and the API licence covers non-commercial research only |
| Open Finance MCP | openfinance.sh | MIT (client) | 0.2.0 (12 Oct 2026) | Local process | **Rejected** | Breaks the rule that real records never reach a third-party MCP server. Other servers with similar names cover Brazil or offer trading, which is also banned |
| Open Markets MCP | Dobri Danchev (one maintainer) | AGPL-3.0-or-later | 0.1.0b7 (30 Nov 2026) | Local process | **Rejected** | Beta, copyleft and built on Yahoo and WSJ endpoints with no clear data licence |
| FRED MCP | Stefano Amorelli (one maintainer) | AGPL-3.0 | 1.2.0 (20 Aug 2026) | Local process | **Rejected** | The blocker is FRED’s data terms, not the software. See the FRED API entry |
| SEC EDGAR MCP | Stefano Amorelli (one maintainer) | AGPL-3.0 | 1.1.0 (20 Aug 2026) | Local process | **Rejected** | The library is better licensed and repeatable |
| Yahoo Finance MCP servers | Many unrelated authors | Varies | Many | Local process | **Rejected** | None is official, and all carry the `yfinance` licence problem |
| World Bank, IMF, GDELT and RSS MCP servers | Community. No publisher-run server was found in the registry | Mostly Apache-2.0 or MIT | For example cyanheads worldbank 0.7.0, imf 0.6.2, gdelt 0.10.3 | Cloud | **Rejected** | The APIs are simple. Project code can record source, licence and retrieval time, which these cannot guarantee |
| OpenDOSM and BNM community servers | pipeworx, theluckystrike | MIT (pipeworx client) | pipeworx OpenDOSM 0.2.1 (4 Nov 2026) | Cloud | **Rejected** | Adds a middleman to free official APIs |
| Other MCP servers already on your PC | Various | Not checked | Magic UI 2.1.1, a11y 1.1.1, Blender 2.5.2 | Local process | **Rejected** | Switch off for this project only. Your other projects keep them |
| claude.ai connectors (Canva, Google Drive, Docs, Personal Finance) | Various | Proprietary services | Not applicable | Cloud | **Rejected** | Development must run on synthetic data. Turn off for the project with `disableClaudeAiConnectors` |
