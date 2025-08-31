import os
import sys
import subprocess
import tempfile
from pathlib import Path
from typing import Optional
import torch
import numpy as np
from cog import BasePredictor, Input, Path as CogPath
from moviepy.editor import VideoFileClip
import soundfile as sf
import json
import shutil

MODEL_CACHE = "/src/models"
MODEL_URL = "https://huggingface.co/tencent/HunyuanVideo-Foley"

class Predictor(BasePredictor):
    def setup(self) -> None:
        """Load the model into memory and setup required components"""
        
        os.makedirs(MODEL_CACHE, exist_ok=True)
        
        if not os.path.exists(f"{MODEL_CACHE}/hunyuan-foley"):
            print("Downloading HunyuanVideo-Foley model...")
            subprocess.run([
                "pget",
                "-x",
                f"{MODEL_URL}/resolve/main/pytorch_model.bin",
                f"{MODEL_CACHE}/hunyuan-foley/"
            ], check=True)
            
            subprocess.run([
                "pget",
                "-x", 
                f"{MODEL_URL}/resolve/main/config.json",
                f"{MODEL_CACHE}/hunyuan-foley/"
            ], check=True)
        
        sys.path.append(f"{MODEL_CACHE}/hunyuan-foley")
        
        try:
            from hunyuan_foley import HunyuanFoleyModel
            self.model_class = HunyuanFoleyModel
        except ImportError:
            from transformers import AutoModel
            self.model_class = AutoModel
        
        self.model = self.model_class.from_pretrained(
            f"{MODEL_CACHE}/hunyuan-foley",
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True,
            use_safetensors=True
        )
        
        if torch.cuda.is_available():
            self.model = self.model.cuda()
            self.device = "cuda"
        else:
            self.device = "cpu"
        
        self.model.eval()

    def predict(
        self,
        video: CogPath = Input(
            description="Input video file for Foley audio generation"
        ),
        text_prompt: str = Input(
            description="Text description to guide audio generation",
            default=""
        ),
        num_inference_steps: int = Input(
            description="Number of denoising steps",
            default=50,
            ge=10,
            le=200
        ),
        guidance_scale: float = Input(
            description="Guidance scale for generation",
            default=7.5,
            ge=1.0,
            le=20.0
        ),
        audio_length_seconds: Optional[float] = Input(
            description="Target audio length in seconds (auto-detect from video if not specified)",
            default=None,
            ge=0.5,
            le=60.0
        ),
        seed: Optional[int] = Input(
            description="Random seed for reproducibility",
            default=None
        ),
        output_format: str = Input(
            description="Output audio format",
            default="wav",
            choices=["wav", "mp3", "flac"]
        ),
        sample_rate: int = Input(
            description="Output audio sample rate",
            default=48000,
            choices=[16000, 22050, 44100, 48000]
        )
    ) -> CogPath:
        """Generate Foley audio for the input video"""
        
        if seed is not None:
            torch.manual_seed(seed)
            torch.cuda.manual_seed_all(seed)
            np.random.seed(seed)
        
        video_clip = VideoFileClip(str(video))
        
        if audio_length_seconds is None:
            audio_length_seconds = video_clip.duration
        
        print(f"Processing video: duration={video_clip.duration}s, fps={video_clip.fps}")
        
        video_frames = []
        frame_count = 0
        for frame in video_clip.iter_frames(fps=video_clip.fps):
            video_frames.append(frame)
            frame_count += 1
            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames...")
        
        video_frames = np.array(video_frames)
        print(f"Total frames extracted: {len(video_frames)}")
        
        video_tensor = torch.from_numpy(video_frames).float()
        video_tensor = video_tensor.permute(0, 3, 1, 2)
        video_tensor = video_tensor / 255.0
        
        if self.device == "cuda":
            video_tensor = video_tensor.cuda()
        
        generation_params = {
            "video": video_tensor,
            "text": text_prompt if text_prompt else None,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
            "audio_length_seconds": audio_length_seconds,
        }
        
        print("Generating Foley audio...")
        with torch.no_grad():
            if hasattr(self.model, 'generate_foley'):
                generated_audio = self.model.generate_foley(**generation_params)
            elif hasattr(self.model, 'generate'):
                generated_audio = self.model.generate(**generation_params)
            else:
                generated_audio = self.model(**generation_params)
        
        if isinstance(generated_audio, dict):
            audio_array = generated_audio.get('audio', generated_audio.get('waveform'))
        else:
            audio_array = generated_audio
        
        if torch.is_tensor(audio_array):
            audio_array = audio_array.cpu().numpy()
        
        if audio_array.ndim == 3:
            audio_array = audio_array.squeeze(0)
        if audio_array.ndim == 2 and audio_array.shape[0] == 1:
            audio_array = audio_array.squeeze(0)
        
        audio_array = np.clip(audio_array, -1.0, 1.0)
        
        output_path = f"/tmp/foley_output.{output_format}"
        
        sf.write(
            output_path,
            audio_array,
            samplerate=sample_rate,
            format=output_format.upper()
        )
        
        video_clip.close()
        
        print(f"Audio generation complete: {output_path}")
        print(f"Audio shape: {audio_array.shape}, Sample rate: {sample_rate}Hz")
        
        return CogPath(output_path)