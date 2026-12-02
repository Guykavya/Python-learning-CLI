# Stable canary buckets

Chapter section 4.3. A **canary** sends a small share of customers to the new model. The split must be **sticky** (the same customer
always gets the same model), **reproducible** (any machine, any day, any Python process computes the same answer) and **extendable**
(going from 5% to 25% keeps the customers who were already in). Write `bucket(customer_id, salt="churn-canary-1")`:

- build the text `f"{salt}:{customer_id}"`, encode it as UTF-8, compute its **SHA-256**, take the **first 8 hexadecimal characters**,
  read them as a base-16 integer and return it **modulo 100**: a number from 0 to 99;
- do **not** use Python's built-in `hash()`: for strings it changes from one Python process to the next (`PYTHONHASHSEED`), so a
  customer would change model at every restart.

A customer is in a canary of `p` percent when `bucket(customer_id) < p`.

The tests check the first values of the chapter, the 10% share over 10,000 ids, that a new salt reshuffles, that raising the canary keeps
the old members, and that **two child Python processes started with different `PYTHONHASHSEED` values give the same buckets** (they
import your `solution.py`).

## Example

```python
>>> [(i, bucket(i)) for i in range(5)]
[(0, 81), (1, 21), (2, 93), (3, 0), (4, 53)]
>>> bucket(3, salt="churn-canary-2")
25
```
