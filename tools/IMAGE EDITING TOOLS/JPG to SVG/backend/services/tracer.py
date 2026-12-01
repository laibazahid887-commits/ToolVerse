import cv2
import numpy as np
from PIL import Image
import io

def convert_jpg_to_svg(image_bytes, params=None):
    if params is None:
        params = {}

    mode = params.get('mode', 'bw')
    quality = params.get('quality', 'medium')
    remove_bg = params.get('removeBackground', True)
    if isinstance(remove_bg, str):
        remove_bg = remove_bg.lower() == 'true'

    # Default turd size & tolerance based on quality
    default_turd = 2
    default_opt = 0.4
    if quality == 'low':
        default_turd = 8
        default_opt = 0.8
    elif quality == 'high':
        default_turd = 1
        default_opt = 0.1

    turd_size = int(params.get('turdSize', default_turd))
    opt_tolerance = float(params.get('optTolerance', default_opt))
    threshold_val = int(params.get('threshold', 0))
    color_count = int(params.get('colorCount', 8))

    # Read image using Pillow & convert to numpy array (RGB)
    pil_img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    width, height = pil_img.size
    img_np = np.array(pil_img)

    paths = []

    if mode == 'color':
        # Color quantization using Pillow
        quantized = pil_img.quantize(colors=max(2, min(32, color_count)), method=getattr(Image, 'MEDIANCUT', getattr(Image.Quantize, 'MEDIANCUT', 0)))
        palette = quantized.getpalette()[:color_count * 3]
        quant_np = np.array(quantized)

        # Identify background color index (most frequent color)
        counts = np.bincount(quant_np.flatten())
        bg_idx = int(np.argmax(counts))

        for color_idx in range(len(np.unique(quant_np))):
            if remove_bg and color_idx == bg_idx:
                continue

            r = palette[color_idx * 3]
            g = palette[color_idx * 3 + 1]
            b = palette[color_idx * 3 + 2]
            hex_color = f"#{r:02x}{g:02x}{b:02x}"

            # Binary mask for current color index
            mask = (quant_np == color_idx).astype(np.uint8) * 255
            contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

            if not contours:
                continue

            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area < (turd_size * turd_size):
                    continue

                approx = cv2.approxPolyDP(cnt, max(0.5, opt_tolerance * 0.5), True)
                if len(approx) < 3:
                    continue

                d_str = "M " + " L ".join([f"{pt[0][0]},{pt[0][1]}" for pt in approx]) + " Z"
                paths.append(f'<path d="{d_str}" fill="{hex_color}" stroke="none" />')
    else:
        # Black & White mode
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
        
        if threshold_val > 0:
            _, thresh = cv2.threshold(gray, threshold_val, 255, cv2.THRESH_BINARY_INV)
        else:
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        contours, hierarchy = cv2.findContours(thresh, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)

        fg_color = params.get('color', '#000000')

        if contours:
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area < (turd_size * turd_size):
                    continue

                approx = cv2.approxPolyDP(cnt, max(0.5, opt_tolerance * 0.5), True)
                if len(approx) < 3:
                    continue

                d_str = "M " + " L ".join([f"{pt[0][0]},{pt[0][1]}" for pt in approx]) + " Z"
                paths.append(f'<path d="{d_str}" fill="{fg_color}" fill-rule="evenodd" stroke="none" />')

    bg_rect = ""
    if not remove_bg:
        bg_color = params.get('background', '#ffffff')
        bg_rect = f'<rect width="{width}" height="{height}" fill="{bg_color}" />\n'

    svg_content = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">\n'
        f'{bg_rect}'
        f'  ' + '\n  '.join(paths) + '\n'
        f'</svg>'
    )

    return svg_content
