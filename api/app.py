"""Ortsnamn API: HTTP wrapper around the place-name model.

Endpoints:
  GET /health                               -> {"status": "ok"}
  GET /predictPlacename?lat=..&lon=..       -> {"efterled": "...", ...}
  GET /generateHeatmap?efterled=..          -> image/png
Interactive docs at /docs.
"""
from fastapi import FastAPI, Query, Response

import service

app = FastAPI(title="Ortsnamn API", version="0.2.0-stub")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "stub": True}


@app.get("/predictPlacename")
def predict_placename(
    lat: float = Query(..., ge=-90, le=90, description="Latitude (WGS84)"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude (WGS84)"),
) -> dict:
    return {
        "lat": lat,
        "lon": lon,
        "efterled": service.predict_placename(lat, lon),
        "stub": True,
    }


@app.get(
    "/generateHeatmap",
    response_class=Response,
    responses={200: {"content": {"image/png": {}}}},
)
def generate_heatmap(
    efterled: str = Query(..., min_length=1, max_length=40, description="Efterled, e.g. 'torp'"),
) -> Response:
    png = service.generate_heatmap(efterled.strip().lower())
    return Response(content=png, media_type="image/png")
