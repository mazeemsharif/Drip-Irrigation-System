from typing import List
from backend.models import AlertCreate

def build_alerts(farm_id: str, beds: List[dict], iot: List[dict], tank: float, tank_max: float) -> List[AlertCreate]:
    out = []
    for i, b in enumerate(beds):
        v = iot[i]
        bed_name = f"Bed {i+1}"
        if v.get("battery", 100) < 20:
            out.append(AlertCreate(farm_id=farm_id, severity="medium", code="low_battery",
                                   message=f"{bed_name}: Battery low ({v['battery']:.0f}%)"))
        if v.get("ec", 0) > 2.5:
            out.append(AlertCreate(farm_id=farm_id, severity="medium", code="salty_soil",
                                   message=f"{bed_name}: Salty soil, EC {v['ec']:.1f} mS/cm"))
        if not (5.5 <= v.get("ph", 7) <= 7.5):
            out.append(AlertCreate(farm_id=farm_id, severity="low", code="ph_out_of_range",
                                   message=f"{bed_name}: Soil pH {v.get('ph', 7):.1f} outside 5.5–7.5"))
    if tank < tank_max * 0.15:
        out.append(AlertCreate(farm_id=farm_id, severity="critical", code="low_tank",
                               message="Water tank below 15%. Refill soon"))
    return out