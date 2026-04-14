def reverse_words(text: str) -> str:
    list_of_words = text.split(" ")
    reversed_text = ""
    for word in list_of_words:
        reversed_text += word[::-1] + " "
    return reversed_text.strip()
