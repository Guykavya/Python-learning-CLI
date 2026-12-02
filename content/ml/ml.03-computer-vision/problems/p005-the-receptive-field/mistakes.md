- **Multiplying `jump` before updating `rf`.** A stride-2 first layer then counts as if it were already spaced: `[(3, 2), (3, 2), (3, 1)]`
  gives 21 instead of 15.
- **Adding `k` instead of `k - 1`.** Every layer then adds one pixel too many.
- **Ignoring dilation** (`k` instead of `d·(k - 1) + 1`): `[(3, 1, 2)]` gives 3 instead of 5.
- **Treating pooling as "no change".** A `2x2` stride-2 pool widens the field by `jump` and doubles the jump.
