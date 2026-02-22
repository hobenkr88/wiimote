import string

def int2str(input_int, base, spacing=0):
    characters = string.digits + string.ascii_lowercase

    digits = []

    remaining_value = input_int
    #print(remaining_value)
    while remaining_value:
        if remaining_value < 1.0:
            break
        digits.append(characters[int(remaining_value % base)])
        remaining_value /= base

    #print(digits)
    digits.reverse()
    digits = [str(digit) for digit in digits]
    digit_string = "".join(digits)

    return digit_string
