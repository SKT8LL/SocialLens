import os
import requests
import sys

# Constants
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
HAARCASCADE_URL = "https://raw.githubusercontent.com/opencv/opencv/master/data/haarcascades/haarcascade_frontalface_default.xml"
FERPLUS_ONNX_URL = "https://github.com/onnx/models/raw/main/vision/body_analysis/emotion_ferplus/model/emotion-ferplus-8.onnx"

def download_file(url, dest_path):
    if os.path.exists(dest_path):
        print(f"✅ {os.path.basename(dest_path)} already exists.")
        return

    print(f"⬇️ Downloading {os.path.basename(dest_path)}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"✅ Downloaded {os.path.basename(dest_path)}")
    except Exception as e:
        print(f"❌ Failed to download {os.path.basename(dest_path)}: {e}")
        # Clean up partial file
        if os.path.exists(dest_path):
            os.remove(dest_path)

def main():
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        print(f"Created directory: {MODELS_DIR}")

    download_file(HAARCASCADE_URL, os.path.join(MODELS_DIR, "haarcascade_frontalface_default.xml"))
    download_file(FERPLUS_ONNX_URL, os.path.join(MODELS_DIR, "emotion-ferplus-8.onnx"))

if __name__ == "__main__":
    main()
