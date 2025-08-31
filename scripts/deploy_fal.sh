#!/bin/bash

echo "Deploying HunyuanVideo-Foley to Fal.ai..."

cd fal/

fal-serverless auth login

fal-serverless function deploy \
  --name hunyuan-foley \
  --handler handler.py \
  --runtime python3.10 \
  --machine-type GPU-A100 \
  --keep-warm 1

echo "Deployment complete!"
echo "Your API endpoint is available at:"
echo "https://fal.run/hunyuan-foley/generate-foley"

echo ""
echo "Example usage:"
echo 'curl -X POST "https://fal.run/hunyuan-foley/generate-foley" \'
echo '  -H "Authorization: Bearer YOUR_FAL_KEY" \'
echo '  -H "Content-Type: application/json" \'
echo '  -d "{"video_url": "https://example.com/video.mp4", "text_description": "footsteps on wooden floor"}"'