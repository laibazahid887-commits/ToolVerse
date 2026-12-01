import io
import zipfile
import base64
from PIL import Image

def process_favicon_generator(image_bytes: bytes, options: dict = None) -> dict:
    """
    Generates a full Favicon package including:
    1. Multi-resolution favicon.ico (16x16, 32x32, 48x48)
    2. Individual PNG icons (16x16, 32x32, 48x48, 180x180 Apple Touch, 192x192 Android, 512x512 PWA)
    3. site.webmanifest
    4. ZIP bundle containing all files
    """
    if not options:
        options = {}

    try:
        original_size = len(image_bytes)
        img = Image.open(io.BytesIO(image_bytes))

        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        # Defined icon specifications
        icon_specs = [
            {"name": "favicon-16x16.png", "label": "Favicon Small", "width": 16, "height": 16},
            {"name": "favicon-32x32.png", "label": "Favicon Standard", "width": 32, "height": 32},
            {"name": "favicon-48x48.png", "label": "Favicon Medium", "width": 48, "height": 48},
            {"name": "apple-touch-icon.png", "label": "Apple Touch Icon", "width": 180, "height": 180},
            {"name": "android-chrome-192x192.png", "label": "Android Chrome", "width": 192, "height": 192},
            {"name": "android-chrome-512x512.png", "label": "PWA Splash Icon", "width": 512, "height": 512},
        ]

        generated_items = []
        files_for_zip = {}

        # 1. Generate ICO file (16, 32, 48)
        ico_io = io.BytesIO()
        img.save(ico_io, format='ICO', sizes=[(16,16), (32,32), (48,48)])
        ico_bytes = ico_io.getvalue()
        files_for_zip["favicon.ico"] = ico_bytes
        
        ico_b64 = f"data:image/x-icon;base64,{base64.b64encode(ico_bytes).decode('utf-8')}"
        generated_items.append({
            "name": "favicon.ico",
            "label": "Windows & Browser ICO",
            "dimensions": "16x16, 32x32, 48x48",
            "sizeBytes": len(ico_bytes),
            "base64": ico_b64
        })

        # 2. Generate individual PNG sizes
        for spec in icon_specs:
            resized_img = img.resize((spec["width"], spec["height"]), Image.Resampling.LANCZOS)
            png_io = io.BytesIO()
            resized_img.save(png_io, format='PNG', optimize=True)
            png_bytes = png_io.getvalue()
            
            files_for_zip[spec["name"]] = png_bytes
            png_b64 = f"data:image/png;base64,{base64.b64encode(png_bytes).decode('utf-8')}"
            
            generated_items.append({
                "name": spec["name"],
                "label": spec["label"],
                "dimensions": f"{spec['width']}×{spec['height']} px",
                "sizeBytes": len(png_bytes),
                "base64": png_b64
            })

        # 3. Create site.webmanifest
        webmanifest_content = """{
    "name": "App",
    "short_name": "App",
    "icons": [
        {
            "src": "/android-chrome-192x192.png",
            "sizes": "192x192",
            "type": "image/png"
        },
        {
            "src": "/android-chrome-512x512.png",
            "sizes": "512x512",
            "type": "image/png"
        }
    ],
    "theme_color": "#ffffff",
    "background_color": "#ffffff",
    "display": "standalone"
}"""
        files_for_zip["site.webmanifest"] = webmanifest_content.encode('utf-8')

        # 4. Build ZIP file in memory
        zip_io = io.BytesIO()
        with zipfile.ZipFile(zip_io, 'w', zipfile.ZIP_DEFLATED) as zf:
            for filename, file_data in files_for_zip.items():
                zf.writestr(filename, file_data)

        zip_bytes = zip_io.getvalue()
        zip_b64 = f"data:application/zip;base64,{base64.b64encode(zip_bytes).decode('utf-8')}"

        return {
            'success': True,
            'zipBase64': zip_b64,
            'zipSize': len(zip_bytes),
            'origSize': original_size,
            'icoBase64': ico_b64,
            'items': generated_items,
            'totalIcons': len(generated_items)
        }
    except Exception as e:
        raise ValueError(f"Favicon package generation failed: {str(e)}")
