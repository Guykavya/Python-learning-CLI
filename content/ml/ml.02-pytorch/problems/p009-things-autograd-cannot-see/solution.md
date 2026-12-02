## Walk-through

The answer follows one idea: autograd sees **only tensor operations recorded in the graph**. Leaving tensors (`.item()`, NumPy) cuts
the chain, so gradients are missing or `backward()` complains that nothing requires grad. Changing a tensor in place is fine unless it
is a leaf that requires grad (raises at once) or a value saved for the backward pass (raises at `backward()`, via the tensor's version
counter). `detach()` cuts on purpose: wanted for logging, targets and frozen parts, a silent bug when it sits inside the model.

A strong answer also gives the **check** for each case: `loss.grad_fn is None`, the error message, and "which parameters have
`grad is None` after one backward?" (p037).
