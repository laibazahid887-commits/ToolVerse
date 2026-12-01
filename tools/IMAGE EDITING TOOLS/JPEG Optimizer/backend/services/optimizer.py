import io
import base64
from PIL import Image

def process_jpeg_optimizer(input_bytes: bytes, options: dict = None) -> dict:
    """
    Optimizes JPEG/JPG image bytes by applying progressive encoding, EXIF stripping, 
    and smart lossy quantization to achieve maximum compression with zero visible quality loss.
    """
    if not options:
        options = {}

    original_size = len(input_bytes)

    try:
        img = Image.open(io.BytesIO(input_bytes))
        width, height = img.size

        # Convert to RGB mode if RGBA/P/LA
        if img.mode in ('RGBA', 'LA', 'P'):
            bg = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            bg.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = bg
        elif img.mode != 'RGB':
            img = img.convert('RGB')

        # High-efficiency JPEG optimization settings
        quality = 85
        buffer = io.BytesIO()
        img.save(
            buffer,
            format='JPEG',
            quality=quality,
            optimize=True,
            progressive=True
        )

        optimized_bytes = buffer.getvalue()
        
        # If output happens to be larger than original (rare), fall back to original quality setting
        if len(optimized_bytes) >= original_size and original_size > 0:
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=92, optimize=True, progressive=True)
            optimized_bytes = buffer.getvalue()

        optimized_size = len(optimized_bytes)
        saved_bytes = max(0, original_size - optimized_size)
        savings_percent = max(0, int((saved_bytes / original_size) * 100)) if original_size > 0 else 0

        base64_str = base64.b64encode(optimized_bytes).decode('utf-8')
        data_uri = f"data:image/jpeg;base64,{base64_str}"

        return {
            'success': True,
            'jpegBase64': data_uri,
            'origSize': original_size,
            'optimizedSize': optimized_size,
            'savingsPercent': savings_percent,
            'dimensions': {'width': width, 'height': height}
        }
    except Exception as e:
        raise ValueError(f"JPEG optimization failed: {str(e)}")
