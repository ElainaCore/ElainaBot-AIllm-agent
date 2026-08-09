# ElainaBot AI LLM Agents

每个 Agent 使用一个独立 Python 文件，或一个包含 `agent.py` 的文件夹。

## 单文件格式

文件必须定义静态 `AGENT` 字典，以及 `run(arguments, context)` 函数：

```python
AGENT = {
    'id': 'example',
    'name': '示例 Agent',
    'description': '说明模型何时调用。',
    'parameters': {'type': 'object', 'properties': {}},
}

async def run(arguments, context):
    return {'ok': True}
```

## 文件夹格式

文件夹根目录必须包含 `agent.py`，其格式与单文件相同。其余 Python 模块、静态数据和资源放在同一文件夹内；Agent 可使用相对导入。

`context` 可能包含消息事件对象。网络请求应使用中央注入的 `http_json`，它会执行公网 HTTPS 与 SSRF 校验。

## 内置 Agent

- `web_search.py`：互联网搜索。
- `music.py`：搜索并发送歌曲语音。
