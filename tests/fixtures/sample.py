def add(a: int, b: int) -> int:
    """Return the sum of two integers."""
    total = a + b
    return total


def find_max(values: list[int]) -> int:
    if not values:
        raise ValueError("empty list")
    best = values[0]
    for v in values[1:]:
        if v > best:
            best = v
    return best
