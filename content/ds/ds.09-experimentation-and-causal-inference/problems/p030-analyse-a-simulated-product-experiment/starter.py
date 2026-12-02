import math

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests


def analyse(df, plan):
    return {"trust": {}, "primary": None, "adjusted": None, "guardrail": None, "segments": None, "decision": "INCONCLUSIVE"}
