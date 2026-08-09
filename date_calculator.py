from datetime import date, datetime, timedelta


TOOL = {
    'id': 'date_calculator',
    'name': '日期计算',
    'description': '计算两个日期相差的天数，或在指定日期上增加、减少天数。',
    'parameters': {
        'type': 'object',
        'properties': {
            'action': {'type': 'string', 'description': '计算方式', 'enum': ['add', 'difference']},
            'date': {'type': 'string', 'description': '起始日期，格式 YYYY-MM-DD；add 时使用', 'maxLength': 10},
            'days': {'type': 'integer', 'description': '增加或减少的天数，可为负数', 'minimum': -100000, 'maximum': 100000},
            'start_date': {'type': 'string', 'description': '开始日期，格式 YYYY-MM-DD；difference 时使用', 'maxLength': 10},
            'end_date': {'type': 'string', 'description': '结束日期，格式 YYYY-MM-DD；difference 时使用', 'maxLength': 10},
        },
        'required': ['action'],
        'additionalProperties': False,
    },
}


def _parse(value, name):
    try:
        return datetime.strptime(str(value or ''), '%Y-%m-%d').date()
    except ValueError as error:
        raise ValueError(f'{name} 必须是有效的 YYYY-MM-DD 日期') from error


async def run(arguments, context):
    action = str(arguments.get('action') or '')
    try:
        if action == 'add':
            source = _parse(arguments.get('date'), 'date')
            days = int(arguments.get('days'))
            if not -100000 <= days <= 100000:
                raise ValueError('days 必须在 -100000 到 100000 之间')
            result = source + timedelta(days=days)
            return {
                'ok': True,
                'action': action,
                'date': source.isoformat(),
                'days': days,
                'result': result.isoformat(),
                'weekday': result.isoweekday(),
            }
        if action == 'difference':
            start = _parse(arguments.get('start_date'), 'start_date')
            end = _parse(arguments.get('end_date'), 'end_date')
            difference = (end - start).days
            return {
                'ok': True,
                'action': action,
                'start_date': start.isoformat(),
                'end_date': end.isoformat(),
                'days': difference,
                'absolute_days': abs(difference),
            }
    except (OverflowError, TypeError, ValueError) as error:
        return {'ok': False, 'error': str(error)[:200]}
    return {'ok': False, 'error': '不支持的计算方式'}
