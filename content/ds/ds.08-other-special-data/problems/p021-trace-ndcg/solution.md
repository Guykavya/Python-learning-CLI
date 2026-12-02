## Walk-through

`DCG = 1/1 + 1/2 = 1.5`; ideal `1 + 1/1.585 = 1.631`; `NDCG = 1.5 / 1.631 = 0.920`; precision `0.4`.

## The lesson

NDCG compares the list with the **best possible** ordering of the same items: 1.0 would mean both hits at positions 1 and 2. At positions 4 and 5 the DCG would be `1/log2(5) + 1/log2(6) = 0.431 + 0.387 = 0.818` and the NDCG `0.501`, with the same precision of 0.4: precision does not see the order, NDCG does.
