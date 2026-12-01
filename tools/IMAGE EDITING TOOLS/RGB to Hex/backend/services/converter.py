import colorsys

def convert_rgb_to_hex(r, g, b, a=1.0):
    r = max(0, min(255, int(r)))
    g = max(0, min(255, int(g)))
    b = max(0, min(255, int(b)))
    a = max(0.0, min(1.0, float(a)))

    hex_code = f"#{r:02X}{g:02X}{b:02X}"
    alpha_hex = f"{int(a * 255):02X}"
    hex_with_alpha = f"{hex_code}{alpha_hex}"

    rgb_str = f"rgb({r}, {g}, {b})"
    rgba_str = f"rgba({r}, {g}, {b}, {a:.2f})"

    # Convert to HSL
    r_norm, g_norm, b_norm = r / 255.0, g / 255.0, b / 255.0
    h, l, s = colorsys.rgb_to_hls(r_norm, g_norm, b_norm)
    hsl_str = f"hsl({int(h * 360)}, {int(s * 100)}%, {int(l * 100)}%)"

    # Convert to HSV
    h_v, s_v, v = colorsys.rgb_to_hsv(r_norm, g_norm, b_norm)
    hsv_str = f"hsv({int(h_v * 360)}, {int(s_v * 100)}%, {int(v * 100)}%)"

    return {
        'hex': hex_code,
        'hexWithAlpha': hex_with_alpha,
        'rgbString': rgb_str,
        'rgbaString': rgba_str,
        'hslString': hsl_str,
        'hsvString': hsv_str,
        'r': r,
        'g': g,
        'b': b,
        'a': a
    }
