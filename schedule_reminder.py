TOOL = {
    'id': 'schedule_reminder',
    'name': '定时提醒',
    'description': '在当前消息所在的群、私聊或频道创建、查看和取消一次性提醒。提醒目标由程序绑定当前消息会话，模型不能指定其他用户或群。',
    'parameters': {
        'type': 'object',
        'properties': {
            'action': {'type': 'string', 'description': '操作，默认 create', 'enum': ['create', 'list', 'cancel']},
            'prompt': {'type': 'string', 'description': '提醒时交给 LLM 处理的内容', 'maxLength': 2000},
            'delay_seconds': {'type': 'integer', 'description': '多少秒后提醒，范围 10 到 31536000', 'minimum': 10, 'maximum': 31536000},
            'run_at': {'type': 'integer', 'description': 'Unix 时间戳；与 delay_seconds 二选一', 'minimum': 1},
            'name': {'type': 'string', 'description': '提醒名称', 'maxLength': 100},
            'task_id': {'type': 'string', 'description': '取消操作时的任务 ID', 'maxLength': 64},
        },
        'required': [],
        'additionalProperties': False,
    },
}


async def run(arguments, context):
    scheduler = context.get('schedule_task') if isinstance(context, dict) else None
    if scheduler is None:
        return {'ok': False, 'error': '当前调用没有可用的定时任务上下文'}
    values = dict(arguments or {})
    action = str(values.get('action') or 'create').strip().casefold()
    if action == 'create' and not str(values.get('prompt') or '').strip():
        return {'ok': False, 'error': '创建提醒时必须提供 prompt'}
    return await scheduler(values)
