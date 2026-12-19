from backend.models import RecommendationRequest
from backend.irrigation_engine import recommend

def test_water_now_when_dry():
    req = RecommendationRequest(
        plot_id="p1", crop_name="Tomato", moisture_pct=30,
        rain_probability_pct=10, rain_mm=0, et0_mm=5.5,
        tank_litres=200, bed_area_m2=10, liters_per_hour=12)
    res = recommend(req)
    assert res.action == "water_now"
    assert res.litres > 0

def test_skip_when_rain():
    req = RecommendationRequest(
        plot_id="p1", crop_name="Tomato", moisture_pct=30,
        rain_probability_pct=80, rain_mm=5, et0_mm=5.5,
        tank_litres=200, bed_area_m2=10, liters_per_hour=12)
    res = recommend(req)
    assert res.action == "skip"
    assert res.litres == 0

def test_refill_when_empty_tank():
    req = RecommendationRequest(
        plot_id="p1", crop_name="Tomato", moisture_pct=30,
        rain_probability_pct=10, rain_mm=0, et0_mm=5.5,
        tank_litres=0, bed_area_m2=10, liters_per_hour=12)
    res = recommend(req)
    assert res.action == "refill_tank"