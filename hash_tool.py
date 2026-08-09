import hashlib
import hmac


TOOL = {
    'id': 'hash_tool',
    'name': '哈希计算',
    'description': '计算文本的 MD5、SHA-1、SHA-256、SHA-384 或 SHA-512 摘要；可选 HMAC 密钥。',
    'parameters': {
        'type': 'object',
        'properties': {
            'text': {'type': 'string', 'description': '需要计算摘要的文本', 'maxLength': 20000},
            'algorithm': {
                'type': 'string',
                'description': '摘要算法，默认 sha256',
                'enum': ['md5', 'sha1', 'sha256', 'sha384', 'sha512'],
            },
            'key': {
                'type': 'string',
                'description': '可选 HMAC 密钥；提供后计算 HMAC 摘要',
                'maxLength': 1000,
            },
        },
        'required': ['text'],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    text = str(arguments.get('text') or '')[:20000]
    algorithm = str(arguments.get('algorithm') or 'sha256')
    if algorithm not in {'md5', 'sha1', 'sha256', 'sha384', 'sha512'}:
        return {'ok': False, 'error': '不支持的哈希算法'}
    payload = text.encode('utf-8')
    key = arguments.get('key')
    if key is None:
        digest = hashlib.new(algorithm, payload).hexdigest()
        mode = 'hash'
    else:
        key_bytes = str(key)[:1000].encode('utf-8')
        digest = hmac.new(key_bytes, payload, algorithm).hexdigest()
        mode = 'hmac'
    return {
        'ok': True,
        'algorithm': algorithm,
        'mode': mode,
        'encoding': 'utf-8',
        'digest': digest,
    }
