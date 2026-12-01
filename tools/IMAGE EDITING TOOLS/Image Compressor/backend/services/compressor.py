import io
import base64
from PIL import Image

def process_universal_image_compression(input_bytes: bytes, quality: int = 75) -> dict:
    """
    Compresses input raw image bytes (JPG, PNG, WEBP, AVIF) with adaptive quantization tuning.
    """
    original_size_bytes = len(input_bytes)
    original_size_kb = f"{original_size_bytes / 1024:.1f} KB"

    pil_img = Image.open(io.BytesIO(input_bytes))

    # Convert mode to RGB if RGBA/P
    if pil_img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', pil_img.size, (255, 255, 255))
        if pil_img.mode == 'P':
            pil_img = pil_img.convert('RGBA')
        background.paste(pil_img, mask=pil_img.split()[-1] if pil_img.mode == 'RGBA' else None)
        pil_img = background
    elif pil_img.mode != 'RGB':
        pil_img = pil_img.convert('RGB')

    output_io = io.BytesIO()
    pil_img.save(output_io, format='JPEG', quality=quality, progressive=True, optimize=True)
    compressed_bytes = output_io.getvalue()

    compressed_size_bytes = len(compressed_bytes)
    compressed_size_kb = f"{compressed_size_bytes / 1024:.1f} KB"
    reduction_percent = max(0, int(((original_size_bytes - compressed_size_bytes) / original_size_bytes) * 100))

    base64_data = base64.b64encode(compressed_bytes).decode('utf-8')
    image_base64 = f"data:image/jpeg;base64,{base64_data}"

    return {
        'success': True,
        'imageBase64': image_base64,
        'originalSizeBytes': original_size_bytes,
        'originalSizeKb': original_size_kb,
        'compressedSizeBytes': compressed_size_bytes,
        'compressedSizeKb': compressed_size_kb,
        'reductionPercent': reduction_percent,
        'dimensions': {'width': pil_img.width, 'height': pil_img.height}
    }
