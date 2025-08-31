# Deployment Guide for HunyuanVideo-Foley API

This guide will help you deploy the HunyuanVideo-Foley model to Fal.ai and Replicate.

## Prerequisites

- Python 3.11 (recommended)
- Git
- Docker (for Replicate)
- GPU with 24GB+ VRAM (for local testing)

## 1. Deploy to Fal.ai

Fal.ai provides serverless GPU infrastructure with automatic scaling.

### Step 1: Get Fal API Key

1. Sign up at [fal.ai](https://fal.ai)
2. Go to [Dashboard > API Keys](https://fal.ai/dashboard/keys)
3. Create a new API key

### Step 2: Set Environment Variable

```bash
export FAL_KEY=your_fal_api_key_here
```

### Step 3: Install Dependencies

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install fal-serverless
pip install fal-serverless
```

### Step 4: Deploy

```bash
# Option 1: Use the deployment script
python deploy_fal.py

# Option 2: Manual deployment
cd fal
fal-serverless deploy handler.py
```

### Step 5: Test Your Deployment

```python
import fal_serverless as fal

result = fal.run(
    "hunyuan-foley",
    arguments={
        "video_url": "https://example.com/video.mp4",
        "text_description": "footsteps on wooden floor",
        "num_inference_steps": 50,
        "guidance_scale": 7.5
    }
)
print(result["audio_url"])
```

## 2. Deploy to Replicate

Replicate provides container-based model hosting with versioning.

### Step 1: Get Replicate API Token

1. Sign up at [replicate.com](https://replicate.com)
2. Go to [Account > API Tokens](https://replicate.com/account/api-tokens)
3. Create a new token

### Step 2: Set Environment Variable

```bash
export REPLICATE_API_TOKEN=your_replicate_token_here
```

### Step 3: Install Cog

```bash
# macOS
brew install cog

# Linux
sudo curl -o /usr/local/bin/cog -L https://github.com/replicate/cog/releases/latest/download/cog_`uname -s`_`uname -m`
sudo chmod +x /usr/local/bin/cog
```

### Step 4: Deploy

```bash
# Option 1: Use the deployment script
python deploy_replicate.py
# Enter your Replicate username when prompted

# Option 2: Manual deployment
cd replicate
cog push r8.im/your-username/hunyuan-foley
```

### Step 5: Test Your Deployment

```python
import replicate

output = replicate.run(
    "your-username/hunyuan-foley:latest",
    input={
        "video": "https://example.com/video.mp4",
        "text_prompt": "footsteps on wooden floor",
        "num_inference_steps": 50,
        "guidance_scale": 7.5,
        "output_format": "wav"
    }
)
print(output)
```

## API Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video`/`video_url` | string | required | Video URL or base64 encoded video |
| `text_description`/`text_prompt` | string | "" | Text guidance for audio generation |
| `num_inference_steps` | int | 50 | Number of denoising steps (10-200) |
| `guidance_scale` | float | 7.5 | Guidance strength (1.0-20.0) |
| `audio_length_seconds` | float | auto | Target audio duration |
| `seed` | int | random | Random seed for reproducibility |
| `output_format` | string | "wav" | Output format (wav/mp3/flac) |

## Pricing

### Fal.ai Pricing
- Pay-per-use model
- A100 40GB GPU: ~$0.00027/second
- Typical inference: 10-30 seconds ($0.003-$0.008 per request)

### Replicate Pricing
- Pay-per-use model
- A100 40GB GPU: ~$0.00115/second
- Typical inference: 10-30 seconds ($0.012-$0.035 per request)

## Troubleshooting

### Common Issues

1. **Out of Memory Error**
   - Reduce `num_inference_steps` to 10-20
   - Use smaller video resolutions
   - Ensure GPU has 24GB+ VRAM

2. **Authentication Failed**
   - Check API key/token is correct
   - Ensure environment variables are set
   - Try logging in again

3. **Deployment Failed**
   - Check Docker is running (for Replicate)
   - Ensure you have push permissions
   - Check network connectivity

4. **Slow Generation**
   - Normal inference takes 10-30 seconds
   - First run may be slower (model loading)
   - Consider using fewer inference steps

## Support

- Fal.ai Discord: [discord.gg/fal](https://discord.gg/fal)
- Replicate Discord: [discord.gg/replicate](https://discord.gg/replicate)
- GitHub Issues: [Create an issue](https://github.com/hanishkeloth/hunyuan-foley-api/issues)

## Local Testing

Before deploying, you can test locally:

```bash
# Fal.ai local test
cd fal
fal-serverless function serve handler.py

# Replicate local test
cd replicate
cog predict -i video=@path/to/video.mp4
```

## Next Steps

1. Monitor usage in platform dashboards
2. Set up webhooks for async processing
3. Implement caching for frequently used videos
4. Add custom preprocessing/postprocessing