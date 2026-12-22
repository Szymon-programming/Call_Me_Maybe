from .errors import TokenException
from .token_masks import find_tokens_by_prefix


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


def choose_allowed_names_and_end(text: str, names: list[str],
                                 id_dict: dict[str, int],
                                 text_after_name: str
                                 ) -> tuple[set[int], set[int]]:
    next_value: set[int] = allowed_name_tokens(text, names, id_dict)
    end_value: set[int] = set()
    if text in names:
        end_value = set(find_tokens_by_prefix(text_after_name,
                                              id_dict))
    return (next_value, end_value)
