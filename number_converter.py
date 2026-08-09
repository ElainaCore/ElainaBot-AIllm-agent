import string


TOOL = {
    'id': 'number_converter',
    'name': '进制转换',
    'description': '在 2 到 36 进制之间转换整数，支持负数和常见进制前缀。',
    'parameters': {
        'type': 'object',
        'properties': {
            'value': {'type': 'string', 'description': '需要转换的整数文本', 'maxLength': 256},
            'from_base': {'type': 'integer', 'description': '原进制，2 到 36', 'minimum': 2, 'maximum': 36},
            'to_base': {'type': 'integer', 'description': '目标进制，2 到 36', 'minimum': 2, 'maximum': 36},
        },
        'required': ['value', 'from_base', 'to_base'],
        'additionalProperties': False,
    },
}

_DIGITS = string.digits + string.ascii_uppercase


def _format(value, base):
    if value == 0:
        return '0'
    sign = '-' if value < 0 else ''
    value = abs(value)
    output = []
    while value:
        value, remainder = divmod(value, base)
        output.append(_DIGITS[remainder])
    return sign + ''.join(reversed(output))


async def run(arguments, context):
    raw = str(arguments.get('value') or '').strip()[:256].replace('_', '')
    try:
        source = int(arguments.get('from_base'))
        target = int(arguments.get('to_base'))
    except (TypeError, ValueError):
        return {'ok': False, 'error': '进制格式无效'}
    if not 2 <= source <= 36 or not 2 <= target <= 36:
        return {'ok': False, 'error': '进制必须在 2 到 36 之间'}
    lowered = raw.casefold()
    prefixes = {2: '0b', 8: '0o', 16: '0x'}
    sign = ''
    if lowered[:1] in {'+', '-'}:
        sign, lowered = lowered[0], lowered[1:]
    prefix = prefixes.get(source)
    if prefix and lowered.startswith(prefix):
        lowered = lowered[len(prefix):]
    normalized = sign + lowered
    if not lowered:
        return {'ok': False, 'error': '数值不能为空'}
    try:
        decimal = int(normalized, source)
    except ValueError:
        return {'ok': False, 'error': f'数值不是有效的 {source} 进制整数'}
    if decimal.bit_length() > 4096:
        return {'ok': False, 'error': '数值过大'}
    return {
        'ok': True,
        'value': raw,
        'from_base': source,
        'to_base': target,
        'decimal': str(decimal),
        'result': _format(decimal, target),
    }
