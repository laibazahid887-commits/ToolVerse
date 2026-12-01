from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTool(ABC):
    """
    Standard Abstract Interface for all Python tools in the ToolVerse platform.
    Every tool must implement the `run` method.
    """
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}

    @abstractmethod
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes the tool logic with given user input/parameters.
        Returns a dictionary containing the output result.
        
        Example return:
        {
            "success": True,
            "result": "...",
            "metadata": {...}
        }
        """
        pass
