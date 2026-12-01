import io
import base64
from PIL import Image

def process_webp_to_png(image_bytes: bytes, options: dict = None) -> dict:
    """
    Converts WEBP raw image bytes to high quality PNG data URL and stats.
    """
    if not options:
        options = {}

    try:
        img = Image.open(io.BytesIO(image_bytes))
        width, height = img.size

        # Convert image mode if needed for PNG transparency/color depth
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA")

        # Save to PNG memory buffer
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        png_bytes = buffer.getvalue()

        # Encode to base64 Data URI
        base64_str = base64.b64encode(png_bytes).decode("utf-8")
        data_uri = f"data:image/png;base64,{base64_str}"

        return {
            "success": True,
            "pngBase64": data_uri,
            "pngSize": len(png_bytes),
            "origSize": len(image_bytes),
            "dimensions": {"width": width, "height": height}
        }
    except Exception as e:
        raise ValueError(f"WEBP to PNG conversion failed: {str(e)}")
