def lookup_order(orders, customer_id, order_id):
    # TODO: only the owner gets the order, and only status and items; every other case is the same "no such order" error
    order = orders.get(order_id)
    return f"Order {order_id}: {order['status']}", False
