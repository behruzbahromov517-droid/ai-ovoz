import os
import subprocess


class VideoService:
    async def create_slideshow(self, image_path: str, audio_path: str | None, output_path: str, duration: int = 8) -> str:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        cmd = ["ffmpeg", "-y", "-loop", "1", "-i", image_path]
        if audio_path and os.path.exists(audio_path):
            cmd += ["-i", audio_path, "-shortest"]
        cmd += ["-t", str(duration), "-vf", "scale=1080:1080,fade=t=in:st=0:d=1,zoompan=z='min(zoom+0.0015,1.08)':d=200:s=1080x1080", "-c:v", "libx264", "-pix_fmt", "yuv420p"]
        if audio_path and os.path.exists(audio_path):
            cmd += ["-c:a", "aac"]
        cmd += [output_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(result.stderr[-2000:] or "FFmpeg video yaratishda xato berdi")
        return output_path
