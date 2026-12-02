## Approach

One condition covers both bad cases, which is the whole point: when the reply for "exists but not yours" is **byte-for-byte the same shape** as the reply for "does not exist", the caller (and an attacker steering the model) learns nothing about which order numbers are real. The success branch builds the text from only two fields, so address, card and the free-text note never enter the model's context.

## Code

```python
def lookup_order(orders, customer_id, order_id):
    order = orders.get(order_id) if isinstance(order_id, str) else None
    if order is None or order["customer"] != customer_id:
        return f"no such order {order_id}", True
    return f"Order {order_id}: {order['status']} ({', '.join(order['items'])})", False
```

## Cost

`O(1)` for the lookup, `O(items)` for the text.

## Another way

Log the refused attempts on the **server** side (customer id, requested id) while the model gets only the neutral message: a spike of refused lookups is a good alarm for an attack in progress. Also return structured fields (a dictionary) instead of a sentence, so that there is even less free text for an attacker to use.
