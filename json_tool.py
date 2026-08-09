import json


TOOL = {
    'id': 'json_tool',
    'name': 'JSON 处理',
    'description': '校验、格式化或压缩 JSON 文本，并返回解析后的类型和统计信息。',
    'parameters': {
        'type': 'object',
        'properties': {
            'text': {'type': 'string', 'description': 'JSON 文本', 'maxLength': 20000},
            'action': {
                'type': 'string',
                'description': '处理方式，默认 format',
                'enum': ['validate', 'format', 'minify'],
            },
            'indent': {
                'type': 'integer',
                'description': '格式化缩进，默认 2',
                'minimum': 1,
                'maximum': 8,
            },
        },
        'required': ['text'],
        'additionalProperties': False,
    },
}


def _invalid_constant(value):
    raise ValueError(f'不支持非标准 JSON 常量：{value}')


async def run(arguments, context):
    text = str(arguments.get('text') or '')[:20000]
    action = str(arguments.get('action') or 'format')
    try:
        value = json.loads(text, parse_constant=_invalid_constant)
    except json.JSONDecodeError as error:
        return {
            'ok': False,
            'error': error.msg,
            'line': error.lineno,
            'column': error.colno,
            'position': error.pos,
        }
    except ValueError as error:
        return {'ok': False, 'error': str(error)[:200]}
    result = {'ok': True, 'valid': True, 'type': type(value).__name__}
    if isinstance(value, (list, dict)):
        result['items'] = len(value)
    if action == 'format':
        try:
            indent = max(1, min(8, int(arguments.get('indent') or 2)))
        except (TypeError, ValueError):
            return {'ok': False, 'error': '缩进格式无效'}
        result['text'] = json.dumps(value, ensure_ascii=False, indent=indent)
    elif action == 'minify':
        result['text'] = json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    elif action != 'validate':
        return {'ok': False, 'error': '不支持的处理方式'}
    return result
