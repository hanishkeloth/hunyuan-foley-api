# hunyuan-foley-api

API implementations for Tencent's HunyuanVideo-Foley model on Fal.ai and Replicate platforms.

## Overview

HunyuanVideo-Foley generates high-quality, synchronized Foley audio (sound effects) for video content. This repository provides ready-to-deploy API implementations for:

- **Fal.ai**: Serverless GPU deployment with automatic scaling
- **Replicate**: Container-based deployment with Cog

## Features

- 🎬 Video-to-audio Foley generation
- 🎯 Text-guided audio synthesis
- 🔊 48kHz high-fidelity audio output
- ⚡ GPU-accelerated inference
- 🔄 Multiple output formats (WAV, MP3, FLAC)

## Quick Start

### Deploy to Fal.ai

```bash
chmod +x scripts/deploy_fal.sh
./scripts/deploy_fal.sh
```

### Deploy to Replicate

```bash
export REPLICATE_USERNAME=your-username
chmod +x scripts/deploy_replicate.sh
./scripts/deploy_replicate.sh
```

## API Usage

### Fal.ai
```python
import requests

response = requests.post(
    "https://fal.run/hunyuan-foley/generate-foley",
    headers={"Authorization": "Bearer YOUR_FAL_KEY"},
    json={
        "video_url": "https://example.com/video.mp4",
        "text_description": "footsteps on wooden floor"
    }
)
```

### Replicate
```python
import replicate

output = replicate.run(
    "your-username/hunyuan-foley:latest",
    input={
        "video": "https://example.com/video.mp4",
        "text_prompt": "footsteps on wooden floor"
    }
)
```

## License

MIT License