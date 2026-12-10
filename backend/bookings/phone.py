import re

NON_SAFARICOM_PREFIXES = (
    '73', '750', '751', '752', '753', '754', '755', '756', '762', '78',
    '100', '101', '102',
    '77',
)


def normalize_phone(raw):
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
    return not phone[3:].startswith(NON_SAFARICOM_PREFIXES)
