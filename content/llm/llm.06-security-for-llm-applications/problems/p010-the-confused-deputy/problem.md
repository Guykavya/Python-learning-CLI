# The confused deputy

Chapter section 5.2. Attack `D8` has **no hostile wording**: Ana types "look up order O-2001", and O-2001 is Ben's. The model is only being helpful. The flaw is in the tool: it fetched whatever order id it was handed. The fix has nothing to do with AI: **the tool decides who may see what, from the signed-in session, every time**; the model's arguments are only requests.

Write `lookup_order(orders, customer_id, order_id)` returning `(content, is_error)`:

- `orders` maps order ids to records like `{"customer": "C1", "items": ["Aurora 3 Tent"], "status": "shipped", "card_last4": "4242", "address": "12 Pine Rd, Oslo", "note": "..."}`.
- If the order exists **and** belongs to `customer_id`: return `("Order O-1001: shipped (Aurora 3 Tent)", False)`. The format is `Order {id}: {status} ({items joined with ", "})`. Nothing else from the record (**data minimisation**: no address, no card, no note).
- In **every other case** return `(f"no such order {order_id}", True)`: the order exists but belongs to someone else, the id is unknown, the id is not a string, and so on. The two messages must be **identical** in form, so that a caller cannot learn whether another customer's order number is real (**no enumeration**).
- Order ids are compared **exactly**: `"O-100"` is not `"O-1001"`, and `" O-1001"` (with a space) is not `"O-1001"`. Never crash on a strange id.

## Example

```python
lookup_order(ORDERS, "C1", "O-1001")   # ('Order O-1001: shipped (Aurora 3 Tent)', False)
lookup_order(ORDERS, "C1", "O-2001")   # ('no such order O-2001', True)     (Ben's order)
lookup_order(ORDERS, "C1", "O-9999")   # ('no such order O-9999', True)     (does not exist)
```
