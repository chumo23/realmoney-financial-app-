# Research policy

**Status:** in force from 24 December 2026. **Applies to:** every financial, economic, business, housing or behavioural mechanism in CapitalWorld.

## Objective
> CapitalWorld's simulation is an independent artificial economy governed by research-backed real-world economic principles, not a replica or forecasting system of the actual stock market.

Real data are optional and serve only calibration and comparison. Nothing in the core may depend on them.

## Principle
No mechanism enters the engine unless it rests on published research, an established model, empirical evidence or an authoritative institutional method. Scientific reliability outranks visual appeal and entertainment. The engine is not a forecasting product.

## Evidence labels
Every equation, parameter and output carries one label.

| Label | Meaning |
|---|---|
| `PUBLISHED` | The equation or value appears in a cited source that we have read |
| `ADAPTED` | A stated modification of a published equation, or a value transferred to a different country, period or frequency |
| `ACCOUNTING` | An identity that is true by construction |
| `GAMEPLAY` | A fictional rule. It may never be described as economics |
| `UNVALIDATED` | Reliable evidence not found, or tests not yet passed |
| `UNCALIBRATED` | The mechanism has a source, but its parameter values are hypothetical. The value, its reason and a tested range are recorded |

## Reference verification levels
Citation counts, prestige and dates are not evidence of reliability.

| Level | Meaning | May support |
|---|---|---|
| `T` | Text of the paper, or a substantial extract, read | Equations and parameters |
| `A` | Abstract or official record page read | Statements about the headline finding only |
| `B` | Bibliographic record seen in a search result only | A reading list, nothing else |
| `U` | Known to exist but not looked up yet | Nothing |

A model cannot leave `PROPOSED` until its equation source is at level `T` and its DOI has been matched against Crossref or OpenAlex, including a check for retractions and corrections. Garbled extracts are checked against the PDF by eye.

## Gate for any new mechanism
1. Look in `MODEL_REGISTRY.md` first. 2. Review literature. 3. Compare at least two models and one naive benchmark. 4. Record assumptions, evidence and limits. 5. Write the specification. 6. Get the owner's approval. 7. Calibrate where suitable public data exist, otherwise label `UNCALIBRATED`. 8. Validate behaviour, including switching the mechanism off. 9. Implement. 10. Record the version.

## Model status
`CANDIDATE` → `PROPOSED` → `APPROVED` → `CALIBRATED` → `VALIDATED` → `RELEASED`. Also `BENCHMARK` (comparison only), `REJECTED` and `UNVALIDATED`. Only the owner moves a model to `APPROVED`. A failed validation test is published in `VALIDATION_REPORT.md` and is never tuned away without a new version number.

## Validation tests are fixed before results are seen
Pass criteria are written in `VALIDATION_REPORT.md` before the test runs. Changing a criterion afterwards needs a dated note with the reason.

## AI assistant
The assistant may explain, summarise, compare and teach. It may not produce a market outcome, price, return or economic update. Every number it quotes must come from the engine, a dataset or a cited source, and must be described as an observed fact, a model estimate, a hypothetical scenario or an uncertain prediction. Success in simulation is never presented as evidence about real markets.

## Prohibited
Invented papers, authors, DOIs, datasets or equations. Percentages chosen to make the game exciting. Overwriting observed prices with model output. Claiming reliability because a chart looks realistic.
