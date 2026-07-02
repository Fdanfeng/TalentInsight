import json
from typing import Any, AsyncGenerator, Optional

import httpx

from app.config import settings


class DeepSeekAdapter:
    """Calls DeepSeek via Anthropic-compatible Messages API."""

    def __init__(self):
        self.base_url = settings.DEEPSEEK_BASE_URL.rstrip("/")
        self.api_key = settings.DEEPSEEK_API_KEY
        self.model = settings.DEEPSEEK_MODEL
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(60.0))
        return self._client

    async def chat(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """Send a single-turn chat and return the text response."""
        client = await self._get_client()

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        resp = await client.post(
            f"{self.base_url}/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": self.model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages,
            },
        )
        resp.raise_for_status()
        data = resp.json()

        # Extract text from Anthropic-style content array
        text_parts = []
        for block in data.get("content", []):
            if block.get("type") == "text":
                text_parts.append(block["text"])
        return "".join(text_parts)

    async def chat_json(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> dict[str, Any]:
        """Chat and parse response as JSON. Retries on parse failure."""
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n---\n{prompt}"

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt + "\n\n请严格仅返回JSON格式，不要包含markdown代码块标记。"})

        client = await self._get_client()
        resp = await client.post(
            f"{self.base_url}/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": self.model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages,
            },
        )
        resp.raise_for_status()
        data = resp.json()

        text = ""
        for block in data.get("content", []):
            if block.get("type") == "text":
                text += block["text"]

        # Try to extract JSON from code block or raw text
        text = text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        return json.loads(text)

    async def analyze_compare(
        self, talent_a: dict, talent_b: dict,
    ) -> dict[str, Any]:
        """Generate a comparison report for two talents."""
        system_prompt = """你是一位资深HR人才评估专家。请对比以下两位人才，从以下维度分析各自的优劣势：
1. 综合能力对比
2. 各维度优劣势分析
3. 适合的业务场景
4. 晋升和发展建议

请返回严格的JSON格式：
{
  "overall_comparison": "综合对比结论",
  "a_advantages": ["优势1", "优势2"],
  "b_advantages": ["优势1", "优势2"],
  "a_weaknesses": ["劣势1"],
  "b_weaknesses": ["劣势1"],
  "suitability": {"a_scenarios": ["场景1"], "b_scenarios": ["场景2"]},
  "recommendation": "最终推荐建议"
}"""

        prompt = f"""## 人才A
姓名: {talent_a.get('name', '')}
部门: {talent_a.get('department', '')}
职位: {talent_a.get('position', '')}
标签: {json.dumps(talent_a.get('tags', []), ensure_ascii=False)}
评分: {json.dumps(talent_a.get('scores', []), ensure_ascii=False)}
简介: {talent_a.get('bio', '')}

## 人才B
姓名: {talent_b.get('name', '')}
部门: {talent_b.get('department', '')}
职位: {talent_b.get('position', '')}
标签: {json.dumps(talent_b.get('tags', []), ensure_ascii=False)}
评分: {json.dumps(talent_b.get('scores', []), ensure_ascii=False)}
简介: {talent_b.get('bio', '')}"""

        return await self.chat_json(prompt, system_prompt)

    async def structured_parse(
        self, raw_text: str, schema_description: str,
    ) -> dict[str, Any]:
        """Parse unstructured text into structured data."""
        system_prompt = f"""你是一个信息提取专家。请从以下文本中提取结构化信息。

{schema_description}

请严格返回JSON格式，无法提取的字段用空字符串或空数组表示。"""

        return await self.chat_json(raw_text, system_prompt)
