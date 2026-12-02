import random

import numpy as np
import pytest
import torch

from solution import run_experiment

FILLER = ["the", "a", "movie", "film", "story", "plot", "was", "is", "really", "quite", "and", "this", "it", "acting"]
POS = ["good", "great", "fun", "lovely", "superb"]
NEG = ["bad", "awful", "dull", "boring", "poor"]
VOCAB = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"] + FILLER + POS + NEG
WORD_ID = {w: i for i, w in enumerate(VOCAB)}
PAD_ID = 0


def make_texts(n, seed):
    """n reviews: 3-6 filler words with exactly one positive or negative word inserted. Label 1 = positive."""
    rng = random.Random(seed)
    texts, labels = [], []
    for _ in range(n):
        label = rng.randrange(2)
        words = [rng.choice(FILLER) for _ in range(rng.randint(3, 6))]
        words.insert(rng.randint(0, len(words)), rng.choice(POS if label else NEG))
        texts.append(" ".join(words))
        labels.append(label)
    return texts, labels


def encode_texts(texts):
    """[CLS] word ids [SEP], no padding (a word-level stand-in for the tokeniser)."""
    return [[2] + [WORD_ID.get(w, 1) for w in t.split()] + [3] for t in texts]


KEYS = {"n_test", "majority", "base", "probe", "finetuned", "diff_vs_probe", "ci_vs_probe", "diff_vs_base", "ci_vs_base"}


@pytest.fixture(scope="module")
def run():
    torch.set_num_threads(1)
    tr, tr_y = make_texts(200, seed=0)
    te, te_y = make_texts(200, seed=100)
    report = run_experiment(encode_texts(tr), tr_y, encode_texts(te), te_y, len(VOCAB), PAD_ID, seed=0)
    return report, tr_y, te_y


def test_keys_and_types(run):
    report, _, te_y = run
    assert set(report) >= KEYS, f"missing keys: {sorted(KEYS - set(report))}"
    assert report["n_test"] == len(te_y) and type(report["n_test"]) is int, "n_test is the number of held-out reviews."
    for k in ("majority", "base", "probe", "finetuned"):
        assert type(report[k]) is float and 0.0 <= report[k] <= 1.0, f"{k} must be an accuracy, a Python float in [0, 1]."
        assert abs(report[k] * len(te_y) - round(report[k] * len(te_y))) < 1e-9, (
            f"{k} = {report[k]} is not a count over the {len(te_y)} held-out reviews: compute every accuracy on the test split.")


def test_majority_from_training_labels(run):
    report, tr_y, te_y = run
    values, counts = np.unique(tr_y, return_counts=True)
    label = values[np.argmax(counts)]
    assert abs(report["majority"] - float(np.mean(np.asarray(te_y) == label))) < 1e-12, (
        "majority = accuracy on the TEST labels of the most common TRAINING label.")


def test_finetuned_beats_majority_and_base(run):
    report, _, _ = run
    assert report["finetuned"] >= report["majority"] + 0.3, (
        f"fine-tuned {report['finetuned']:.3f} vs majority {report['majority']:.3f} (the reference reaches 1.000): check the training "
        "loop (mask, shuffle, schedule, labels in batch order).")
    lo, hi = report["ci_vs_base"]
    assert lo > 0, f"the interval against the base model ({lo:.3f}, {hi:.3f}) should exclude 0 on this set."


def test_differences_and_intervals_are_consistent(run):
    report, _, _ = run
    for other in ("probe", "base"):
        diff, (lo, hi) = report["diff_vs_" + other], report["ci_vs_" + other]
        assert abs(diff - (report["finetuned"] - report[other])) < 1e-9, f"diff_vs_{other} must be finetuned - {other}."
        assert lo <= diff + 1e-12 and diff <= hi + 1e-12, f"the interval ({lo:.3f}, {hi:.3f}) must contain diff_vs_{other} = {diff:.3f}."
