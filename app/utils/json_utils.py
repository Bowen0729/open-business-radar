"""JSON 解析工具

处理 LLM 返回的 JSON 内容，修复常见格式问题。
"""

import json
import re
import logging

logger = logging.getLogger(__name__)


def parse_llm_json(content: str) -> dict:
    """解析 LLM 返回的 JSON 内容
    
    处理常见问题：
    1. 内容前后有多余的空白字符
    2. JSON 被包裹在 markdown 代码块中
    3. JSON 中包含注释
    4. JSON 格式不完整
    5. 只有字段名而没有完整对象（如 \n"trends"）
    
    Args:
        content: LLM 返回的原始内容
        
    Returns:
        解析后的字典
    """
    if not content:
        return {}
    
    # 去除前后空白
    content = content.strip()
    
    # 处理特殊情况：只有字段名（如 \n"trends"）
    content = content.replace('\n', '')
    content = content.strip('"')
    
    if content == "trends":
        return {"trends": []}
    elif content == "insights":
        return {"insights": []}
    elif content == "opportunities":
        return {"opportunities": []}
    elif content == "risks":
        return {"risks": []}
    elif content == "summary":
        return {"summary": "", "top_trends": [], "top_opportunities": [], "risks": "", "recommendation": ""}
    elif content == "final_decision":
        return {"final_decision": "", "confidence": "medium"}
    
    # 如果内容被 markdown 代码块包裹，提取其中的内容
    if content.startswith("```"):
        # 匹配 ```json 或 ``` 开头的代码块
        pattern = r"^```(?:json)?\s*\n?(.*?)\n?```$"
        match = re.match(pattern, content, re.DOTALL)
        if match:
            content = match.group(1).strip()
    
    # 尝试直接解析
    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        logger.debug(f"Direct JSON parse failed: {e}")
    
    # 尝试修复常见问题
    try:
        # 移除可能的注释
        content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
        content = re.sub(r"/\*.*?\*/", "", content, flags=re.DOTALL)
        
        # 尝试解析
        return json.loads(content)
    except json.JSONDecodeError as e:
        logger.debug(f"JSON parse after comment removal failed: {e}")
    
    # 尝试提取 JSON 对象
    try:
        # 查找第一个 { 和最后一个 }
        start = content.find("{")
        end = content.rfind("}")
        
        if start != -1 and end != -1 and end > start:
            json_str = content[start:end + 1]
            return json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.debug(f"JSON extraction failed: {e}")
    
    # 所有尝试都失败，返回空对象
    logger.error(f"All JSON parse attempts failed: {content[:200]}")
    return {}
