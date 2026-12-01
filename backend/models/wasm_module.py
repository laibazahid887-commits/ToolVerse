from dataclasses import dataclass, asdict
from typing import Dict, Any


@dataclass
class WASMModule:
    id: int
    name: str
    compiler: str
    size_kb: float
    heap_limit: str
    avg_speed_ms: float
    status: str = "Active"
    version: str = "v2.4.0"
    export_fn: str = "init_main_buffer()"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
