"""Kenyan phone numbers. Everything is stored as 2547XXXXXXXX or 2541XXXXXXXX,
the format Daraja expects."""

import re

# Prefixes (after 254) on networks that can't receive an M-Pesa prompt.
# Only used to show a warning, never to block a booking.
NON_SAFARICOM_PREFIXES = (
    '73', '750', '751', '752', '753', '754', '755', '756', '762', '78',  # Airtel
    '100', '101', '102',                                                 # Airtel 010x
    '77',                                                                # Telkom
)


def normalize_phone(raw):
    """Turn 0712 345 678, +254712345678, 254712345678 or 712345678 into 254712345678.

    Raises ValueError for anything that isn't a Kenyan mobile number.
    """
    digits = re.sub(r'[\s\-()]', '', str(raw or ''))
    if digits.startswith('+'):
        digits = digits[1:]
    if digits.startswith('0'):
        digits = '254' + digits[1:]
    elif len(digits) == 9 and digits[0] in '71':
        digits = '254' + digits
    if not re.fullmatch(r'254[71]\d{8}', digits):
        raise ValueError('Enter a Kenyan mobile number, e.g. 0712 345 678.')
    return digits


def can_receive_stk(phone):
    """False for Airtel and Telkom numbers, which can't get an M-Pesa prompt."""
    return not phone[3:].startswith(NON_SAFARICOM_PREFIXES)
