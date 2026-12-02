def lookup_order(orders, customer_id, order_id):
    order = orders.get(order_id) if isinstance(order_id, str) else None
    if order is None or order["customer"] != customer_id:
        return f"no such order {order_id}", True            # the same answer for 'not yours' and 'not found'
    return f"Order {order_id}: {order['status']} ({', '.join(order['items'])})", False
