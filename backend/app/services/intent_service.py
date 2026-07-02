import json
from typing import Any

from app.adapters.deepseek_adapter import DeepSeekAdapter


INTENT_SYSTEM_PROMPT = """你是一个人才管理系统意图识别助手。根据用户的自然语言输入，识别用户意图并提取参数。

支持的意图类型及说明：
1. talent_view - 查看人才详情 (参数: talent_name)
2. talent_edit - 修改人才信息 (参数: talent_name, field_focus)
3. talent_create - 创建新人才 (无特殊参数)
4. talent_list - 查看人才列表 (无特殊参数)
5. completeness_overview - 人才库完整度概览 (无特殊参数)
6. tag_system_view - 查看标签体系 (无特殊参数)
7. tag_system_edit - 修改标签体系 (参数: action)
8. send_notification - 发送通知 (参数: target_description)
9. file_import - 导入文件 (无特殊参数)
10. talent_search - 自然语言搜索人才 (参数: search_query)
11. talent_compare - 对比人才 (参数: talent_names列表)
12. similar_recommend - 相似人才推荐 (参数: talent_name)
13. talent_portrait - 查看人才画像/评分 (参数: talent_name)
14. community_manage - 管理社区 (无特殊参数)
15. community_create - 创建社区 (无特殊参数)

请返回严格JSON，不要包含markdown代码块：
{
  "intent": "意图类型",
  "confidence": 0.95,
  "parameters": {"key": "value"},
  "ai_message": "对用户的友好回复，一句话即可"
}

如果用户输入模糊无法识别，intent设为"unknown"，ai_message引导用户明确需求。"""


class IntentService:
    def __init__(self):
        self.adapter = DeepSeekAdapter()

    async def detect_intent(self, message: str) -> dict[str, Any]:
        """Call DeepSeek to detect user intent from natural language."""
        try:
            result = await self.adapter.chat_json(
                prompt=message,
                system_prompt=INTENT_SYSTEM_PROMPT,
                temperature=0.3,
                max_tokens=1024,
            )
            result.setdefault("intent", "unknown")
            result.setdefault("confidence", 0.0)
            result.setdefault("parameters", {})
            result.setdefault("ai_message", "好的，我来帮您处理。")
            return result
        except Exception:
            return {
                "intent": "unknown",
                "confidence": 0.0,
                "parameters": {},
                "ai_message": "抱歉，我暂时无法理解您的需求。请尝试更具体的描述。",
            }
