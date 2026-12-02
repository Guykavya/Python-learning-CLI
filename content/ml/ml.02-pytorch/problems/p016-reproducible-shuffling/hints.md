## Hint 1

Where does a shuffling `DataLoader` get its random numbers when you give it nothing? What happens to the order when some other code
draws random numbers between two runs?

## Hint 2

`DataLoader` takes a `generator=` argument. Make `g = torch.Generator().manual_seed(seed)` and pass it together with `shuffle=True`,
`batch_size=batch` and `drop_last=drop_last`. Create the generator **once**, so the loader keeps drawing new orders from it.

## Hint 3

```text
g = Generator seeded with seed
return DataLoader(ds, batch_size=batch, shuffle=True, generator=g, drop_last=drop_last)
```
