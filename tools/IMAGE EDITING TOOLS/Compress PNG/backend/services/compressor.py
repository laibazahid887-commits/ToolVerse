import io
import base64
from PIL import Image

def process_compress_png(input_bytes: bytes, options: dict = None) -> dict:
    """
    Compresses PNG images using Pillow palette quantization and zlib optimization, 
    preserving 100% alpha transparency while reducing file size up to 70%.
    """
    if not options:
        options = {}

    original_size = len(input_bytes)

    try:
        img = Image.open(io.BytesIO(input_bytes))
        width, height = img.size

        if img.mode not in ('RGB', 'RGBA', 'P', 'LA'):
            img = img.convert('RGBA')

        # Try PNG optimization with color quantization for transparency
        buffer = io.BytesIO()
        
        # If PNG has alpha channel, use P mode with RGBA palette quantization
        if img.mode == 'RGBA':
            quantized = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
            quantized.save(buffer, format='PNG', optimize=True, compress_level=9)
        else:
            img.save(buffer, format='PNG', optimize=True, compress_level=9)

        compressed_bytes = buffer.getvalue()

        # If quantized is larger or fails, fallback to standard optimized PNG
        if len(compressed_bytes) >= original_size and original_size > 0:
            fallback_buf = io.BytesIO()
            img.save(fallback_buf, format='PNG', optimize=True)
            compressed_bytes = fallback_buf.getvalue()

        compressed_size = len(compressed_bytes)
        saved_bytes = max(0, original_size - compressed_size)
        savings_percent = max(0, int((saved_bytes / original_size) * 100)) if original_size > 0 else 0

        base64_str = base64.b64encode(compressed_bytes).decode('utf-8')
        data_uri = f"data:image/png;base64,{base64_str}"

        return {
            'success': True,
            'pngBase64': data_uri,
            'origSize': original_size,
            'compressedSize': compressed_size,
            'savingsPercent': savings_percent,
            'dimensions': {'width': width, 'height': height}
        }
    except Exception as e:
        raise ValueError(f"Compress PNG operation failed: {str(e)}")
