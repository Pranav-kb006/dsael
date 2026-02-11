# app/core/utils.py

def pad_encoded_text(encoded_text):
    """
    Adds padding to ensure the encoded text length is a multiple of 8.
    Returns: padded_text, padding_amount (int)
    """
    extra_padding = 8 - len(encoded_text) % 8
    for i in range(extra_padding):
        encoded_text += "0"

    # We return the info so we can store it in the header
    return encoded_text, extra_padding

def remove_padding(padded_encoded_text, padding_amount):
    """
    Removes the extra bits added during compression.
    """
    padded_info = padded_encoded_text[:(len(padded_encoded_text) - padding_amount)]
    return padded_info