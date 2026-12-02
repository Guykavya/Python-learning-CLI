def param_groups(model, lr_body, lr_head):
    """[{'params': body list, 'lr': lr_body}, {'params': head list, 'lr': lr_head}], trainable parameters only."""
    return [{"params": list(model.parameters()), "lr": lr_body}]          # TODO: split body and head, skip frozen ones
