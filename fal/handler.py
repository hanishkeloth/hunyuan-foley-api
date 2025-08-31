import fal_serverless as fal
from fal_serverless import cached_download
import torch
import tempfile
import os
from pathlib import Path
import subprocess
from typing import Optional
import json
import base64
from io import BytesIO
from moviepy.editor import VideoFileClip
import soundfile as sf

@fal.cached
def load_model():
    """Load the HunyuanVideo-Foley model with caching"""
    import sys
    
    model_path = cached_download(
        url="https://huggingface.co/tencent/HunyuanVideo-Foley/resolve/main/",
        name="hunyuan-foley-model"
    )
    
    sys.path.append(str(model_path))
    
    from hunyuan_foley import HunyuanFoleyModel
    
    model = HunyuanFoleyModel.from_pretrained(
        model_path,
        torch_dtype=torch.float16,
        use_safetensors=True
    )
    
    if torch.cuda.is_available():
        model = model.cuda()
    
    return model

@fal.function(
    requirements=[
        "torch>=2.0.0",
        "torchvision",
        "torchaudio",
        "transformers>=4.35.0",
        "diffusers>=0.24.0",
        "accelerate",
        "einops",
        "omegaconf",
        "moviepy",
        "librosa",
        "soundfile",
        "numpy",
        "pillow",
        "opencv-python",
        "huggingface_hub"
    ],
    machine_type="GPU-A100",
    keep_warm=1
)
def generate_foley(
    video_url: str,
    text_description: str = "",
    num_inference_steps: int = 50,
    guidance_scale: float = 7.5,
    audio_length_seconds: Optional[float] = None,
    seed: Optional[int] = None,
    output_format: str = "wav"
) -> dict:
    """
    Generate Foley audio for a video using HunyuanVideo-Foley model
    
    Args:
        video_url: URL or base64 encoded video
        text_description: Optional text description for guidance
        num_inference_steps: Number of denoising steps
        guidance_scale: Guidance scale for generation
        audio_length_seconds: Target audio length (auto-detected from video if None)
        seed: Random seed for reproducibility
        output_format: Output audio format (wav, mp3)
    
    Returns:
        Dictionary with generated audio URL and metadata
    """
    
    model = load_model()
    
    if seed is not None:
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        if video_url.startswith("data:"):
            video_data = base64.b64decode(video_url.split(",")[1])
            video_path = temp_path / "input_video.mp4"
            with open(video_path, "wb") as f:
                f.write(video_data)
        else:
            video_path = cached_download(video_url, name="input_video.mp4")
        
        video_clip = VideoFileClip(str(video_path))
        if audio_length_seconds is None:
            audio_length_seconds = video_clip.duration
        
        video_frames = []
        for frame in video_clip.iter_frames(fps=video_clip.fps):
            video_frames.append(frame)
        
        generation_params = {
            "video_frames": video_frames,
            "text_prompt": text_description,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
            "audio_length_seconds": audio_length_seconds,
        }
        
        with torch.no_grad():
            generated_audio = model.generate(**generation_params)
        
        output_path = temp_path / f"foley_audio.{output_format}"
        
        sf.write(
            str(output_path),
            generated_audio.cpu().numpy(),
            samplerate=48000,
            format=output_format.upper()
        )
        
        with open(output_path, "rb") as f:
            audio_bytes = f.read()
        
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        video_clip.close()
        
        return {
            "audio_url": f"data:audio/{output_format};base64,{audio_base64}",
            "audio_format": output_format,
            "sample_rate": 48000,
            "duration_seconds": audio_length_seconds,
            "metadata": {
                "model": "HunyuanVideo-Foley",
                "num_inference_steps": num_inference_steps,
                "guidance_scale": guidance_scale,
                "text_prompt": text_description
            }
        }

@fal.endpoint("/generate-foley")
def endpoint(request: dict) -> dict:
    """Main API endpoint for Foley generation"""
    return generate_foley(**request)