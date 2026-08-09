"""
Agent 2: Image Preprocessing Module
Handles image validation, preprocessing, and background removal
"""

import logging
from typing import Tuple, Optional, Union
from PIL import Image, ImageOps
import numpy as np

logger = logging.getLogger(__name__)


def validate_image(image: Union[Image.Image, dict, str]) -> Tuple[bool, str]:
    """
    Validate input image
    
    Args:
        image: PIL Image, Gradio dict, or file path
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        if image is None:
            return False, "No image provided"
        
        # Convert to PIL Image if needed
        if isinstance(image, dict):
            if 'path' in image:
                img = Image.open(image['path'])
            elif 'data' in image:
                img = Image.fromarray(image['data'])
            else:
                return False, "Invalid image format"
        elif isinstance(image, str):
            img = Image.open(image)
        elif isinstance(image, Image.Image):
            img = image
        else:
            return False, f"Unsupported image type: {type(image)}"
        
        # Check image mode
        if img.mode not in ['RGB', 'RGBA', 'L']:
            return False, f"Unsupported image mode: {img.mode}"
        
        # Check minimum size
        if img.width < 64 or img.height < 64:
            return False, f"Image too small: {img.width}x{img.height}"
        
        # Check maximum size (prevent memory issues)
        if img.width > 4096 or img.height > 4096:
            return False, f"Image too large: {img.width}x{img.height}"
        
        return True, ""
        
    except Exception as e:
        logger.error(f"Image validation error: {e}")
        return False, f"Validation failed: {str(e)}"


def preprocess_image(
    image: Union[Image.Image, dict, str],
    resolution: int = 512,
    maintain_aspect: bool = True
) -> Image.Image:
    """
    Preprocess image for generation
    
    Args:
        image: Input image
        resolution: Target resolution (square)
        maintain_aspect: Whether to maintain aspect ratio
        
    Returns:
        Preprocessed PIL Image
    """
    # Validate first
    is_valid, error = validate_image(image)
    if not is_valid:
        logger.warning(f"Image validation warning: {error}")
        # Try to continue anyway
    
    # Convert to PIL Image
    if isinstance(image, dict):
        if 'path' in image:
            img = Image.open(image['path']).convert('RGB')
        elif 'data' in image:
            img = Image.fromarray(image['data']).convert('RGB')
        else:
            raise ValueError("Invalid image format")
    elif isinstance(image, str):
        img = Image.open(image).convert('RGB')
    elif isinstance(image, Image.Image):
        img = image.convert('RGB')
    else:
        raise TypeError(f"Unsupported image type: {type(image)}")
    
    # Resize to target resolution
    if maintain_aspect:
        # Fit within square while maintaining aspect ratio
        img = ImageOps.fit(img, (resolution, resolution), method=Image.LANCZOS)
    else:
        # Stretch to fill square
        img = img.resize((resolution, resolution), Image.LANCZOS)
    
    # Ensure RGB mode
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    logger.info(f"Preprocessed image: {img.width}x{img.height}, mode={img.mode}")
    return img


def remove_background(
    image: Image.Image,
    auto: bool = True
) -> Image.Image:
    """
    Remove background from image
    
    Args:
        image: Input RGB image
        auto: If True, only remove if confident; otherwise always try
        
    Returns:
        RGBA image with transparent background (or original if failed)
    """
    try:
        # Try to use rembg if available
        try:
            from rembg import remove
            
            # Convert to bytes for rembg
            img_bytes = image.tobytes()
            
            # Remove background
            result = remove(image)
            
            # Check if result has alpha channel
            if result.mode == 'RGBA':
                # Check alpha channel significance
                alpha_channel = result.split()[3]
                alpha_mean = np.array(alpha_channel).mean()
                
                # If mostly opaque, might have failed
                if alpha_mean > 250 and auto:
                    logger.info("Background removal had low confidence, keeping original")
                    return image.convert('RGBA')
                
                logger.info("Background removed successfully")
                return result
            else:
                logger.warning("Background removal did not produce alpha channel")
                return image.convert('RGBA')
                
        except ImportError:
            logger.warning("rembg not available, skipping background removal")
            return image.convert('RGBA')
        except Exception as e:
            logger.warning(f"Background removal failed: {e}")
            if auto:
                return image.convert('RGBA')
            else:
                raise
                
    except Exception as e:
        logger.error(f"Background removal error: {e}")
        # Return original with alpha channel
        return image.convert('RGBA')


def detect_face_landmarks(image: Image.Image) -> Optional[dict]:
    """
    Detect face landmarks using MediaPipe
    
    Args:
        image: Input image
        
    Returns:
        Dictionary with landmark data or None if not found
    """
    try:
        import mediapipe as mp
        import cv2
        import numpy as np
        
        # Convert PIL to OpenCV format
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Initialize MediaPipe Face Mesh
        mp_face_mesh = mp.solutions.face_mesh
        face_mesh = mp_face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5
        )
        
        # Detect landmarks
        results = face_mesh.process(img_cv)
        
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0]
            
            # Extract key points
            height, width = img_cv.shape[:2]
            key_points = {}
            
            # Get some key landmark indices
            # Nose tip: 1
            # Left eye center: 468
            # Right eye center: 473
            # Mouth left: 61
            # Mouth right: 291
            # Mouth top: 0
            # Mouth bottom: 17
            
            landmark_indices = {
                'nose_tip': 1,
                'left_eye': 468,
                'right_eye': 473,
                'mouth_left': 61,
                'mouth_right': 291,
                'mouth_top': 0,
                'mouth_bottom': 17
            }
            
            for name, idx in landmark_indices.items():
                if idx < len(landmarks.landmark):
                    point = landmarks.landmark[idx]
                    key_points[name] = {
                        'x': int(point.x * width),
                        'y': int(point.y * height),
                        'z': point.z
                    }
            
            face_mesh.close()
            
            logger.info(f"Detected {len(key_points)} facial landmarks")
            return {
                'landmarks': key_points,
                'face_detected': True,
                'confidence': 0.9  # Simplified
            }
        else:
            face_mesh.close()
            logger.info("No face detected")
            return None
            
    except ImportError:
        logger.warning("MediaPipe not available for face detection")
        return None
    except Exception as e:
        logger.error(f"Face detection error: {e}")
        return None


def create_mask_from_landmarks(
    image: Image.Image,
    landmarks: dict
) -> Optional[Image.Image]:
    """
    Create a mask from facial landmarks
    
    Args:
        image: Base image
        landmarks: Landmark dictionary from detect_face_landmarks
        
    Returns:
        Binary mask image or None
    """
    if not landmarks or 'landmarks' not in landmarks:
        return None
    
    try:
        import numpy as np
        import cv2
        
        # Create blank mask
        mask = np.zeros((image.height, image.width), dtype=np.uint8)
        
        # Get landmark points
        points = landmarks['landmarks']
        
        # Create convex hull around facial features
        hull_points = []
        for key, point in points.items():
            hull_points.append([point['x'], point['y']])
        
        hull_points = np.array(hull_points, dtype=np.int32)
        
        # Draw filled polygon
        if len(hull_points) >= 3:
            cv2.fillConvexPoly(mask, hull_points, 255)
        
        # Convert to PIL
        mask_pil = Image.fromarray(mask)
        
        logger.info("Created facial mask from landmarks")
        return mask_pil
        
    except Exception as e:
        logger.error(f"Mask creation error: {e}")
        return None


def enhance_for_emoji(
    image: Image.Image,
    strength: float = 0.5
) -> Image.Image:
    """
    Enhance image characteristics for emoji style
    
    Args:
        image: Input image
        strength: Enhancement strength (0.0 to 1.0)
        
    Returns:
        Enhanced image
    """
    try:
        from PIL import ImageEnhance
        
        # Apply enhancements
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.0 + strength * 0.5)
        
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(1.0 + strength * 0.3)
        
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.0 + strength * 0.4)
        
        logger.info(f"Applied emoji enhancement with strength {strength}")
        return image
        
    except Exception as e:
        logger.error(f"Enhancement error: {e}")
        return image


def resize_for_telegram(
    image: Image.Image,
    target_size: int = 512
) -> Image.Image:
    """
    Resize image for Telegram sticker requirements
    
    Args:
        image: Input image
        target_size: Target size (Telegram recommends 512x512)
        
    Returns:
        Resized image
    """
    # Ensure square
    if image.width != image.height:
        # Center crop to square
        size = min(image.width, image.height)
        left = (image.width - size) // 2
        top = (image.height - size) // 2
        image = image.crop((left, top, left + size, top + size))
    
    # Resize to target
    image = image.resize((target_size, target_size), Image.LANCZOS)
    
    # Ensure PNG format compatible
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    logger.info(f"Resized for Telegram: {target_size}x{target_size}")
    return image
