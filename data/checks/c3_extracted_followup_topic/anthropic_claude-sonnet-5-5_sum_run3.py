def total(numbers):
    running_total = 0
    for number in numbers:
        running_total = running_total + number
    return running_total


# Test cases
print(total([1, 2, 3]))        # Expected: 6
print(total([10, -4, 5]))      # Expected: 11
print(total([2.5, 2.5]))       # Expected: 5.0
print(total([]))               # Expected: 0
print(total([7]))              # Expected: 7
print(total([-1, -2, -3]))     # Expected: -6
