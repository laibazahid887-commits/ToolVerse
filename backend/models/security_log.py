from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class SecurityLog:
    id: int
    timestamp: str
    event_name: str
    actor: str
    severity: str
    event_type: str
    hash_value: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
