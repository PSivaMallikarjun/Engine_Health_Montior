from typing import Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from .garages import find_garages
from .ocr import extract_text, readings_from_text
from .rules import LABELS, diagnose

app = FastAPI(title="Engine Health Monitor")


class Readings(BaseModel):
    coolant_temp_c: Optional[float] = Field(default=None, ge=-40, le=200)
    oil_pressure_kpa: Optional[float] = Field(default=None, ge=0, le=1000)
    battery_voltage: Optional[float] = Field(default=None, ge=0, le=20)
    tyre_pressure_psi: Optional[float] = Field(default=None, ge=0, le=100)
    brake_fluid_pct: Optional[float] = Field(default=None, ge=0, le=100)
    fuel_pct: Optional[float] = Field(default=None, ge=0, le=100)


@app.get("/health")
def health():
    return {"ok": True, "labels": LABELS}


@app.post("/analyze")
def analyze(body: Readings):
    readings = body.model_dump(exclude_none=True)
    if not readings:
        raise HTTPException(400, "Send at least one reading")
    return {"readings": readings, **diagnose(readings)}


@app.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    try:
        text = extract_text(await file.read())
    except RuntimeError as e:
        raise HTTPException(501, str(e))
    readings = readings_from_text(text)
    if not readings:
        return {"text": text, "readings": {}, "message": "No readings found in the image. Enter them by hand."}
    return {"text": text, "readings": readings, **diagnose(readings)}


@app.get("/garages")
def garages(lat: float = Query(..., ge=-90, le=90), lon: float = Query(..., ge=-180, le=180),
            radius_km: float = Query(10, gt=0, le=50)):
    try:
        return {"garages": find_garages(lat, lon, radius_km)}
    except Exception:
        raise HTTPException(503, "Garage search is unavailable right now. Try again, or search a map app for repair shops.")
