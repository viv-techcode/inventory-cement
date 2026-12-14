"""Documented inventory-policy assumptions used by risk and simulation code."""
from __future__ import annotations

DEFAULT_SERVICE_LEVEL = 0.95
DEFAULT_HOLDING_RATE = 0.20
HOLDING_RATE_SENSITIVITY = (0.15, 0.20, 0.30)
DEFAULT_SHORTAGE_COST_MULTIPLE = 2.0
SHORTAGE_COST_SENSITIVITY = (1.5, 2.0, 3.0)
MAX_COVER_DAYS = 90.0
DEFAULT_REVIEW_PERIOD_WEEKS = 1.0

ORDER_COST_BY_MATERIAL_CLASS = {
    "cement": 500.0,
    "steel": 1500.0,
    "bulk": 1200.0,
    "masonry": 700.0,
    "finishes": 500.0,
    "general": 750.0,
}

MATERIAL_CLASSES = {"Clay Bricks": "masonry", "OPC Cement": "cement", "TMT Fe500D 12 mm": "steel", "River Sand": "bulk", "Aggregate 20 mm": "bulk"}
ORDER_PACK_SIZES = {"Clay Bricks": 500.0, "OPC Cement": 50.0, "TMT Fe500D 12 mm": 500.0, "River Sand": 5.0, "Aggregate 20 mm": 5.0}
