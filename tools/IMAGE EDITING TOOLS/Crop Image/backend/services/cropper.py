import io
import base64
from PIL import Image

def process_crop_image(input_bytes: bytes, crop_data: dict = None) -> dict:
    """
    Crops an image based on specified aspect ratio or pixel coordinates (left, top, right, bottom or ratio).
    """
    if not crop_data:
        crop_data = {}

    try:
        img = Image.open(io.BytesIO(input_bytes))
        orig_width, orig_height = img.size
        format_type = img.format if img.format in ("JPEG", "PNG", "WEBP") else "JPEG"

        # Determine target aspect ratio if specified
        ratio_str = crop_data.get("ratio", "free")
        
        left = crop_data.get("left")
        top = crop_data.get("top")
        right = crop_data.get("right")
        bottom = crop_data.get("bottom")

        if left is not None and top is not None and right is not None and bottom is not None:
            left = max(0, min(orig_width - 1, int(left)))
            top = max(0, min(orig_height - 1, int(top)))
            right = max(left + 1, min(orig_width, int(right)))
            bottom = max(top + 1, min(orig_height, int(bottom)))
        else:
            # Automatic center crop based on selected aspect ratio
            if ratio_str == "1:1":
                target_ratio = 1.0
            elif ratio_str == "16:9":
                target_ratio = 16.0 / 9.0
            elif ratio_str == "9:16":
                target_ratio = 9.0 / 16.0
            elif ratio_str == "4:3":
                target_ratio = 4.0 / 3.0
            elif ratio_str == "3:4":
                target_ratio = 3.0 / 4.0
            else:
                # Free/Default: Slight 5% margin crop for demo/default
                target_ratio = None

            if target_ratio:
                current_ratio = orig_width / orig_height
                if current_ratio > target_ratio:
                    # Original is wider than target -> trim width
                    new_width = int(orig_height * target_ratio)
                    new_height = orig_height
                    left = (orig_width - new_width) // 2
                    top = 0
                    right = left + new_width
                    bottom = orig_height
                else:
                    # Original is taller than target -> trim height
                    new_width = orig_width
                    new_height = int(orig_width / target_ratio)
                    left = 0
                    top = (orig_height - new_height) // 2
                    right = orig_width
                    bottom = top + new_height
            else:
                # Default 5% border crop if freeform with no coords
                border_x = int(orig_width * 0.05)
                border_y = int(orig_height * 0.05)
                left = border_x
                top = border_y
                right = orig_width - border_x
                bottom = orig_height - border_y

        cropped_img = img.crop((left, top, right, bottom))
        crop_width, crop_height = cropped_img.size

        # Save to memory buffer
        buffer = io.BytesIO()
        if format_type == "PNG" and cropped_img.mode in ("RGBA", "LA", "P"):
            cropped_img.save(buffer, format="PNG", optimize=True)
            mime_type = "image/png"
        else:
            if cropped_img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", cropped_img.size, (255, 255, 255))
                bg.paste(cropped_img, mask=cropped_img.split()[-1] if cropped_img.mode == "RGBA" else None)
                cropped_img = bg
            elif cropped_img.mode != "RGB":
                cropped_img = cropped_img.convert("RGB")
            cropped_img.save(buffer, format="JPEG", quality=92, optimize=True)
            mime_type = "image/jpeg"

        output_bytes = buffer.getvalue()
        base64_str = base64.b64encode(output_bytes).decode("utf-8")
        data_uri = f"data:{mime_type};base64,{base64_str}"

        return {
            "success": True,
            "croppedBase64": data_uri,
            "croppedSize": len(output_bytes),
            "origSize": len(input_bytes),
            "origDimensions": {"width": orig_width, "height": orig_height},
            "croppedDimensions": {"width": crop_width, "height": crop_height}
        }
    except Exception as e:
        raise ValueError(f"Crop image operation failed: {str(e)}")
