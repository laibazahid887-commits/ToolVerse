import io
import base64
from PIL import Image

def process_mb_to_kb(input_bytes, options=None):
    if options is None:
        options = {}

    original_size_bytes = len(input_bytes)
    original_size_mb = f"{original_size_bytes / (1024 * 1024):.2f} MB"
    target_kb = float(options.get('targetKb', 200))
    target_bytes = target_kb * 1024
    out_format = options.get('format', 'jpg').lower()

    if out_format == 'jpeg':
        out_format = 'jpg'

    pil_img = Image.open(io.BytesIO(input_bytes))

    # Convert modes if saving as JPEG
    if out_format in ('jpg', 'jpeg') and pil_img.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', pil_img.size, (255, 255, 255))
        if pil_img.mode == 'P':
            pil_img = pil_img.convert('RGBA')
        background.paste(pil_img, mask=pil_img.split()[-1] if pil_img.mode == 'RGBA' else None)
        pil_img = background
    elif out_format not in ('png', 'webp'):
        pil_img = pil_img.convert('RGB')

    current_width, current_height = pil_img.size
    quality = 82
    compressed_bytes = None
    curr_img = pil_img.copy()

    for step in range(8):
        if (curr_img.size[0] != current_width or curr_img.size[1] != current_height) and current_width > 10 and current_height > 10:
            curr_img = pil_img.resize((current_width, current_height), Image.Resampling.LANCZOS)

        output_io = io.BytesIO()
        if out_format == 'png':
            curr_img.save(output_io, format='PNG', optimize=True)
        elif out_format == 'webp':
            curr_img.save(output_io, format='WEBP', quality=quality)
        else:
            curr_img.save(output_io, format='JPEG', quality=quality, progressive=True)

        compressed_bytes = output_io.getvalue()

        if len(compressed_bytes) <= target_bytes or quality <= 15:
            break

        quality = max(15, quality - 15)
        if len(compressed_bytes) > target_bytes * 1.5:
            current_width = int(current_width * 0.85)
            current_height = int(current_height * 0.85)

    if not compressed_bytes:
        output_io = io.BytesIO()
        curr_img.save(output_io, format='JPEG', quality=50)
        compressed_bytes = output_io.getvalue()

    compressed_size_bytes = len(compressed_bytes)
    compressed_size_kb = f"{compressed_size_bytes / 1024:.1f} KB"
    reduction_percent = max(0, int(((original_size_bytes - compressed_size_bytes) / original_size_bytes) * 100))

    mime = 'image/png' if out_format == 'png' else 'image/webp' if out_format == 'webp' else 'image/jpeg'
    base64_data = base64.b64encode(compressed_bytes).decode('utf-8')
    image_base64 = f"data:{mime};base64,{base64_data}"

    return {
        'success': True,
        'imageBase64': image_base64,
        'originalSizeBytes': original_size_bytes,
        'originalSizeMb': original_size_mb,
        'compressedSizeBytes': compressed_size_bytes,
        'compressedSizeKb': compressed_size_kb,
        'reductionPercent': reduction_percent,
        'format': out_format,
        'dimensions': {'width': current_width, 'height': current_height}
    }
