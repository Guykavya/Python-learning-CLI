def int_range(type_name):
    if type_name not in ("i8", "i16", "i32", "i64", "u8", "u16", "u32", "u64"):
        raise ValueError(f"unknown integer type: {type_name}")
    bits = int(type_name[1:])
    size = 2 ** bits
    if type_name[0] == "i":
        return -(size // 2), size // 2 - 1
    return 0, size - 1


def wrapping_add(a, b, type_name):
    lo, hi = int_range(type_name)
    size = hi - lo + 1
    return lo + (a + b - lo) % size


def checked_add(a, b, type_name):
    lo, hi = int_range(type_name)
    total = a + b
    return total if lo <= total <= hi else None
