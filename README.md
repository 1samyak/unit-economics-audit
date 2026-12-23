# Unit economics audit

Customer acquisition spend often cannot be attributed to a cohort to the last rupee. Instead of forcing a single CAC estimate, compare a plausible spend range with contribution actually earned by the cohort over the observation period.

```sh
python unit_economics_audit.py example.json
```

The [synthetic January cohort](example.json) begins with 100 acquired customers, observed acquisition spend of 3,000–5,000 and three months of results. By month three retention is 40%, cumulative contribution per acquired customer is 47, and CAC is 30–50. The lower spend bound first pays back in month two; the upper bound has not paid back (`null`).

## Shape the input

For each unique cohort, enter acquired count, low/high acquisition spend, then consecutive monthly active counts, revenue and variable cost totals. Active counts must be nonincreasing whole counts within the original cohort. Zero active customers must not produce positive revenue.

Results capture first observed contribution crossing each spend bound; later negative contribution can reverse it. The churn-only model does not handle reactivation, fixed overhead, lifetime-value extrapolation, or future retention. Keep all figures in one currency and scale and record refunds as reductions in revenue. Do not read the synthetic result as a recommended CAC target.

Python 3.10+ (no dependencies), decimal-string JSON. Run `python -m unittest -v`. MIT.
