TOOL = {
    'id': 'weather',
    'name': '天气查询',
    'description': '查询城市当前天气和未来数日天气预报，包括温度、降水、风速和天气状况。',
    'parameters': {
        'type': 'object',
        'properties': {
            'city': {'type': 'string', 'description': '城市或地区名称，例如 上海、Tokyo', 'maxLength': 100},
            'days': {'type': 'integer', 'description': '预报天数，默认 3', 'minimum': 1, 'maximum': 7},
        },
        'required': ['city'],
        'additionalProperties': False,
    },
}

_WEATHER_CODES = {
    0: '晴', 1: '大部晴朗', 2: '局部多云', 3: '阴',
    45: '雾', 48: '雾凇', 51: '小毛毛雨', 53: '毛毛雨', 55: '强毛毛雨',
    56: '轻微冻雨', 57: '强冻雨', 61: '小雨', 63: '中雨', 65: '大雨',
    66: '轻微冻雨', 67: '强冻雨', 71: '小雪', 73: '中雪', 75: '大雪',
    77: '米雪', 80: '小阵雨', 81: '中阵雨', 82: '强阵雨',
    85: '小阵雪', 86: '强阵雪', 95: '雷暴', 96: '雷暴伴小冰雹', 99: '雷暴伴强冰雹',
}


def _description(code):
    try:
        return _WEATHER_CODES.get(int(code), '未知')
    except (TypeError, ValueError):
        return '未知'


async def run(arguments, context):
    city = str(arguments.get('city') or '').strip()[:100]
    if not city:
        return {'ok': False, 'error': '缺少城市名称'}
    try:
        days = max(1, min(7, int(arguments.get('days') or 3)))
    except (TypeError, ValueError):
        return {'ok': False, 'error': '预报天数格式无效'}
    geocoding = await context['http_json'](
        'https://geocoding-api.open-meteo.com/v1/search',
        {'name': city, 'count': 1, 'language': 'zh', 'format': 'json'},
    )
    locations = geocoding.get('results') if isinstance(geocoding, dict) else None
    if not locations:
        return {'ok': False, 'error': f'未找到地区：{city}'}
    location = locations[0]
    latitude, longitude = location.get('latitude'), location.get('longitude')
    if latitude is None or longitude is None:
        return {'ok': False, 'error': '地区坐标数据无效'}
    data = await context['http_json'](
        'https://api.open-meteo.com/v1/forecast',
        {
            'latitude': latitude,
            'longitude': longitude,
            'current': 'temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,wind_speed_10m',
            'daily': 'weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max',
            'forecast_days': days,
            'timezone': 'auto',
        },
    )
    if not isinstance(data, dict) or not isinstance(data.get('current'), dict):
        return {'ok': False, 'error': '天气服务返回数据无效'}
    current = data['current']
    daily = data.get('daily') if isinstance(data.get('daily'), dict) else {}
    dates = daily.get('time') or []
    forecast = []
    for index, date in enumerate(dates[:days]):
        def item(name):
            values = daily.get(name) or []
            return values[index] if index < len(values) else None
        code = item('weather_code')
        forecast.append({
            'date': date,
            'weather': _description(code),
            'weather_code': code,
            'temperature_max_c': item('temperature_2m_max'),
            'temperature_min_c': item('temperature_2m_min'),
            'precipitation_probability_percent': item('precipitation_probability_max'),
        })
    return {
        'ok': True,
        'location': {
            'name': location.get('name') or city,
            'admin1': location.get('admin1') or '',
            'country': location.get('country') or '',
            'latitude': latitude,
            'longitude': longitude,
            'timezone': data.get('timezone') or location.get('timezone') or '',
        },
        'current': {
            'time': current.get('time'),
            'weather': _description(current.get('weather_code')),
            'weather_code': current.get('weather_code'),
            'temperature_c': current.get('temperature_2m'),
            'apparent_temperature_c': current.get('apparent_temperature'),
            'humidity_percent': current.get('relative_humidity_2m'),
            'precipitation_mm': current.get('precipitation'),
            'wind_speed_kmh': current.get('wind_speed_10m'),
        },
        'forecast': forecast,
    }
