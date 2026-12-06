def find_largest(numbers):
    """Return the largest integer in a list, or None if the list is empty."""
    # Handle the empty list first
    if len(numbers) == 0:
        return None

    # Start by assuming the first number is the largest
    largest = numbers[0]

    # Check every number in the list
    for number in numbers:
        if number > largest:
            largest = number   # Found a new champion!

    return largest
