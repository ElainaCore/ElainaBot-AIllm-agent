import ast
import math
import operator


TOOL = {
    'id': 'calculator',
    'name': '计算器',
    'description': '需要进行可靠的数学计算时使用，支持四则运算、幂、常见数学函数和常量。',
    'parameters': {
        'type': 'object',
        'properties': {
            'expression': {
                'type': 'string',
                'description': '数学表达式，例如 sqrt(2) * 10、(1 + 2) ** 3',
                'maxLength': 200,
            },
        },
        'required': ['expression'],
        'additionalProperties': False,
    },
}

_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCTIONS = {
    'abs': abs,
    'ceil': math.ceil,
    'floor': math.floor,
    'round': round,
    'sqrt': math.sqrt,
    'sin': math.sin,
    'cos': math.cos,
    'tan': math.tan,
    'log': math.log,
    'log10': math.log10,
    'exp': math.exp,
}
_CONSTANTS = {'pi': math.pi, 'e': math.e, 'tau': math.tau}


def _evaluate(node, depth=0):
    if depth > 20:
        raise ValueError('表达式嵌套过深')
    if isinstance(node, ast.Expression):
        return _evaluate(node.body, depth + 1)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTANTS:
        return _CONSTANTS[node.id]
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_evaluate(node.operand, depth + 1))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
        left = _evaluate(node.left, depth + 1)
        right = _evaluate(node.right, depth + 1)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError('指数绝对值不能超过 100')
        value = _BINARY[type(node.op)](left, right)
        if type(value) not in (int, float):
            raise ValueError('计算结果必须是实数')
        if abs(value) > 1e100:
            raise ValueError('计算结果过大')
        return value
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        function = _FUNCTIONS.get(node.func.id)
        if function is not None and not node.keywords and len(node.args) <= 2:
            return function(*[_evaluate(arg, depth + 1) for arg in node.args])
    raise ValueError('表达式包含不支持的内容')


async def run(arguments, context):
    expression = str(arguments.get('expression') or '').strip()[:200]
    if not expression:
        return {'ok': False, 'error': '缺少数学表达式'}
    try:
        tree = ast.parse(expression, mode='eval')
        if sum(1 for _ in ast.walk(tree)) > 80:
            raise ValueError('表达式过于复杂')
        result = _evaluate(tree)
        if type(result) not in (int, float):
            raise ValueError('计算结果必须是实数')
        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError('计算结果不是有限数值')
    except (ArithmeticError, SyntaxError, TypeError, ValueError) as error:
        return {'ok': False, 'error': str(error)[:200]}
    return {'ok': True, 'expression': expression, 'result': result}
