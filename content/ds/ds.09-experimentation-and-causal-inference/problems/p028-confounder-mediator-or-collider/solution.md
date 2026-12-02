## Walk-through

| variable | arrows | classification |
|---|---|---|
| age | age → T, age → Y | confounder: adjust |
| income | income → T, income → Y | confounder: adjust |
| engagement | T → engagement → Y | mediator: do not adjust |
| refund | T → refund ← Y | collider: do not adjust |
| region | region → Y | outcome-only predictor: adjust |
| ad | ad → T | treatment-only cause: no need |

## The lesson

Adjusting for the mediator wipes out the effect (+6 becomes about 0). Adjusting for the collider: among users with the **same** refund value, the treatment and the outcome are related *because* both feed the refund (if a user got a refund although `T` was low, `Y` was probably high), an association manufactured by the adjustment itself. This is also why the rule "adjust only for **pre-treatment** variables" is safe: a variable measured before assignment can be neither a mediator nor a collider of the treatment.
