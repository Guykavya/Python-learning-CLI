## Hint 1

The checks are made **in order** and the first true one decides. First list `children("T")` = `{engagement, refund}`, `children("Y")` = `{refund}`, `parents("T")` = `{age, income, ad}` and `parents("Y")` = `{age, income, engagement, region}`.

## Hint 2

`engagement` is a child of `T` but not of `Y` (so not a collider), and it has an arrow into `Y`: mediator. `refund` is a child of both: collider. `region` is only a parent of `Y`.
