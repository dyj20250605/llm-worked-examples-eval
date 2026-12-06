def first_negative(numbers):
    return next((n for n in numbers if n < 0), None)
