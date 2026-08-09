import math


TOOL = {
    'id': 'unit_converter',
    'name': '单位换算',
    'description': '换算长度、面积、质量、速度、时间、温度和数据容量单位。',
    'parameters': {
        'type': 'object',
        'properties': {
            'value': {'type': 'number', 'description': '需要换算的数值'},
            'from_unit': {'type': 'string', 'description': '原单位，例如 km、kg、°C、MB', 'maxLength': 20},
            'to_unit': {'type': 'string', 'description': '目标单位，例如 mi、lb、°F、GB', 'maxLength': 20},
        },
        'required': ['value', 'from_unit', 'to_unit'],
        'additionalProperties': False,
    },
}

_GROUPS = {
    'length': {'mm': .001, 'cm': .01, 'm': 1, 'km': 1000, 'in': .0254, 'ft': .3048, 'yd': .9144, 'mi': 1609.344},
    'area': {'mm2': 1e-6, 'cm2': 1e-4, 'm2': 1, 'km2': 1e6, 'ha': 1e4, 'acre': 4046.8564224},
    'mass': {'mg': 1e-6, 'g': .001, 'kg': 1, 't': 1000, 'oz': .028349523125, 'lb': .45359237},
    'speed': {'m/s': 1, 'km/h': 1 / 3.6, 'mph': .44704, 'knot': .5144444444},
    'time': {'ms': .001, 's': 1, 'min': 60, 'h': 3600, 'day': 86400, 'week': 604800},
    'data': {'b': 1, 'kb': 1000, 'mb': 1e6, 'gb': 1e9, 'tb': 1e12, 'kib': 1024, 'mib': 1048576, 'gib': 1073741824},
}
_ALIASES = {
    '米': 'm', '千米': 'km', '公里': 'km', '厘米': 'cm', '毫米': 'mm',
    '英寸': 'in', '英尺': 'ft', '英里': 'mi', '克': 'g', '千克': 'kg',
    '公斤': 'kg', '吨': 't', '磅': 'lb', '秒': 's', '分钟': 'min',
    '小时': 'h', '天': 'day', '周': 'week', '摄氏度': 'c', '华氏度': 'f',
    '开尔文': 'k', '℃': 'c', '°c': 'c', '℉': 'f', '°f': 'f',
}


def _unit(value):
    normalized = str(value or '').strip().casefold().replace('²', '2')
    return _ALIASES.get(normalized, normalized)


def _temperature(value, source, target):
    kelvin = {'c': value + 273.15, 'f': (value - 32) * 5 / 9 + 273.15, 'k': value}[source]
    return {'c': kelvin - 273.15, 'f': (kelvin - 273.15) * 9 / 5 + 32, 'k': kelvin}[target]


async def run(arguments, context):
    try:
        value = float(arguments.get('value'))
    except (TypeError, ValueError):
        return {'ok': False, 'error': '数值格式无效'}
    if not math.isfinite(value):
        return {'ok': False, 'error': '数值必须是有限数'}
    source = _unit(arguments.get('from_unit'))
    target = _unit(arguments.get('to_unit'))
    if source in {'c', 'f', 'k'} and target in {'c', 'f', 'k'}:
        result, category = _temperature(value, source, target), 'temperature'
    else:
        category = next((name for name, units in _GROUPS.items() if source in units and target in units), None)
        if category is None:
            return {'ok': False, 'error': f'不支持从 {source or "?"} 换算到 {target or "?"}'}
        result = value * _GROUPS[category][source] / _GROUPS[category][target]
    return {'ok': True, 'value': value, 'from_unit': source, 'to_unit': target, 'result': result, 'category': category}
