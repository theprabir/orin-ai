import requests
import urllib.parse
import os
from pathlib import Path
from datetime import datetime

IMAGES_DIR = Path("media/generated_images")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

def _timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def generate_image(parameters: dict) -> str:
    prompt  = parameters.get("prompt", "").strip()
    width   = parameters.get("width", 1024)
    height  = parameters.get("height", 1024)
    model   = parameters.get("model", "flux")  # flux is best quality

    if not prompt:
        return "No image prompt provided."

    try:
        # encode prompt for URL
        encoded = urllib.parse.quote(prompt)
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width={width}&height={height}&model={model}&nologo=true"
        )

        print(f"[Orin] Generating image: {prompt}")
        response = requests.get(url, timeout=60)

        if response.status_code != 200:
            return f"Image generation failed: HTTP {response.status_code}"

        # save image
        filename  = f"generated_{_timestamp()}.jpg"
        save_path = IMAGES_DIR / filename

        save_path.write_bytes(response.content)
        print(f"[Orin] Image saved: {save_path}")

        # open immediately after saving
        os.startfile(str(save_path))

        return f"Image generated and opened, Boss. Saved at {save_path}"

    except requests.exceptions.Timeout:
        return "Image generation timed out. Try a simpler prompt."
    except Exception as e:
        return f"Image generation failed: {str(e)}"


def handle_image_generation(parameters: dict) -> str:
    action = parameters.get("action", "generate").strip().lower()

    if action == "generate":
        return generate_image(parameters)

    return f"Unknown image generation action: {action}"