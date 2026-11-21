from fastapi import FastAPI, HTTPException
from fees.schemas import FeeCalcRequest
from fees.states import validate_tariff_tier
from fees.store import load_tariffs, calculate_fee_fcfa

app = FastAPI(title="Fee Service", version="1.0")

@app.get("/tariffs")
def get_tariffs():
    return {"tariffs": load_tariffs()}

@app.post("/fees/calculate")
def calculate_fee(payload: FeeCalcRequest):
    if not validate_tariff_tier(payload.tier):
        raise HTTPException(status_code=400, detail="Invalid tariff tier specified.")
    
    try:
        fee = calculate_fee_fcfa(payload.floor_area_sqm, payload.tier)
        return {
            "floor_area_sqm": payload.floor_area_sqm,
            "tier": payload.tier,
            "fee_fcfa": fee,
            "currency": "FCFA"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))