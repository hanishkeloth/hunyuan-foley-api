#!/usr/bin/env python3
"""
Deploy HunyuanVideo-Foley to Fal.ai

Usage:
1. Get your Fal API key from https://fal.ai/dashboard/keys
2. Set environment variable: export FAL_KEY=your_key_here
3. Run: python deploy_fal.py
"""

import os
import sys

# Check for API key
if not os.getenv("FAL_KEY"):
    print("Error: FAL_KEY environment variable not set")
    print("Get your key from: https://fal.ai/dashboard/keys")
    print("Then run: export FAL_KEY=your_key_here")
    sys.exit(1)

print("Deploying to Fal.ai...")
print("Note: First deployment may take 10-15 minutes to build the environment")

# Deploy the function
os.system("cd fal && fal-serverless deploy handler.py")

print("\n✅ Deployment complete!")
print("\nYour API is now available. Test it with:")
print("""
import fal_serverless as fal

result = fal.run(
    "hunyuan-foley",
    arguments={
        "video_url": "https://example.com/video.mp4",
        "text_description": "footsteps on wooden floor"
    }
)
print(result)
""")