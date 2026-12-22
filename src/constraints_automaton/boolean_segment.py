from .name_segment import allowed_name_tokens


def choose_allowed_bool_tokens(text: str,
                               id_dict: dict[str, int]
                               ) -> set[int]:
    return allowed_name_tokens(text, ["true", "false"],
                               id_dict)
