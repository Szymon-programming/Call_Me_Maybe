import numpy as np
from typing import Callable


class TokenException(Exception):
    """Error raised when there is no possible token.

    The message is written for the user
    and is printed as it is.
    """


def build_start_masks(texts: list[str | None],
                      condition: Callable[[str],
                                          bool]) -> np.ndarray:
    bool_table = [False] * len(texts)
    for token_id, text in enumerate(texts):
        if text is None:
            continue
        if condition(text):
            bool_table[token_id] = True
    return np.array(bool_table)


def choose_best_token(logits: list[float], mask: np.ndarray) -> int:
    if not mask.any():
        raise TokenException("No allowed token!")
    logits_table = np.array(logits, float)
    bool_table = [False] * len(logits)
    bool_table[:len(mask)] = mask[:len(mask)]
    allowed = np.where(bool_table, logits_table, -np.inf)
    return int(np.argmax(allowed))


def find_tokens_by_prefix(text: str, dictionary:
                          dict[str, int]) -> list[int]:
    tokens_list: list[int] = []
    for i in range(1, len(text) + 1):
        text_slice = text[:i]
        if text_slice in dictionary:
            tokens_list.append(dictionary[text_slice])
    return tokens_list


def allowed_name_tokens(typed: str, functions_names: list[str],
                           dictionary: dict[str, int]) -> set[int]:
    names_list = [x for x in functions_names if x.startswith(typed)]
    if not names_list:
        raise TokenException("No function name starting with "
                             f"prefix: {typed}")
    id_set: set[int] = set()
    for name in names_list:
        tokens = find_tokens_by_prefix(name[len(typed):], dictionary)
        id_set.update(tokens)
    return id_set
