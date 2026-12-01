import io
import base64
from PIL import Image

def process_photo_kb_resizing(input_bytes: bytes, target_kb: float = 100.0) -> dict:
    """
    Resizes input photo raw bytes down to target KB file size limit (default <= 100KB).
    """
    original_size_bytes = len(input_bytes)
    original_size_kb = f"{original_size_bytes / 1024:.1f} KB"
    target_bytes = target_kb * 1024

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

    current_width, current_height = pil_img.size
    quality = 85
    compressed_bytes = None
    curr_img = pil_img.copy()

    for step in range(10):
        if (curr_img.size[0] != current_width or curr_img.size[1] != current_height) and current_width > 10 and current_height > 10:
            curr_img = pil_img.resize((current_width, current_height), Image.Resampling.LANCZOS)

        output_io = io.BytesIO()
        curr_img.save(output_io, format='JPEG', quality=quality, progressive=True, optimize=True)
        compressed_bytes = output_io.getvalue()

        if len(compressed_bytes) <= target_bytes or quality <= 12:
            break

        quality = max(12, quality - 12)
        if len(compressed_bytes) > target_bytes * 1.3:
            current_width = int(current_width * 0.85)
            current_height = int(current_height * 0.85)

    if not compressed_bytes:
        output_io = io.BytesIO()
        curr_img.save(output_io, format='JPEG', quality=50)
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
        'dimensions': {'width': current_width, 'height': current_height}
    }
