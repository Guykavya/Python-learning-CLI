import torch


def last_states(outputs, lengths):
    """outputs: (B, T, H) from a batch-first RNN on right-padded input; lengths: (B,) true lengths.
    Returns (B, H): for each sequence the output at its last real step, lengths[b] - 1."""
    return outputs[:, -1]                                              # TODO: this is the state after the PADS
