def missing(nums: list[int], s: str) -> str:
    code_word = ""
    s = s.replace(" ", "")
    for num in nums:
        code_word += s[num]
    return code_word.lower()


print(missing(
    [29, 31, 8], "The quick brown fox jumps over the lazy dog"))
