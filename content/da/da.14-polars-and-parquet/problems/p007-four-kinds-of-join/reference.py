def join_counts(orders, users):
    counts = {}
    for how in ["inner", "left", "anti", "semi"]:
        counts[how] = int(orders.join(users, on="user_id", how=how).height)
    return counts
