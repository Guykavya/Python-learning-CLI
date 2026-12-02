## Approach

A fair assignment gives each user an independent coin flip, so the arm sizes follow a binomial distribution; the chi-square test measures how far the observed counts are from the planned ones in units of that noise.

## Code

```python
from scipy import stats


def srm_check(n_control, n_treatment, planned_treatment_share=0.5):
    total = n_control + n_treatment
    if n_control < 0 or n_treatment < 0 or total == 0 or not (0 < planned_treatment_share < 1):
        raise ValueError("counts must be non-negative with a positive total, and the share strictly between 0 and 1")
    expected = [total * (1 - planned_treatment_share), total * planned_treatment_share]
    chi2, p = stats.chisquare([n_control, n_treatment], expected)
    return float(chi2), float(p)
```

## Cost

`O(1)`.

## Another way

Common causes of an SRM: a redirect in the treatment loses users; a bot filter applied to one arm only; the treatment crashes on some devices so those users are never logged; assignment done after some exposure; a caching layer serving one version to many. The chapter's simulation: a crash losing 25% of the slow-phone users in the treatment arm gives SRM p = 3e-50 and a highly significant **fake** lift of +0.5 points when the true effect is exactly 0. **Treat an SRM as a bug to fix, not a result to adjust for.**
