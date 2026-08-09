import base64
import binascii
import html
from urllib.parse import quote, unquote


TOOL = {
    'id': 'encoder',
    'name': '编码解码',
    'description': '进行 Base64、URL 和 HTML 实体编码或解码。',
    'parameters': {
        'type': 'object',
        'properties': {
            'action': {
                'type': 'string',
                'description': '编码或解码方式',
                'enum': [
                    'base64_encode', 'base64_decode',
                    'url_encode', 'url_decode',
                    'html_encode', 'html_decode',
                ],
            },
            'text': {'type': 'string', 'description': '需要处理的文本', 'maxLength': 20000},
        },
        'required': ['action', 'text'],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    action = str(arguments.get('action') or '')
    text = str(arguments.get('text') or '')[:20000]
    try:
        if action == 'base64_encode':
            result = base64.b64encode(text.encode('utf-8')).decode('ascii')
        elif action == 'base64_decode':
            raw = base64.b64decode(text, validate=True)
            result = raw.decode('utf-8')
        elif action == 'url_encode':
            result = quote(text, safe='')
        elif action == 'url_decode':
            result = unquote(text, errors='strict')
        elif action == 'html_encode':
            result = html.escape(text, quote=True)
        elif action == 'html_decode':
            result = html.unescape(text)
        else:
            return {'ok': False, 'error': '不支持的编码方式'}
    except (binascii.Error, UnicodeError, ValueError) as error:
        return {'ok': False, 'error': str(error)[:200]}
    return {'ok': True, 'action': action, 'result': result}
