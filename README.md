# Marketing Uplift & Campaign Targeting

Target a fixed-volume email campaign for incremental site visits rather than for response propensity.

**Status:** Reproducible portfolio demonstration with measured benchmark results; not a production system.

## What the evaluation showed

The T-learner did not improve on the simple rankings across budgets. At 20% capacity its estimated gain over random sending was **0.64 visits per 1,000 eligible** (approximate 95% interval −4.63 to +5.92). The response model scored higher, but budget comparisons are exploratory and do not adjust for multiple looks at policy performance.


[Verified evaluation output](outputs/report.json) · [Interactive decision dashboard](site/index.html)

At an agreed capacity, compare the interval against zero and weigh incremental visit value against send and opt-out costs. Do not deploy a learned targeting policy when the interval cannot rule out no improvement.

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python uplift.py
python -m pytest -q
python refresh_dashboard.py
python -m http.server 8000 --directory site
```

Open http://localhost:8000. The first pipeline run downloads original data to an ignored local cache. Set `PORTFOLIO_DATA_DIR` to reuse a local source cache. The output records the archive hash and ingestion URL; data files and customer identifiers are not published. To deploy the report container, run `docker build -t ds-09 .` and `docker run --rm -p 127.0.0.1:8000:8000 ds-09`.

## Source and benchmark

- [Original data publisher and terms](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html). Data are independently governed by the publisher's terms; no raw source data are redistributed here.
- Compare a boosted T-learner with an ordinary response model and a random ranking. The evaluation uses an untouched 35% randomized holdout restricted to men's campaign vs no email; randomization supports conditional propensity 0.5. Report inverse-propensity weighted incremental visits, Qini area and approximate paired normal uncertainty versus an independent random send of equal capacity.

## Limits and monitoring

The primary outcome is site visit over two weeks, not purchase, margin or retention. Conditional treatment effects are averages for profiles, not certain individual counterfactuals. One historical intervention is not external validation.

- preserve randomized holdout; track assignment compliance, contact caps and offer costs
- monitor calibration by randomized arm and policy value with clustered uncertainty for any repeat exposures
