from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional


@dataclass
class ToolRecord:
    id: str
    slug: str
    name: str
    description: str
    category: str
    icon: str = "build"
    version: str = "1.0.0"
    is_active: bool = True
    is_visible: bool = True
    runtime: str = "Python Native"
    avg_speed_ms: float = 0.02
    execution_count: int = 0
    folder_path: Optional[str] = None
    error_message: Optional[str] = None
    price_type: str = "Free"
    price: str = "$0"
    price_period: str = "free"
    price_features: str = "Instant client execution, Unlimited runs, 100% Client-side privacy"
    is_featured: int = 0
    seo_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    canonical_url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["status"] = "Active" if self.is_active else "Inactive"
        d["speed"] = f"{self.avg_speed_ms:.2f}ms"
        d["monthly_calls"] = self.execution_count
        d["price_type"] = self.price_type or "Free"
        d["price"] = self.price or "$0"
        d["price_period"] = self.price_period or "free"
        d["price_features"] = self.price_features or "Instant client execution, Unlimited runs"
        d["is_featured"] = bool(self.is_featured)
        return d
