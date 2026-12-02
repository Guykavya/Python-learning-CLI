import numpy as np


def top_words(pipe, k=6):
    names = pipe[0].get_feature_names_out()
    return {c: list(names[:k]) for c in pipe[-1].classes_}
