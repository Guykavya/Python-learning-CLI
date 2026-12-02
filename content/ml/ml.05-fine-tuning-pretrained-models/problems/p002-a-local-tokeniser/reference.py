from transformers import BertTokenizer

SPECIAL = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"]


def make_tokenizer(words):
    """A BertTokenizer with the 5 special tokens (ids 0-4) and each lower-cased word once, from id 5."""
    vocab = list(SPECIAL)
    for w in words:
        w = w.lower()
        if w not in vocab:
            vocab.append(w)
    return BertTokenizer(vocab={w: i for i, w in enumerate(vocab)}, do_lower_case=True)
