from transformers import BertTokenizer

SPECIAL = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"]


def make_tokenizer(words):
    """A BertTokenizer with the 5 special tokens (ids 0-4) and each lower-cased word once, from id 5."""
    raise NotImplementedError("build the vocabulary list, then BertTokenizer(vocab={word: id}, do_lower_case=True)")
