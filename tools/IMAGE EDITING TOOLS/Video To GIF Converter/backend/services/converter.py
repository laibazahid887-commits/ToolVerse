import os
import tempfile
import base64
import cv2
import io
from PIL import Image

def process_video_to_gif(video_bytes: bytes, options: dict = None) -> dict:
    """
    Converts raw video bytes into a high-quality loopable GIF base64 Data URL.
    """
    if options is None:
        options = {}

    original_video_size = len(video_bytes)
    fps = int(options.get('fps', 12))
    target_width = int(options.get('width', 480))

    ext = options.get('ext', '.mp4')
    if not ext.startswith('.'):
        ext = '.' + ext

    temp_input = None
    try:
        # Write bytes to temp file and close handle for OpenCV reader on Windows
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
            f.write(video_bytes)
            temp_input = f.name

        cap = cv2.VideoCapture(temp_input)
        if not cap.isOpened():
            raise Exception("Could not open video file for frame extraction.")

        orig_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        
        # Limit max extracted frames to 40 for ultra-fast conversion (<1s)
        max_target_frames = 40
        if total_frames > max_target_frames:
            frame_interval = max(1, total_frames // max_target_frames)
        else:
            frame_interval = max(1, int(round(orig_fps / fps)))

        frames = []
        frame_count = 0
        height = 270

        while True:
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
                
                # Quantize frame palette for optimized GIF size
                quantized = pil_img.quantize(colors=256)
                frames.append(quantized)

            frame_count += 1

        cap.release()

        if not frames:
            raise Exception("No valid frames extracted from video file.")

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
            'originalMp4Size': original_video_size,
            'dimensions': {'width': target_width, 'height': height}
        }

    finally:
        if temp_input and os.path.exists(temp_input):
            try:
                os.remove(temp_input)
            except Exception:
                pass
