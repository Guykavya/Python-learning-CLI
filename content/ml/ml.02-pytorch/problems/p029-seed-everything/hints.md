## Hint 1

Name the three random number generators a PyTorch script typically uses. Which one decides the initial weights, which one does
`np.random.rand()` use, and which one does `random.shuffle` use?

## Hint 2

Each has its own seeding call: `random.seed`, `np.random.seed`, `torch.manual_seed` (which also seeds every GPU).

## Hint 3

```text
random.seed(seed)
np.random.seed(seed)
torch.manual_seed(seed)
```
