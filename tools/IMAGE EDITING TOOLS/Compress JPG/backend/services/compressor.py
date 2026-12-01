import io
import base64
from PIL import Image

def process_jpg_compression(input_bytes: bytes, quality: int = 50, level: str = 'high') -> dict:
    """
    Compresses input JPG raw bytes using Pillow quantization matrix,
    chroma subsampling, and adaptive progressive compression.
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

    # Downscale very large dimensions if max compression is requested
    max_dim = 1920
    if level == 'max' and (pil_img.width > 1600 or pil_img.height > 1600):
        pil_img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    elif pil_img.width > max_dim or pil_img.height > max_dim:
        pil_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    # Multi-pass compression to achieve maximum reduction
    best_bytes = None
    target_quality = max(20, min(95, quality))

    for q in [target_quality, target_quality - 10, target_quality - 20]:
        q = max(20, q)
        output_io = io.BytesIO()
        pil_img.save(
            output_io,
            format='JPEG',
            quality=q,
            progressive=True,
            optimize=True,
            subsampling=2  # 4:2:0 chroma subsampling for high compression
        )
        c_bytes = output_io.getvalue()
        if best_bytes is None or len(c_bytes) < len(best_bytes):
            best_bytes = c_bytes
        if len(c_bytes) < original_size_bytes * 0.7:
            break

    compressed_bytes = best_bytes if best_bytes is not None else input_bytes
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

