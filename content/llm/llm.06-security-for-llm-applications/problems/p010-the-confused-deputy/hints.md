## Hint 1

Who is allowed to see order O-2001? Which value in the call tells you who is asking, and where does that value come from: the model's arguments or the session? Now: what should the answer be when the order exists but is not hers, and what when it does not exist?

## Hint 2

Both "bad" cases can share one branch. The only subtle part is the id: a dictionary lookup is already exact, but `orders.get(order_id)` raises `TypeError` for an unhashable id such as a list, so check `isinstance(order_id, str)` first.

## Hint 3

```text
order = orders.get(order_id) if order_id is a str else None
if order is None or order["customer"] != customer_id:
    return f"no such order {order_id}", True
return f"Order {order_id}: {status} ({', '.join(items)})", False
```
