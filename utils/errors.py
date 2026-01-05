class SocialLensError(Exception):
    """Base exception for Social-Lens"""
    pass

class CameraError(SocialLensError):
    """Raised when camera input fails"""
    pass

class APIError(SocialLensError):
    """Raised when OpenAI API fails"""
    pass

class ProcessingError(SocialLensError):
    """Raised when Image/DeepFace processing fails"""
    pass
