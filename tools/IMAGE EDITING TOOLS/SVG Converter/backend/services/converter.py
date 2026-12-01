import io
import re
import base64
import numpy as np
import cv2
from PIL import Image

def parse_svg_dimensions(svg_str):
    width_match = re.search(r'width=["\']?(\d+(?:\.\d+)?)(?:px)?["\']?', svg_str, re.IGNORECASE)
    height_match = re.search(r'height=["\']?(\d+(?:\.\d+)?)(?:px)?["\']?', svg_str, re.IGNORECASE)
    viewbox_match = re.search(r'viewBox=["\']?\s*0\s+0\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)["\']?', svg_str, re.IGNORECASE)

    w = 800
    h = 600
    if width_match and height_match:
        w = int(float(width_match.group(1)))
        h = int(float(height_match.group(1)))
    elif viewbox_match:
        w = int(float(viewbox_match.group(1)))
        h = int(float(viewbox_match.group(2)))

    return max(10, w), max(10, h)

def process_svg_convert(svg_bytes, options=None):
    if options is None:
        options = {}

    original_size_bytes = len(svg_bytes)
    target_format = options.get('format', 'png').lower()
    density = int(options.get('density', 300))

    if target_format == 'jpeg':
        target_format = 'jpg'

    svg_str = svg_bytes.decode('utf-8', errors='ignore')
    w, h = parse_svg_dimensions(svg_str)

    # Calculate scale based on density (300 dpi scale factor)
    scale = max(1.0, density / 72.0)
    render_w = int(w * scale)
    render_h = int(h * scale)

    # Initialize canvas
    canvas = np.ones((render_h, render_w, 4), dtype=np.uint8) * 255
    canvas[:, :, 3] = 0 # transparent alpha

    # Extract <rect> background if present
    bg_rect = re.search(r'<rect[^>]*fill=["\']([^"\']+)["\']', svg_str)
    if bg_rect and bg_rect.group(1) != 'none' and bg_rect.group(1) != 'transparent':
        hex_bg = bg_rect.group(1)
        if hex_bg.startswith('#') and len(hex_bg) in (4, 7):
            if len(hex_bg) == 4:
                hex_bg = '#' + ''.join([c*2 for c in hex_bg[1:]])
            bg_r = int(hex_bg[1:3], 16)
            bg_g = int(hex_bg[3:5], 16)
            bg_b = int(hex_bg[5:7], 16)
            canvas[:, :] = [bg_r, bg_g, bg_b, 255]

    # Extract all <path d="..." fill="..."/>
    path_matches = re.findall(r'<path[^>]*d=["\']([^"\']+)["\'][^>]*fill=["\']([^"\']+)["\']', svg_str)
    if not path_matches:
        # Fallback reversed attribute order check
        path_matches = re.findall(r'<path[^>]*fill=["\']([^"\']+)["\'][^>]*d=["\']([^"\']+)["\']', svg_str)
        path_matches = [(d, fill) for fill, d in path_matches]

    for d_str, fill_str in path_matches:
        if fill_str.lower() in ('none', 'transparent'):
            continue

        fill_color = (0, 0, 0, 255)
        if fill_str.startswith('#'):
            hex_c = fill_str
            if len(hex_c) == 4:
                hex_c = '#' + ''.join([c*2 for c in hex_c[1:]])
            if len(hex_c) == 7:
                cr = int(hex_c[1:3], 16)
                cg = int(hex_c[3:5], 16)
                cb = int(hex_c[5:7], 16)
                fill_color = (cr, cg, cb, 255)

        # Parse SVG path commands (M, L, Z)
        pts = []
        tokens = re.findall(r'([MLZz])|([-\d.]+),([-\d.]+)', d_str)
        current_poly = []

        for cmd, x_val, y_val in tokens:
            if cmd in ('M', 'L') or (x_val and y_val):
                if x_val and y_val:
                    px = int(float(x_val) * scale)
                    py = int(float(y_val) * scale)
                    current_poly.append([px, py])
            elif cmd in ('Z', 'z'):
                if len(current_poly) >= 3:
                    pts.append(np.array(current_poly, dtype=np.int32))
                current_poly = []

        if len(current_poly) >= 3:
            pts.append(np.array(current_poly, dtype=np.int32))

        if pts:
            # Draw path polygons onto canvas
            mask_layer = np.zeros((render_h, render_w, 4), dtype=np.uint8)
            cv2.fillPoly(mask_layer, pts, fill_color)
            
            # Alpha compositing
            alpha_src = mask_layer[:, :, 3] / 255.0
            alpha_dst = canvas[:, :, 3] / 255.0
            
            for c in range(3):
                canvas[:, :, c] = (mask_layer[:, :, c] * alpha_src + canvas[:, :, c] * (1 - alpha_src)).astype(np.uint8)
            canvas[:, :, 3] = np.maximum(canvas[:, :, 3], mask_layer[:, :, 3])

    pil_out = Image.fromarray(canvas, mode='RGBA')
    output_io = io.BytesIO()

    if target_format in ('jpg', 'jpeg'):
        bg = Image.new('RGB', pil_out.size, (255, 255, 255))
        bg.paste(pil_out, mask=pil_out.split()[3])
        bg.save(output_io, format='JPEG', quality=95, progressive=True)
        mime = 'image/jpeg'
    elif target_format == 'webp':
        pil_out.save(output_io, format='WEBP', quality=95)
        mime = 'image/webp'
    else:
        pil_out.save(output_io, format='PNG', optimize=True)
        mime = 'image/png'

    converted_bytes = output_io.getvalue()
    base64_data = base64.b64encode(converted_bytes).decode('utf-8')
    image_base64 = f"data:{mime};base64,{base64_data}"

    return {
        'success': True,
        'imageBase64': image_base64,
        'originalSizeBytes': original_size_bytes,
        'convertedSizeBytes': len(converted_bytes),
        'format': target_format,
        'dimensions': {'width': render_w, 'height': render_h}
    }
