import os
import tempfile
import base64
import cv2
from PIL import Image

def process_mp4_to_gif(mp4_bytes, options=None):
    if options is None:
        options = {}

    original_mp4_size = len(mp4_bytes)
    fps = int(options.get('fps', 12))
    target_width = int(options.get('width', 480))

    temp_input = None
    try:
        # Write bytes to temp file for OpenCV reader
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
            f.write(mp4_bytes)
            temp_input = f.name

        cap = cv2.VideoCapture(temp_input)
        if not cap.isOpened():
            raise Exception("Could not open MP4 video file.")

        orig_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        frame_interval = max(1, int(round(orig_fps / fps)))

        frames = []
        frame_count = 0
        height = 270
        max_frames = 80

        while len(frames) < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % frame_interval == 0:
                h, w, _ = frame.shape
                aspect_ratio = h / w
                target_height = int(round(target_width * aspect_ratio))
                height = target_height

                resized = cv2.resize(frame, (target_width, target_height), interpolation=cv2.INTER_AREA)
                rgb_frame = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb_frame)
                
                # Convert to adaptive palette for crisp and fast GIF frames
                quantized = pil_img.convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
                frames.append(quantized)

            frame_count += 1

        cap.release()

        if not frames:
            raise Exception("No valid frames extracted from video.")

        import io
        output_io = io.BytesIO()
        duration_ms = int(1000 / fps)
        
        frames[0].save(
            output_io,
            format='GIF',
            save_all=True,
            append_images=frames[1:],
            duration=duration_ms,
            loop=0,
            optimize=True
        )

        gif_bytes = output_io.getvalue()
        gif_size = len(gif_bytes)
        base64_data = base64.b64encode(gif_bytes).decode('utf-8')
        gif_base64 = f"data:image/gif;base64,{base64_data}"

        return {
            'success': True,
            'gifBase64': gif_base64,
            'gifSize': gif_size,
            'originalMp4Size': original_mp4_size,
            'dimensions': {'width': target_width, 'height': height}
        }

    finally:
        if temp_input and os.path.exists(temp_input):
            try:
                os.remove(temp_input)
            except Exception:
                pass
