AGENT = {
    'id': 'web_search',
    'name': '互联网搜索',
    'description': '需要查询公开互联网中的即时信息时搜索网页摘要。',
    'parameters': {
        'type': 'object',
        'properties': {
            'query': {'type': 'string', 'description': '搜索关键词', 'maxLength': 200},
        },
        'required': ['query'],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    query = str(arguments.get('query') or '').strip()[:200]
    if not query:
        return {'ok': False, 'error': '缺少搜索关键词'}
    data = await context['http_json']('https://api.duckduckgo.com/', {
        'q': query, 'format': 'json', 'no_html': 1, 'skip_disambig': 1,
    })
    rows = []
    if isinstance(data, dict) and data.get('AbstractText'):
        rows.append({
            'title': data.get('Heading') or query,
            'text': data.get('AbstractText'),
            'url': data.get('AbstractURL') or '',
        })
    for item in (data.get('RelatedTopics') or []) if isinstance(data, dict) else []:
        if isinstance(item, dict) and item.get('Text'):
            rows.append({
                'title': str(item.get('Text'))[:80],
                'text': item.get('Text'),
                'url': item.get('FirstURL') or '',
            })
        if len(rows) >= 6:
            break
    return {'ok': True, 'query': query, 'results': rows}
