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

    w, h = 800, 600
    if width_match and height_match:
        w = int(float(width_match.group(1)))
        h = int(float(height_match.group(1)))
    elif viewbox_match:
        w = int(float(viewbox_match.group(1)))
        h = int(float(viewbox_match.group(2)))

    return max(10, w), max(10, h)

def process_svg_to_png(svg_bytes, options=None):
    if options is None:
        options = {}

    original_svg_size = len(svg_bytes)
    scale = float(options.get('scale', 1.0))
    target_width = options.get('width')
    target_height = options.get('height')
    bg_color_opt = options.get('backgroundColor', 'transparent')

    svg_str = svg_bytes.decode('utf-8', errors='ignore')
    orig_w, orig_h = parse_svg_dimensions(svg_str)

    render_w = int(target_width) if target_width else int(orig_w * scale)
    render_h = int(target_height) if target_height else int(orig_h * scale)

    scale_factor_x = render_w / orig_w
    scale_factor_y = render_h / orig_h

    # Create RGBA Canvas
    canvas = np.zeros((render_h, render_w, 4), dtype=np.uint8)

    # Check for background color option
    if bg_color_opt and bg_color_opt != 'transparent' and bg_color_opt.startswith('#'):
        hex_bg = bg_color_opt
        if len(hex_bg) == 4:
            hex_bg = '#' + ''.join([c*2 for c in hex_bg[1:]])
        if len(hex_bg) == 7:
            br = int(hex_bg[1:3], 16)
            bg = int(hex_bg[3:5], 16)
            bb = int(hex_bg[5:7], 16)
            canvas[:, :] = [br, bg, bb, 255]

    # Parse and fill <path> elements
    path_matches = re.findall(r'<path[^>]*d=["\']([^"\']+)["\'][^>]*fill=["\']([^"\']+)["\']', svg_str)
    if not path_matches:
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

        pts = []
        tokens = re.findall(r'([MLZz])|([-\d.]+),([-\d.]+)', d_str)
        current_poly = []

        for cmd, x_val, y_val in tokens:
            if cmd in ('M', 'L') or (x_val and y_val):
                if x_val and y_val:
                    px = int(float(x_val) * scale_factor_x)
                    py = int(float(y_val) * scale_factor_y)
                    current_poly.append([px, py])
            elif cmd in ('Z', 'z'):
                if len(current_poly) >= 3:
                    pts.append(np.array(current_poly, dtype=np.int32))
                current_poly = []

        if len(current_poly) >= 3:
            pts.append(np.array(current_poly, dtype=np.int32))

        if pts:
            mask_layer = np.zeros((render_h, render_w, 4), dtype=np.uint8)
            cv2.fillPoly(mask_layer, pts, fill_color)

            alpha_src = mask_layer[:, :, 3] / 255.0
            for c in range(3):
                canvas[:, :, c] = (mask_layer[:, :, c] * alpha_src + canvas[:, :, c] * (1 - alpha_src)).astype(np.uint8)
            canvas[:, :, 3] = np.maximum(canvas[:, :, 3], mask_layer[:, :, 3])

    pil_out = Image.fromarray(canvas, mode='RGBA')
    output_io = io.BytesIO()
    pil_out.save(output_io, format='PNG', optimize=True)

    png_bytes = output_io.getvalue()
    base64_data = base64.b64encode(png_bytes).decode('utf-8')
    png_base64 = f"data:image/png;base64,{base64_data}"

    return {
        'success': True,
        'pngBase64': png_base64,
        'pngSize': len(png_bytes),
        'dimensions': {'width': render_w, 'height': render_h},
        'originalSvgSize': original_svg_size
    }
