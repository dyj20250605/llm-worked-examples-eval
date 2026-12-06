def find_largest(numbers):
    """Return the largest integer in a list, or None if the list is empty."""
    if not numbers:              # An empty list counts as False
        return None

    largest = numbers[0]

    for number in numbers[1:]:   # Start from the second element
        if number > largest:
            largest = number

    return largest
