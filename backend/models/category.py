from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class Category:
    id: int
    name: str
    slug: str
    icon: str
    tool_count: int
    status: str = "Active"
    show_in_nav: bool = True
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
