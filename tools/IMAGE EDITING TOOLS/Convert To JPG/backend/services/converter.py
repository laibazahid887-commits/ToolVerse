import io
import base64
from PIL import Image
import pillow_heif

# Register HEIF/HEIC decoder with Pillow
pillow_heif.register_heif_opener()

def process_convert_to_jpg(image_bytes: bytes, options: dict = None) -> dict:
    """
    Converts any supported raw image bytes (PNG, WEBP, HEIC, BMP, TIFF, GIF) to high quality JPG data URL and stats.
    """
    if not options:
        options = {}

    quality = int(options.get('quality', 92))

    try:
        img = Image.open(io.BytesIO(image_bytes))

        # Convert image mode if needed for JPEG compatibility (e.g. RGBA/P/LA to RGB)
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            if img.mode == "P":
                img = img.convert("RGBA")
            background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
            img = background
        elif img.mode != "RGB":
            img = img.convert("RGB")

        width, height = img.size

        # Save to JPEG memory buffer
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality, optimize=True)
        jpg_bytes = buffer.getvalue()

        # Encode to base64 Data URI
        base64_str = base64.b64encode(jpg_bytes).decode("utf-8")
        data_uri = f"data:image/jpeg;base64,{base64_str}"

        return {
            "success": True,
            "jpgBase64": data_uri,
            "jpgSize": len(jpg_bytes),
            "origSize": len(image_bytes),
            "dimensions": {"width": width, "height": height}
        }
    except Exception as e:
        raise ValueError(f"Convert to JPG failed: {str(e)}")
