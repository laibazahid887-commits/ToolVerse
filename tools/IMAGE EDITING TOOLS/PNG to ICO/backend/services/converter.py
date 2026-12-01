import io
import base64
from PIL import Image

def process_png_to_ico(png_bytes, options=None):
    if options is None:
        options = {}

    original_size_bytes = len(png_bytes)
    target_sizes = options.get('sizes')
    if not target_sizes:
        target_sizes = [16, 32, 48, 64, 128, 256]

    pil_img = Image.open(io.BytesIO(png_bytes))
    if pil_img.mode != 'RGBA':
        pil_img = pil_img.convert('RGBA')

    ico_sizes = [(int(s), int(s)) for s in target_sizes]

    output_io = io.BytesIO()
    pil_img.save(output_io, format='ICO', sizes=ico_sizes)

    ico_bytes = output_io.getvalue()
    converted_size_bytes = len(ico_bytes)

    base64_data = base64.b64encode(ico_bytes).decode('utf-8')
    ico_base64 = f"data:image/x-icon;base64,{base64_data}"

    return {
        'success': True,
        'icoBase64': ico_base64,
        'originalSizeBytes': original_size_bytes,
        'convertedSizeBytes': converted_size_bytes,
        'dimensions': {'width': 256, 'height': 256}
    }
