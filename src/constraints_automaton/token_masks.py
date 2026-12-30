from typing import Callable
import numpy as np
from .errors import TokenException


def build_mask(texts: list[str | None],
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
    numbers = np.where(bool_table, logits_table, -np.inf)
    return int(np.argmax(numbers))


def find_tokens_by_prefix(text: str, dictionary:
                          dict[str, int]) -> list[int]:
    tokens_list: list[int] = []
    for i in range(1, len(text) + 1):
        text_slice = text[:i]
        if text_slice in dictionary:
            tokens_list.append(dictionary[text_slice])
    return tokens_list


def tokens_with_chars(texts: list[str | None], allowed: str) -> list[str]:
    result: list[str] = []
    for text in texts:
        if text is None or len(text) == 0:
            continue
        if all(sign in allowed for sign in text):
            result.append(text)
    return result


def mask_from_ids(ids: set[int], size: int) -> np.ndarray:
    empty_mask: np.ndarray = np.zeros(size, dtype=bool)
    for i in ids:
        empty_mask[i] = True
    return empty_mask
