import torch


def last_states(outputs, lengths):
    """outputs: (B, T, H) from a batch-first RNN on right-padded input; lengths: (B,) true lengths.
    Returns (B, H): for each sequence the output at its last real step, lengths[b] - 1."""
    idx = torch.as_tensor(lengths, device=outputs.device).long() - 1
    return outputs[torch.arange(outputs.shape[0]), idx]
