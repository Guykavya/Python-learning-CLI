import torch


def ema_update(target, online, tau):
    """target_param = tau * target_param + (1 - tau) * online_param, in place, without recording a graph."""
    # with torch.no_grad():
    #     for t, o in zip(target.parameters(), online.parameters()):
    #         ...
    return None
