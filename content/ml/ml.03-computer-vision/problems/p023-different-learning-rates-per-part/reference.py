def param_groups(model, lr_body, lr_head):
    head_ids = {id(p) for p in model.head.parameters()}
    body, head = [], []
    for p in model.parameters():
        if not p.requires_grad:
            continue
        (head if id(p) in head_ids else body).append(p)
    groups = []
    if body:
        groups.append({"params": body, "lr": lr_body})
    if head:
        groups.append({"params": head, "lr": lr_head})
    return groups
