# Data source registry

**Checked 24 December 2026.** This is a reading of published terms, not legal advice. Check here before downloading anything.

## Malaysian sources

| Source | Automatic access | Reuse | Decision |
|---|---|---|---|
| data.gov.my, OpenDOSM | Yes. No key, 4 requests a minute | CC BY 4.0 on datasets checked | **Use** |
| Bank Negara Malaysia | Yes, 12 datasets listed | Free with attribution, commercial use allowed | **Use** |
| EPF | Dividend history through data.gov.my | CC BY 4.0 | **Use** |
| NAPIC | No API found | All rights reserved, and no open licence found | **Manual download. Ask first before publishing** |
| Securities Commission | No API found | Written permission needed to store | Read only |
| Bursa Malaysia | Licence needed | Licence needed, end-of-day data included | **Not without a licence** |

### Attribution to show in the app
- "Source: Bank Negara Malaysia", with a link to its [dataset terms](https://www.bnm.gov.my/terms-of-use-bnm-datasets).
- Dataset name, publisher and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for data.gov.my and OpenDOSM.

## Findings that change the design
1. **FRED is out.** Its [legal terms](https://fred.stlouisfed.org/legal/) bar storing or caching its data and using it to develop or train machine learning, without written consent. A repeatable model must store its inputs. Use the original US publishers or the World Bank.
2. **No market data is required.** CapitalWorld is an independent artificial economy that makes its own companies and prices. Public data is optional, for calibration and benchmarks only. Do not buy data or contact Bursa Malaysia at this stage.
3. **The IMF bars automated bulk download** without permission.

## All sources

| Tool name | Licence | API key requirements | Free-tier limitations | CapitalWorld use cases | Classification | Verification status |
|---|---|---|---|---|---|---|
| data.gov.my and OpenDOSM | CC BY 4.0 on the datasets checked | None. A token can be requested by email | 4 requests a minute | Prices, output, jobs, incomes, exchange rates, EPF dividends | **Essential** | **Live API call succeeded** (EPF dividends, 24 Dec 2026). Use `/data-catalogue/` with the final slash, because the address without it redirects. Terms and limits read |
| Bank Negara Malaysia OpenAPI | BNM dataset terms: free, commercial use allowed, attribution needed | None found | Not published on the page read | Policy rate, base rates, exchange rates, interbank rates | **Essential** | Terms and dataset list read. **Live policy-rate call succeeded** from the PC on 24 Dec 2026 |
| Your own CSV imports | Your records; check your broker’s terms on price data | None | None | Real holdings, transactions and trade prices | **Essential** | Design choice, nothing to verify |
| OpenAlex, Crossref and arXiv | OpenAlex data is CC0; others not re-read | Free OpenAlex key recommended | OpenAlex $1 a day free, about 1,000 searches; Crossref 5 or 10 requests per interval | Finding and checking papers | **Essential** | Pricing, sign-in and rate-limit pages read |
| NAPIC / JPPH | Copyright reserved. No open licence found on the site | None for published pages | No API found | House price index and transaction prices | **Recommended** | Transaction and index pages read. File format and terms not confirmed |
| EPF (KWSP) | CC BY 4.0 through data.gov.my | None | 4 requests a minute | Retirement lessons with real dividend history since 1952 | **Recommended** | Dataset page read and **live API call succeeded** |
| World Bank | CC BY 4.0 unless the series says otherwise | None (from general knowledge) | Not checked | Long-run and cross-country comparison | **Recommended** | Terms read. API not called |
| BIS statistics | Free with attribution; no added charge in a paid product | None (from general knowledge) | Not checked | National house prices and credit series | **Recommended** | Terms read. Malaysian coverage and API not confirmed |
| RSS feeds | Headline and link only, unless the feed allows more | None | Poll hourly at most | Technology and economy watch list | **Recommended** | Library verified. Feeds not checked |
| Securities Commission Malaysia | All rights reserved. Storing in a retrieval system needs written permission | None | No API found | Read by hand for context; fund and market size | **Optional** | Disclaimer and analytics pages read |
| IMF data | Attribution; permission needed for commercial reuse | Not checked | **Automated bulk download is barred** without permission | Manual look-ups | **Optional** | Terms read |
| SEC EDGAR | US government filings (reuse terms not read) | None | 10 requests a second | Real financial statements for analysis lessons | **Optional** | Developer page read. API not called |
| GDELT | Terms not read directly | None | Rate limited; exact number not published on the page read | News volume by topic | **Optional** | Official blog post on limits read |
| Semantic Scholar API | Non-commercial research and education; attribution needed | Optional | 1 request a second with a key | Citation context | **Optional** | API and licence pages read |
| Bursa Malaysia market data | Information Services Licence Agreement needed | Licence | No free feed found | None. The virtual economy makes its own prices | **Rejected** | Official 2019 guidelines read. A newer version may exist |
| FRED API | Custom terms | Free key | Not needed | Look at charts in the browser only | **Rejected** | Legal page read; the storage clause was also quoted in an independent report |
| Yahoo Finance through yfinance | Apache-2.0 code; Yahoo’s data is separate | None | Undocumented, and breaks without notice | None in the app | **Rejected** | README and PyPI metadata read |

## Rules
- Keep raw files unchanged with URL, retrieval time, licence and checksum.
- Never bypass a login, paywall, rate limit or robots rule.
- Never put personal amounts, names or account details in a query.
- Dataset licences are set one by one. Check each dataset page before first use.
- Research data rules, such as known-from dates, are in `docs/research/DATA_SOURCES.md`.
