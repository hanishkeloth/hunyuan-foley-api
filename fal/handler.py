import fal_serverless as fal
import torch
import tempfile
import os
from pathlib import Path
import subprocess
from typing import Optional
import json
import base64
from io import BytesIO
import requests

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
        "huggingface_hub",
        "scipy"
    ],
    machine_type="GPU-A100-40GB",
    keep_warm=0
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
    
    # First, install and clone the HunyuanVideo-Foley repository
    os.system("git clone https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley /tmp/hunyuan-foley")
    os.system("cd /tmp/hunyuan-foley && pip install -r requirements.txt")
    
    # Download model weights
    os.system("huggingface-cli download tencent/HunyuanVideo-Foley --local-dir /tmp/hunyuan-model")
    
    import sys
    sys.path.insert(0, "/tmp/hunyuan-foley")
    
    from moviepy.editor import VideoFileClip
    import soundfile as sf
    import numpy as np
    
    if seed is not None:
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Download video
        if video_url.startswith("data:"):
            video_data = base64.b64decode(video_url.split(",")[1])
            video_path = temp_path / "input_video.mp4"
            with open(video_path, "wb") as f:
                f.write(video_data)
        else:
            video_path = temp_path / "input_video.mp4"
            response = requests.get(video_url)
            with open(video_path, "wb") as f:
                f.write(response.content)
        
        # Process video
        video_clip = VideoFileClip(str(video_path))
        if audio_length_seconds is None:
            audio_length_seconds = video_clip.duration
        
        # Run inference using the model's inference script
        output_path = temp_path / f"foley_audio.{output_format}"
        
        # Import and run the model
        from inference import main as run_inference
        
        # Generate audio
        generated_audio = run_inference(
            video_path=str(video_path),
            text_prompt=text_description,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            model_path="/tmp/hunyuan-model"
        )
        
        # Save audio
        sf.write(
            str(output_path),
            generated_audio,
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