def total(numbers):
    """Return the sum of a list of numbers without using sum().
    Returns 0 for an empty list.
    """
    running_total = 0
    for number in numbers:
        running_total = running_total + number
    return running_total
