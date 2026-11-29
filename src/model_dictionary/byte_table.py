def build_char_to_byte_table() -> dict[str, int]:
    """Build the table mapping byte-level stand-in characters to bytes.

    The tokenizer stores every token as text in which each of the 256
    possible bytes is written as one printable character. Bytes that are
    printable characters stand for themselves. The remaining 68 bytes
    (for example space and newline) are written as characters starting
    from U+0100. This table reverses that mapping, so the keys of the
    vocabulary file can be converted back to bytes.

    Returns:
        Dictionary with 256 entries that maps a stand-in character to
        its byte value, from 0 to 255.
    """
    char_codes = []
    for i in range(33, 127):
        char_codes.append(i)
    for i in range(161, 173):
        char_codes.append(i)
    for i in range(174, 256):
        char_codes.append(i)
    byte_values: list[int] = [x for x in char_codes]
    counter = 0
    byte_dict: dict[str, int] = {}
    for i in range(0, 256):
        if i not in byte_values:
            value = 256 + counter
            byte_values.append(i)
            char_codes.append(value)
            counter += 1
    for byte_value, char_code in zip(byte_values, char_codes):
        byte_dict[chr(char_code)] = byte_value
    return byte_dict
