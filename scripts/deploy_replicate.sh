#!/bin/bash

echo "Deploying HunyuanVideo-Foley to Replicate..."

cd replicate/

if [ -z "$REPLICATE_USERNAME" ]; then
    echo "Please set REPLICATE_USERNAME environment variable"
    exit 1
fi

MODEL_NAME="hunyuan-foley"
FULL_MODEL_NAME="${REPLICATE_USERNAME}/${MODEL_NAME}"

echo "Building and pushing model to: ${FULL_MODEL_NAME}"

cog push r8.im/${FULL_MODEL_NAME}

echo "Deployment complete!"
echo ""
echo "Your model is available at:"
echo "https://replicate.com/${FULL_MODEL_NAME}"
echo ""
echo "Example usage with Python:"
echo "import replicate"
echo ""
echo "output = replicate.run("
echo "    \"${FULL_MODEL_NAME}:latest\","
echo "    input={"
echo "        \"video\": \"https://example.com/video.mp4\","
echo "        \"text_prompt\": \"footsteps on wooden floor\","
echo "        \"num_inference_steps\": 50,"
echo "        \"guidance_scale\": 7.5"
echo "    }"
echo ")"