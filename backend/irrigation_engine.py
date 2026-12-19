from backend.models import RecommendationRequest, RecommendationResult
from backend.config import settings

CROPS = {
    "Tomato": {"low": 55, "kc": 1.05},
    "Chilli": {"low": 50, "kc": 0.90},
    "Spinach": {"low": 60, "kc": 0.95},
    "Okra": {"low": 45, "kc": 1.00},
    "Brinjal": {"low": 55, "kc": 1.00},
    "Cucumber": {"low": 60, "kc": 1.00},
    "Mint": {"low": 65, "kc": 1.00},
}

def recommend(req: RecommendationRequest) -> RecommendationResult:
    crop = CROPS.get(req.crop_name, {"low": 55, "kc": 1.0})
    low = crop["low"]
    kc = crop["kc"]

    need_mm = max(0.0, req.et0_mm * kc)
    litres = need_mm * req.bed_area_m2 / 0.9

    if req.tank_litres <= 0:
        return RecommendationResult(
            action="refill_tank",
            reason="Water tank is empty. Refill before irrigation.",
            litres=0.0, run_minutes=0.0,
            rule_engine_version=settings.RULE_ENGINE_VERSION,
        )

    if req.rain_probability_pct >= 70 and req.rain_mm >= 3:
        return RecommendationResult(
            action="skip",
            reason="Rain expected today",
            litres=0.0, run_minutes=0.0,
            rule_engine_version=settings.RULE_ENGINE_VERSION,
        )

    if req.moisture_pct < low:
        mins = (litres / req.liters_per_hour) * 60
        return RecommendationResult(
            action="water_now",
            reason=f"Soil {req.moisture_pct:.0f}% is below {low}%",
            litres=round(litres, 2),
            run_minutes=round(mins, 1),
            rule_engine_version=settings.RULE_ENGINE_VERSION,
        )

    if req.moisture_pct < low + 10:
        mins = (litres / req.liters_per_hour) * 60
        return RecommendationResult(
            action="light_watering",
            reason="Moisture is below the target",
            litres=round(litres, 2),
            run_minutes=round(mins, 1),
            rule_engine_version=settings.RULE_ENGINE_VERSION,
        )

    return RecommendationResult(
        action="wait",
        reason="Soil moisture is sufficient",
        litres=0.0, run_minutes=0.0,
        rule_engine_version=settings.RULE_ENGINE_VERSION,
    )