#!/usr/bin/env python3
"""
Deploy HunyuanVideo-Foley to Replicate

Usage:
1. Get your Replicate API token from https://replicate.com/account/api-tokens
2. Set environment variable: export REPLICATE_API_TOKEN=your_token_here
3. Run: python deploy_replicate.py
"""

import os
import sys
import subprocess

# Check for API token
if not os.getenv("REPLICATE_API_TOKEN"):
    print("Error: REPLICATE_API_TOKEN environment variable not set")
    print("Get your token from: https://replicate.com/account/api-tokens")
    print("Then run: export REPLICATE_API_TOKEN=your_token_here")
    sys.exit(1)

print("Deploying to Replicate...")
print("Enter your Replicate username (e.g., 'hanishkeloth'):")
username = input("> ").strip()

if not username:
    print("Error: Username is required")
    sys.exit(1)

model_name = f"{username}/hunyuan-foley"

print(f"\nBuilding and pushing model to: {model_name}")
print("This may take 10-20 minutes on first deployment...")

# Navigate to replicate directory and push
os.chdir("replicate")
result = subprocess.run(
    ["cog", "push", f"r8.im/{model_name}"],
    capture_output=False,
    text=True
)

if result.returncode == 0:
    print(f"\n✅ Deployment successful!")
    print(f"\nYour model is available at: https://replicate.com/{model_name}")
    print("\nTest it with Python:")
    print(f"""
import replicate

output = replicate.run(
    "{model_name}:latest",
    input={{
        "video": "https://example.com/video.mp4",
        "text_prompt": "footsteps on wooden floor"
    }}
)
print(output)
""")
else:
    print("\n❌ Deployment failed. Please check the error messages above.")