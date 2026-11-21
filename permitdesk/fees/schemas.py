from pydantic import BaseModel, Field

class FeeCalcRequest(BaseModel):
    floor_area_sqm: float = Field(..., gt=0, description="Property floor area in square meters")
    tier: str = Field("residential", description="Tariff tier (residential or commercial)")

class TariffItem(BaseModel):
    tier: str
    base_fee: float
    rate_per_sqm: float