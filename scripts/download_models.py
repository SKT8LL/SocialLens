import os
import sys

def download_deepface_models():
    """
    Force download of DeepFace weights to avoid runtime downloads.
    """
    try:
        print("Attempting to download DeepFace models...")
        # Check if deepface is available
        import deepface
        from deepface import DeepFace
        
        # This function call normally triggers weight download if not present
        # We target 'Emotion' model as it is relevant to the project context (even if currently unused in core)
        model = DeepFace.build_model("Emotion")
        print("Successfully loaded/downloaded DeepFace Emotion model.")
        
    except ImportError:
        print("DeepFace not installed or not found. Skipping download.")
    except Exception as e:
        print(f"Error during model download: {e}")
        # We don't exit with error because the app might rely on ONNX primarily
        # and this is just a 'best effort' pre-download.
        pass

if __name__ == "__main__":
    download_deepface_models()
