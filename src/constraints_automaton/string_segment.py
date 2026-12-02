from enum import Enum
import numpy as np
from .token_masks import build_mask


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
    for id, text in enumerate(texts):
        if text is None or len(text) == 0:
            continue
        if '"' in text:
            index = text.find('"')
            text_to_quote = text[:index]
            if state_after_text_checking(TextState.NORMAL,
                                         text_to_quote) == TextState.NORMAL:
                text_from_quote = text[index:]
                trio = (id, text_to_quote, text_from_quote)
                trios_list.append(trio)
    return trios_list


def find_closing_tokens(closing, quote_tokens:
                        tuple[int, str, str]) -> dict[int,
                                                      tuple[str, str]]:
    closing_tokens_dict: dict[int, tuple[str, str]] = {}
    for item in quote_tokens:
        id, text_to_quote, text_from_quote = item
        if text_from_quote.startswith('"'):
            closing_tokens_dict[id] = (text_to_quote, text_from_quote[1:])
    return closing_tokens_dict
