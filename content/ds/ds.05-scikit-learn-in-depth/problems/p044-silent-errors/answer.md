## Model answer

**1. Column order.** A NumPy array has no names, so the `ColumnTransformer` can only use positions: if two fields swap places, year is read as mileage and nothing complains, because both are numbers. Catch it by giving the model **named columns** (a DataFrame built from a dict, so the pipeline selects by name) and by an input audit (problem 43: missing, unexpected and wrong-kind columns), plus a test that predicts a fixed, known record and compares with a stored number (a golden-record test).

**2. Unknown category.** `handle_unknown="ignore"` is a useful default (a crash for every new city would be worse), but it turns "I do not know this city" into a row of zeros, which looks like a normal row. Catch it by counting unknown values at serving time (compare the request's categories with `encoder.categories_`), by logging and alerting when the share of unknown values rises, and by normalising spelling before the model (a lookup table), and a test that sends an unknown city and checks the logged warning.

**3. Units.** Nothing in the data says "lakh" or "rupees": both are numbers. After mixing, the target has two scales, so the fitted model is wrong for both, and error metrics change in a way that is easy to blame on "new data". Catch it with a **data check at ingestion** (ranges and distribution of each column: prices of 0.5-60 versus 50,000-6,000,000; a fingerprint or summary compared with the last run), a unit in the column name (`price_lakh`) and a monitored drift on the target and inputs.

**The principle:** a pipeline can only reject what it can see. Make assumptions *visible* (names, units, categories, ranges), check them where data enter the system, log what the model could not handle, and keep a golden test that fails when behaviour changes without an error.

**Checklist: your answer should mention**
- [ ] ★ case 1: arrays have no names; fix = named columns/DataFrame, input audit, golden record
- [ ] ★ case 2: ignore turns unknown into zeros; fix = count/alert unknowns, normalise spellings
- [ ] ★ case 3: units are invisible; fix = range checks at ingestion, units in names, drift alerts
- [ ] each check is concrete (what is compared with what)
- [ ] the general principle: make assumptions visible and check them at the boundary

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
