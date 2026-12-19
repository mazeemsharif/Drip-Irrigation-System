from pydantic import BaseModel, Field
from typing import Optional, Literal

class RecommendationRequest(BaseModel):
    plot_id: str
    crop_name: str
    moisture_pct: float = Field(..., ge=0, le=100)
    rain_probability_pct: float = Field(0, ge=0, le=100)
    rain_mm: float = Field(0, ge=0)
    et0_mm: float = Field(0, ge=0)
    tank_litres: float = Field(0, ge=0)
    bed_area_m2: float = Field(1, ge=1, le=500)
    liters_per_hour: float = Field(12, gt=0)

class RecommendationResult(BaseModel):
    action: Literal["water_now", "light_watering", "wait", "skip", "refill_tank"]
    reason: str
    litres: float
    run_minutes: float
    rule_engine_version: str = "v1"

class IrrigationEventCreate(BaseModel):
    plot_id: str
    litres: float = Field(..., gt=0)
    duration_minutes: Optional[float] = None
    method: str = "drip"
    source: Literal["manual", "simulated", "device"]
    idempotency_key: Optional[str] = None

class AlertCreate(BaseModel):
    farm_id: str
    plot_id: Optional[str] = None
    device_id: Optional[str] = None
    severity: Literal["critical", "high", "medium", "low"]
    code: str
    message: str