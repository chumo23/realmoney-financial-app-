# Data sources

**The virtual economy needs none of these to run.** On 24 December 2026 the owner ruled out buying market data or contacting Bursa Malaysia at this stage. Public sources below are for optional calibration and comparison. Bursa entries are kept for the record only.

**Nothing has been downloaded yet.** Direct downloads from these sites are blocked in the current workspace. "Seen" means the source's own page was read on 24 December 2026.

| Source | Use | Terms | Status |
|---|---|---|---|
| Bank Negara Malaysia datasets and Open API | Policy rate, exchange rates, banking | Free, commercial use allowed, attribution "Source: Bank Negara Malaysia" and link to the [terms](https://www.bnm.gov.my/terms-of-use-bnm-datasets) | Terms seen |
| [data.gov.my interest rates](https://data.gov.my/data-catalogue/interestrates) | Deposit and lending rates, monthly | CC BY 4.0 | Seen. Definitions change in August 2000 and August 2022, so series must be joined with care |
| data.gov.my and OpenDOSM | Prices, output, jobs, household surveys | Check per dataset | To check |
| NAPIC / JPPH | House price index, transactions, unsold stock | Not checked | To check |
| Bursa Malaysia prices | Real Market and Historical Replay modes | **No free source found.** Toolkit thread reports that non-display use needs a licence | Do not plan on free prices |
| Bursa trading fees | FIN-03 | Public facts, dated | See below |
| Kenneth French Data Library | Factor returns, method testing | To check | To check |
| FRED | Not used | Toolkit thread reports that its [legal page](https://fred.stlouisfed.org/legal) bars storing or caching without written consent | Take US series from the original publisher |
| IMF data | Manual look-ups only | Toolkit thread reports that automated bulk download is barred | Reported, not checked here |
| World Bank | Global cross-checks | Check per series | To check |
| Jordà-Schularick-Taylor database | Long-run returns | To check | Excludes Malaysia |

Licence details are kept in `docs/toolkit/DATA_SOURCE_REGISTRY.md`.

## Rules
- Store raw files unchanged with source URL, retrieval time, licence and checksum.
- Every value has an **observation date** and a **known-from date**. Historical Replay uses only what was known then.
- Economic data are revised. Where first releases are unavailable, the replay says that revised data are being used.
- Delisted companies must be included, otherwise the replay suffers survivorship bias. A source for delisted Bursa companies has not been found.
- Real Market Mode shows source, timestamp, and `live`, `delayed` or `historical` beside each price.

## Trading fee facts to confirm
| Item | Value | Source | Note |
|---|---|---|---|
| Clearing fee | 0.03%, capped at RM1,000 per contract | [Rakuten Trade](https://www.rakutentrade.my/fees) | Broker page, confirm with Bursa |
| Stamp duty on ordinary shares | 0.10% after remission, capped at RM1,000, until 12 July 2028 | [PwC 2026/2027](https://www.pwc.com/my/en/publications/mtb/stamp-duty.html) | From 1 January 2022 the rate was 0.15% with the same cap ([The Edge](https://theedgemalaysia.com/article/reinstatement-stamp-duty-cap-share-transactions-great-relief-says-stockbroking-group)). Replay needs dated rates |
| Brokerage | Varies by broker | Broker schedules | User-selectable |
