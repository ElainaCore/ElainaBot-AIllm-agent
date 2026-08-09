import re


TOOL = {
    'id': 'text_stats',
    'name': '文本统计',
    'description': '统计一段文本的字符数、字数、行数、段落数、句子数和 UTF-8 字节数。',
    'parameters': {
        'type': 'object',
        'properties': {
            'text': {
                'type': 'string',
                'description': '需要统计的文本',
                'maxLength': 20000,
            },
        },
        'required': ['text'],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    text = str(arguments.get('text') or '')[:20000]
    if not text:
        return {'ok': False, 'error': '文本不能为空'}
    latin_words = re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", text)
    cjk_characters = re.findall(r'[\u3400-\u4dbf\u4e00-\u9fff]', text)
    paragraphs = [part for part in re.split(r'\n\s*\n', text.strip()) if part.strip()]
    sentences = [part for part in re.split(r'[。！？!?]+', text.strip()) if part.strip()]
    return {
        'ok': True,
        'characters': len(text),
        'characters_no_whitespace': len(re.sub(r'\s', '', text)),
        'words': len(latin_words) + len(cjk_characters),
        'latin_words': len(latin_words),
        'cjk_characters': len(cjk_characters),
        'lines': text.count('\n') + 1,
        'paragraphs': len(paragraphs),
        'sentences': len(sentences),
        'utf8_bytes': len(text.encode('utf-8')),
    }
