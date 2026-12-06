def count_greater_than_10(numbers):
    """Return how many numbers in the list are greater than 10."""
    count = 0                  # start with nothing counted

    for number in numbers:     # look at each number in turn
        if number > 10:        # check the condition
            count += 1         # found one, so increase the count

    return count               # report the final total
