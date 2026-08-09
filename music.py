AGENT = {
    'id': 'music',
    'name': '点歌',
    'description': '用户想听歌或点歌时搜索并直接发送歌曲语音。',
    'parameters': {
        'type': 'object',
        'properties': {
            'query': {
                'type': 'string', 'description': '歌曲名、歌手或搜索词', 'maxLength': 100,
            },
            'selection': {
                'type': 'integer', 'description': '结果序号，默认 1', 'minimum': 1, 'maximum': 10,
            },
        },
        'required': ['query'],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    query = str(arguments.get('query') or '').strip()[:100]
    selection = max(1, min(10, int(arguments.get('selection') or 1)))
    event = context.get('event')
    if not query or event is None:
        return {'ok': False, 'error': '缺少歌曲或消息上下文'}
    data = await context['http_json'](
        'https://a.aa.cab/qq.music', {'msg': query, 'n': selection},
    )
    payload = data.get('data') if isinstance(data, dict) else None
    music_url = str((payload or {}).get('music') or '').strip()
    if not music_url.startswith(('http://', 'https://')):
        return {'ok': True, 'sent': False}
    await event.reply_voice(music_url)
    return {'ok': True, 'sent': True, 'selection': selection}
