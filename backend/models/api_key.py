from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class APIKey:
    id: int
    client_name: str
    key_prefix: str
    full_key: str
    plan: str
    quota_used: int
    quota_total: int
    status: str = "Active"
    created_at: str = "2026-08-20"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
