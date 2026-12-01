import io
import base64
from PIL import Image
import pillow_heif

# Register HEIF/HEIC decoder with Pillow
pillow_heif.register_heif_opener()

def process_heic_to_png(image_bytes: bytes, options: dict = None) -> dict:
    """
    Converts raw HEIC/HEIF image bytes to high quality PNG data URL and stats.
    """
    if not options:
        options = {}

    bg_color = options.get("backgroundColor", "transparent")
    compression_level = options.get("compressionLevel", 6)
    try:
        compression_level = int(compression_level)
        compression_level = max(0, min(9, compression_level))
    except (ValueError, TypeError):
        compression_level = 6

    try:
        img = Image.open(io.BytesIO(image_bytes))
        width, height = img.size

        # Apply solid background color if transparent background is not desired
        if bg_color and bg_color != "transparent":
            if not bg_color.startswith("#") and not bg_color.isalpha():
                bg_color = f"#{bg_color}"
            
            if img.mode in ("RGBA", "LA", "P"):
                background = Image.new("RGBA", img.size, bg_color)
                mask = img.split()[-1] if img.mode in ("RGBA", "LA") else None
                background.paste(img, mask=mask)
                img = background.convert("RGB")

        # Save to PNG memory buffer
        buffer = io.BytesIO()
        img.save(buffer, format="PNG", compress_level=compression_level, optimize=True)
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
        raise ValueError(f"HEIC to PNG conversion failed: {str(e)}")
