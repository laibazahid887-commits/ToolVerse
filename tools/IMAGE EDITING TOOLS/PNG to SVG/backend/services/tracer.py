import io
import re
import cv2
import numpy as np
from PIL import Image

def process_png_to_svg(image_bytes, options=None):
    if options is None:
        options = {}

    mode = options.get('mode', 'color')
    quality = options.get('quality', 'medium')
    num_colors = int(options.get('numberofcolors', 16))
    threshold_val = int(options.get('threshold', 128))

    pil_img = Image.open(io.BytesIO(image_bytes)).convert('RGBA')
    width, height = pil_img.size

    # Quality preset settings
    if quality == 'high':
        turd_size = 1
        opt_tolerance = 0.2
    elif quality == 'medium':
        turd_size = 4
        opt_tolerance = 0.5
    else:
        turd_size = 8
        opt_tolerance = 1.0

    paths = []

    if mode == 'bw':
        # Monochrome vector tracing
        gray_img = pil_img.convert('L')
        gray_np = np.array(gray_img)

        if threshold_val > 0:
            _, thresh = cv2.threshold(gray_np, threshold_val, 255, cv2.THRESH_BINARY_INV)
        else:
            _, thresh = cv2.threshold(gray_np, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        contours, _ = cv2.findContours(thresh, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < (turd_size * turd_size):
                continue
            approx = cv2.approxPolyDP(cnt, opt_tolerance, True)
            if len(approx) < 3:
                continue
            d_str = "M " + " L ".join([f"{pt[0][0]},{pt[0][1]}" for pt in approx]) + " Z"
            paths.append(f'<path d="{d_str}" fill="#000000" fill-rule="evenodd" stroke="none" />')
    else:
        # Multi-color vector tracing
        rgb_img = Image.new("RGB", pil_img.size, (255, 255, 255))
        rgb_img.paste(pil_img, mask=pil_img.split()[3]) # Use alpha as mask

        quantized = rgb_img.quantize(colors=max(2, min(32, num_colors)), method=getattr(Image, 'MEDIANCUT', getattr(Image.Quantize, 'MEDIANCUT', 0)))
        palette = quantized.getpalette()[:num_colors * 3]
        quant_np = np.array(quantized)

        for color_idx in range(len(np.unique(quant_np))):
            r = palette[color_idx * 3]
            g = palette[color_idx * 3 + 1]
            b = palette[color_idx * 3 + 2]
            hex_color = f"#{r:02x}{g:02x}{b:02x}"

            # Mask for specific color
            mask = (quant_np == color_idx).astype(np.uint8) * 255
            contours, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area < (turd_size * turd_size):
                    continue
                approx = cv2.approxPolyDP(cnt, opt_tolerance, True)
                if len(approx) < 3:
                    continue
                d_str = "M " + " L ".join([f"{pt[0][0]},{pt[0][1]}" for pt in approx]) + " Z"
                paths.append(f'<path d="{d_str}" fill="{hex_color}" stroke="none" />')

    svg_content = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">\n'
        f'  ' + '\n  '.join(paths) + '\n'
        f'</svg>'
    )

    path_matches = re.findall(r'<path', svg_content)
    path_count = len(path_matches)
    svg_size = len(svg_content.encode('utf-8'))

    return {
        'success': True,
        'svg': svg_content,
        'svgSize': svg_size,
        'dimensions': {'width': width, 'height': height},
        'pathCount': path_count
    }
