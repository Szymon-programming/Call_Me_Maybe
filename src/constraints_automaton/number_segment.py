from .token_masks import find_tokens_by_prefix


def check_state(state: str, char: str) -> str | None:
    numbers = "0123456789"
    if len(state) == 0:
        if char in numbers or char == "-":
            return char
        return None
    if state == "-":
        if char in numbers:
            return char
        return None
    if state == "0" or state == "-0":
        if char == ".":
            return char
        return None
    if state[0] == "-":
        state_to_check = state[1:]
    else:
        state_to_check = state
    if state_to_check.isdigit():
        if char in numbers or char == ".":
            return char
        return None
    if "." in state:
        if char in numbers:
            return char
    return None


def is_valid_number_token(text: str, typed: str) -> bool:
    for i, sign in enumerate(text):
        if check_state(typed + text[:i], sign) is None:
            return False
    return True


def is_number_complete(text: str) -> bool:
    return len(text) > 0 and text[-1].isdigit()


def allowed_number_tokens(typed: str, next_literal: str,
                          dictionary: dict[str, int],
                          candidates: list[str],
                          max_number_len: int = 20) -> set[int]:
    result: set[int] = set()
    if len(typed) >= max_number_len:
        if is_number_complete(typed):
            return set(find_tokens_by_prefix(next_literal, dictionary))
        for text in candidates:
            if len(text) == 1 and text.isdigit():
                result.add(dictionary[text])
        return result
    for x in candidates:
        if is_valid_number_token(x, typed) is True:
            result.add(dictionary[x])
    if is_number_complete(typed):
        result.update(find_tokens_by_prefix(next_literal, dictionary))
    return result
