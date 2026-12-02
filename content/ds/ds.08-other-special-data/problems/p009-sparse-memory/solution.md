## Walk-through

The numbers: `4 × 10^10` bytes dense; `6 × 10^6 × (8 + 4) + 100,001 × 4 ≈ 72.4 × 10^6` bytes sparse; ratio ≈ 552. A good answer also states the rule behind the numbers: sparse storage costs `O(nnz)`, dense `O(rows × columns)`, and the choice of operations decides whether you keep the saving.
