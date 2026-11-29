from pathlib import Path
from pydantic import BaseModel
from src.parser import read_file_content, validate_data
from src.models import ModelDictionaryChecker
from .byte_table import build_char_to_byte_table


class DecodedVocabulary(BaseModel):
    """Decoded dictionary id to text and text to id.

    Both mappings contain only tokens that decode to a valid text.
    Tokens that are only fragments of a character are left out.

    Attributes:
        id_to_text: Text of every token, indexed by token ID.
            The entry is None if the token has no valid text.
        text_to_id: Token ID for every token text.
    """

    id_to_text: list[str | None]
    text_to_id: dict[str, int]


def load_model_dictionary(file_path: Path) -> ModelDictionaryChecker:
    """Load and validate the vocabulary file of the model.

    The file maps the text of every token to its ID. It is read from
    the disk and checked, so the rest of the program can rely on it.

    Args:
        file_path: Path to the vocabulary file (vocab.json).

    Returns:
        Validated mapping of token texts to their IDs.

    Raises:
        FileException: If the file cannot be read or its content is
            invalid.
    """
    model_dict = read_file_content(file_path, "vocabulary")
    return validate_data(model_dict, ModelDictionaryChecker,
                         "vocabulary")


def decode_vocab_key(key: str, table: dict[str, int]) -> str | None:
    """Decode a byte-level vocabulary key to the text of the token.

    Every character of the key stands for one byte. The bytes are
    joined and decoded as UTF-8.

    Args:
        key: Token written in the byte-level form used in vocab.json.
        table: Mapping of stand-in characters to byte values.

    Returns:
        Decoded text, or None if the key has an unknown character or
        the bytes are not a valid UTF-8 text.
    """
    bytes_list: list[int] = []
    try:
        for i in key:
            sign_byte = table[i]
            bytes_list.append(sign_byte)
        string_bytes = bytes(bytes_list)
        string_bytes_decoded = string_bytes.decode("utf-8")
    except (UnicodeDecodeError, KeyError):
        return None
    return string_bytes_decoded


def build_vocabulary(path: Path) -> DecodedVocabulary:
    """Build the decoded vocabulary from the vocabulary file.

    Args:
        path: Path to the vocabulary file (vocab.json).

    Returns:
        Vocabulary with the text of each token and the ID of each text.

    Raises:
        FileException: If the vocabulary file cannot be read or its
            content is invalid.
    """
    dict_byte_id = load_model_dictionary(path)
    byte_table = build_char_to_byte_table()
    size = max(dict_byte_id.root.values()) + 1
    id_text_list: list[str | None] = [None] * size
    text_id_dict: dict[str, int] = {}
    for byte_level_key, token_id in dict_byte_id.root.items():
        text = decode_vocab_key(byte_level_key, byte_table)
        if text is None:
            continue
        id_text_list[token_id] = text
        text_id_dict[text] = token_id
    return DecodedVocabulary(id_to_text=id_text_list, text_to_id=text_id_dict)
