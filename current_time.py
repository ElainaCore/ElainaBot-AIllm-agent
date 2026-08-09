from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


TOOL = {
    'id': 'current_time',
    'name': '日期时间',
    'description': '查询当前日期、时间、星期或指定 IANA 时区的当地时间。',
    'parameters': {
        'type': 'object',
        'properties': {
            'timezone': {
                'type': 'string',
                'description': 'IANA 时区，例如 Asia/Shanghai；默认 Asia/Shanghai',
                'maxLength': 64,
            },
        },
        'additionalProperties': False,
    },
}

_WEEKDAYS = ('星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日')


async def run(arguments, context):
    timezone_name = str(arguments.get('timezone') or 'Asia/Shanghai').strip()[:64]
    try:
        zone = ZoneInfo(timezone_name)
    except (ValueError, ZoneInfoNotFoundError):
        return {'ok': False, 'error': f'未知时区：{timezone_name}'}
    now = datetime.now(timezone.utc).astimezone(zone)
    return {
        'ok': True,
        'timezone': timezone_name,
        'datetime': now.isoformat(timespec='seconds'),
        'date': now.date().isoformat(),
        'time': now.strftime('%H:%M:%S'),
        'weekday': _WEEKDAYS[now.weekday()],
        'utc_offset': now.strftime('%z'),
    }
