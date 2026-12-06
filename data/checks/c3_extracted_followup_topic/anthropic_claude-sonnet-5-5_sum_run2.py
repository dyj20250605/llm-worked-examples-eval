def total(numbers):
    """Return the sum of a list of numbers without using sum().
    Returns 0 if the list is empty.
    """
    running_total = 0
    for number in numbers:
        running_total += number
    return running_total


# Tests
assert total([3, 5, 2]) == 10
assert total([]) == 0
assert total([7]) == 7
assert total([-4, 4]) == 0
assert total([1.5, 2.5, 3.0]) == 7.0
print("All tests passed!")
