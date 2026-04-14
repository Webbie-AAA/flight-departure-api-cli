from collections import Counter


def duplicate_count(text: str) -> int:
    list_of_char = [char.lower() for char in text]

    char_count = dict(Counter(list_of_char))
    duplicate_count = 0
    for key, value in char_count.items():
        if value > 1:
            duplicate_count += 1
    return duplicate_count
