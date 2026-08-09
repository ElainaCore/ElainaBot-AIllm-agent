import secrets


TOOL = {
    'id': 'random_picker',
    'name': '随机选择',
    'description': '需要抽签、随机选择或在多个选项中做决定时使用。',
    'parameters': {
        'type': 'object',
        'properties': {
            'items': {
                'type': 'array',
                'description': '候选项列表',
                'minItems': 1,
                'maxItems': 100,
                'items': {'type': 'string', 'maxLength': 200},
            },
            'count': {
                'type': 'integer',
                'description': '抽取数量，默认 1',
                'minimum': 1,
                'maximum': 100,
            },
            'allow_duplicates': {
                'type': 'boolean',
                'description': '是否允许重复抽中，默认否',
            },
        },
        'required': ['items'],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    raw_items = arguments.get('items')
    if not isinstance(raw_items, list):
        return {'ok': False, 'error': '候选项必须是列表'}
    items = [str(item).strip()[:200] for item in raw_items[:100]]
    items = [item for item in items if item]
    if not items:
        return {'ok': False, 'error': '候选项不能为空'}
    try:
        count = max(1, min(100, int(arguments.get('count') or 1)))
    except (TypeError, ValueError):
        return {'ok': False, 'error': '抽取数量格式无效'}
    allow_duplicates = arguments.get('allow_duplicates') is True
    if not allow_duplicates and count > len(items):
        return {'ok': False, 'error': '不允许重复时，抽取数量不能超过候选项数量'}
    random = secrets.SystemRandom()
    selected = random.choices(items, k=count) if allow_duplicates else random.sample(items, count)
    return {
        'ok': True,
        'selected': selected,
        'count': count,
        'allow_duplicates': allow_duplicates,
    }
