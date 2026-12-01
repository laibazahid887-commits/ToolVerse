import io
import base64
from PIL import Image

try:
    import pillow_avif
except ImportError:
    pass

def process_avif_to_jpg(image_bytes: bytes, options: dict = None) -> dict:
    """
    Converts AVIF raw image bytes to high quality JPEG data URL and stats.
    """
    if not options:
        options = {}

    quality = int(options.get('quality', 90))

    try:
        img = Image.open(io.BytesIO(image_bytes))

        # Convert image mode if needed for JPEG compatibility (e.g. RGBA to RGB)
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        width, height = img.size

        # Save to JPEG memory buffer
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality, optimize=True)
        jpeg_bytes = buffer.getvalue()

        # Encode to base64 Data URI
        base64_str = base64.b64encode(jpeg_bytes).decode("utf-8")
        data_uri = f"data:image/jpeg;base64,{base64_str}"

        return {
            "success": True,
            "jpgBase64": data_uri,
            "jpgSize": len(jpeg_bytes),
            "origSize": len(image_bytes),
            "dimensions": {"width": width, "height": height}
        }
    except Exception as e:
        raise ValueError(f"AVIF Conversion failed: {str(e)}")
