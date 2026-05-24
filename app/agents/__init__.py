"""Agent 模块

包含所有 AI Agent 的基类和实现。
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class Agent(ABC):
    """Agent 基类
    
    所有具体 Agent 的抽象基类，定义了统一的接口。
    """

    @abstractmethod
    async def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行 Agent 逻辑
        
        Args:
            context: 上下文信息
            
        Returns:
            Agent 执行结果
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """获取 Agent 名称
        
        Returns:
            Agent 名称
        """
        pass
