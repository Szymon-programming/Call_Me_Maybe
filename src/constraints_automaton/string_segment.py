from enum import Enum
import numpy as np
from .token_masks import build_mask
from .errors import TokenException


class TextState(Enum):
    NORMAL = "normal"
    ESCAPE = "escape"


def state_after_text_checking(state: TextState,
                              text: str) -> TextState | None:
    allowed_after_backslash = set('\\"/bfnrt')
    for sign in text:
        if state == TextState.NORMAL and sign == "\\":
            state = TextState.ESCAPE
        elif state == TextState.NORMAL and (ord(sign) < 32
                                            or ord(sign) == 127
                                            or sign == '"'):
            return None
        elif state == TextState.NORMAL:
            continue
        elif state == TextState.ESCAPE and sign in allowed_after_backslash:
            state = TextState.NORMAL
        else:
            return None
    return state


def build_string_masks(texts: list[str | None]) -> tuple[np.ndarray,
                                                         np.ndarray]:
    normal_mask = build_mask(texts, lambda text: len(text) > 0 and
                             state_after_text_checking(TextState.NORMAL,
                                                       text) is not None)
    escape_mask = build_mask(texts, lambda text: len(text) > 0 and
                             state_after_text_checking(TextState.ESCAPE,
                                                       text) is not None)
    return (normal_mask, escape_mask)


def build_quote_tokens(texts: list[str | None]) -> list[tuple
                                                        [int, str, str]]:
    trios_list: list[tuple[int, str, str]] = []
    for token_id, text in enumerate(texts):
        if text is None or len(text) == 0:
            continue
        if '"' in text:
            index = text.find('"')
            text_to_quote = text[:index]
            if state_after_text_checking(TextState.NORMAL,
                                         text_to_quote) == TextState.NORMAL:
                text_from_quote = text[index:]
                trio = (token_id, text_to_quote, text_from_quote)
                trios_list.append(trio)
    return trios_list


def find_closing_tokens(closing: str, quote_tokens:
                        list[tuple[int, str, str]]) -> dict[int,
                                                            tuple[str, str]]:
    closing_tokens_dict: dict[int, tuple[str, str]] = {}
    for item in quote_tokens:
        token_id, text_to_quote, text_from_quote = item
        if closing.startswith(text_from_quote):
            closing_tokens_dict[token_id] = (text_to_quote,
                                             closing[len(text_from_quote):])
    return closing_tokens_dict


def return_allowed_mask(state: TextState, normal_mask: np.ndarray,
                        escape_mask: np.ndarray,
                        closing_dictionary: dict[int, tuple[str, str]],
                        tokens_count: int, max_tokens: int,
                        id_list: list[int]) -> np.ndarray:
    if tokens_count >= max_tokens:
        empty_mask: np.ndarray = np.zeros(len(normal_mask), dtype=bool)
        if state == TextState.ESCAPE:
            empty_mask[id_list] = True
        else:
            empty_mask[list(closing_dictionary)] = True
        return empty_mask
    if state == TextState.ESCAPE:
        return escape_mask
    normal_copy = normal_mask.copy()
    normal_copy[list(closing_dictionary)] = True
    return normal_copy


def move_string_by_token(state: TextState, typed: str,
                         token_id: int, token_text: str,
                         closing_dictionary: dict[int, tuple[str, str]]
                         ) -> tuple[TextState, str, str | None]:
    if state == TextState.NORMAL and token_id in closing_dictionary:
        text, rest = closing_dictionary[token_id]
        return (TextState.NORMAL, typed + text, rest)
    new_state = state_after_text_checking(state, token_text)
    if new_state is None:
        raise TokenException("State can't be None")
    return (new_state, typed + token_text, None)


def return_escape_ids(text_id_dictionary: dict[str, int]) -> list[int]:
    escape_signs = set('\\"/bfnrt')
    tokens_ids = [text_id_dictionary[x] for x in
                  escape_signs if x in text_id_dictionary]
    return tokens_ids
