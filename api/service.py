"""Stub service layer for the Ortsnamn API.

Both functions return fixed, simple results with no dataset or model.
Replace them with the real implementations (KNN in training.py, heatmap in
heatmap.py) later; app.py doesn't need to change.
"""
import io

from PIL import Image, ImageDraw

STUB_EFTERLED = "torp"


def predict_placename(lat: float, lon: float) -> str:
    """Return a predicted efterled for a coordinate. STUB: always 'torp'."""
    return STUB_EFTERLED


def generate_heatmap(efterled: str) -> bytes:
    """Return a PNG heatmap for an efterled. STUB: grey box with a label."""
    img = Image.new("RGB", (400, 300), "lightgrey")
    draw = ImageDraw.Draw(img)
    draw.text((20, 135), f"stub heatmap: -{efterled}", fill="black", font_size=20)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
