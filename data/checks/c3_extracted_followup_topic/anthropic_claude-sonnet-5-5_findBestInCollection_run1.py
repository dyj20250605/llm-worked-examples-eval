def find_largest(numbers):
    """Return the largest integer in a list, or None if the list is empty."""
    # Handle the special case first
    if len(numbers) == 0:
        return None

    # Start by assuming the first number is the largest
    largest = numbers[0]

    # Compare every number against our current champion
    for number in numbers:
        if number > largest:
            largest = number

    return largest
