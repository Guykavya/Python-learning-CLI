from scipy import stats


def srm_check(n_control, n_treatment, planned_treatment_share=0.5):
    total = n_control + n_treatment
    if n_control < 0 or n_treatment < 0 or total == 0 or not (0 < planned_treatment_share < 1):
        raise ValueError("counts must be non-negative with a positive total, and the share strictly between 0 and 1")
    expected = [total * (1 - planned_treatment_share), total * planned_treatment_share]
    chi2, p = stats.chisquare([n_control, n_treatment], expected)
    return float(chi2), float(p)
