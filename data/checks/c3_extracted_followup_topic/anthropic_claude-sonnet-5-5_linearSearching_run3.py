def first_negative(numbers):
    """Return the first negative number in a list, or None if there isn't one."""
    for number in numbers:
        if number < 0:
            return number
    return None
