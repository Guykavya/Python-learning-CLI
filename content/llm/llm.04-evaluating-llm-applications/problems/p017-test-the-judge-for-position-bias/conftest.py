"""conftest: the chapter's code, copied verbatim: the test bench. You never import this file in solution.py."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import statistics
import time
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np


class SimulatedJudge:
    """accuracy: chance of the right verdict. leniency: extra chance of calling a WRONG answer correct. verbosity_bias: extra chance
    of 'correct' for long answers. position_bias: extra chance of picking the first answer in a pairwise comparison of equals."""

    def __init__(self, accuracy=0.92, leniency=0.0, verbosity_bias=0.0, position_bias=0.0, seed=0):
        self.accuracy, self.leniency, self.verbosity_bias, self.position_bias = accuracy, leniency, verbosity_bias, position_bias
        self.rng = random.Random(seed)

    def grade(self, answer: str, truth: bool) -> str:
        length_push = self.verbosity_bias * min(1.0, len(answer.split()) / 60)
        p_correct = (self.accuracy if truth else (1 - self.accuracy) + self.leniency) + length_push
        verdict = "correct" if self.rng.random() < min(1.0, max(0.0, p_correct)) else "incorrect"
        return json.dumps({"verdict": verdict, "reason": "simulated"})

    def pairwise(self, quality_a: float, quality_b: float) -> str:
        """Which answer is better, 'A' or 'B'? Equal quality exposes position bias."""
        if quality_a != quality_b:
            better = "A" if quality_a > quality_b else "B"
            return better if self.rng.random() < self.accuracy else ("B" if better == "A" else "A")
        return "A" if self.rng.random() < 0.5 + self.position_bias else "B"
