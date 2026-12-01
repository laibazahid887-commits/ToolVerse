import io
import base64
from PIL import Image

def process_png_to_jpg(image_bytes: bytes, options: dict = None) -> dict:
    """
    Converts PNG image bytes to high quality JPEG data URL and stats.
    Handles transparent background compositing over solid white.
    """
    if not options:
        options = {}

    quality = int(options.get('quality', 92))

    try:
        img = Image.open(io.BytesIO(image_bytes))
        width, height = img.size

        # Handle RGBA/transparency by compositing over white background
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            img = img.convert("RGBA")
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        else:
            img = img.convert("RGB")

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
        raise ValueError(f"PNG to JPG Conversion failed: {str(e)}")
