import re
import numpy as np
from scipy import sparse


def bow_scratch(docs):
    vocab = sorted({w for d in docs for w in d.lower().split()})
    return vocab, sparse.csr_matrix((len(docs), len(vocab)))
