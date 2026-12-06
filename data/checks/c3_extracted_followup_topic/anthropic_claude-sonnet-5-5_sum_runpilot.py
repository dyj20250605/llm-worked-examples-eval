def total(numbers):
    """Return the sum of a list of numbers without using sum()."""
    running_total = 0
    for number in numbers:
        running_total += number   # shorthand for running_total = running_total + number
    return running_total
