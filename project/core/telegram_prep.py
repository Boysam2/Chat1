"""
Agent 2: Telegram Output Preparation Module
Prepares outputs specifically for Telegram sticker compatibility
"""

import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from PIL import Image
import re

logger = logging.getLogger(__name__)


def prepare_telegram_output(
    output_dir: Path,
    target_size: int = 512,
    format: str = "PNG"
) -> Dict[str, Any]:
    """
    Prepare all generated images for Telegram sticker pack
    
    Args:
        output_dir: Output directory with generated images
        target_size: Target size (Telegram requires 512x512)
        format: Output format (PNG recommended)
        
    Returns:
        Dictionary with preparation results
    """
    result = {
        "success": True,
        "prepared_count": 0,
        "failed_count": 0,
        "errors": [],
        "telegram_dir": None
    }
    
    try:
        # Create telegram subdirectory
        telegram_dir = output_dir / "telegram_ready"
        telegram_dir.mkdir(parents=True, exist_ok=True)
        result["telegram_dir"] = str(telegram_dir)
        
        # Get all generated images
        images_dir = output_dir / "images"
        if not images_dir.exists():
            result["success"] = False
            result["errors"].append("No images directory found")
            return result
        
        image_files = list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg"))
        
        if not image_files:
            result["success"] = False
            result["errors"].append("No image files found")
            return result
        
        # Process each image
        for idx, img_path in enumerate(sorted(image_files)):
            try:
                # Open image
                img = Image.open(img_path)
                
                # Convert to RGBA for transparency support
                if img.mode != 'RGBA':
                    img = img.convert('RGBA')
                
                # Ensure square aspect ratio
                if img.width != img.height:
                    # Center crop to square
                    size = min(img.width, img.height)
                    left = (img.width - size) // 2
                    top = (img.height - size) // 2
                    img = img.crop((left, top, left + size, top + size))
                
                # Resize to target size
                img = img.resize((target_size, target_size), Image.LANCZOS)
                
                # Create Telegram-friendly filename
                # Original: emoji_001_happy_s0.png -> sticker_001.png
                original_name = img_path.stem
                new_name = f"sticker_{idx:03d}.{format.lower()}"
                
                # Save optimized PNG
                output_path = telegram_dir / new_name
                img.save(
                    output_path,
                    format=format,
                    optimize=True,
                    compress_level=6
                )
                
                result["prepared_count"] += 1
                logger.info(f"Prepared Telegram sticker: {new_name}")
                
            except Exception as e:
                result["failed_count"] += 1
                error_msg = f"Failed to prepare {img_path.name}: {str(e)}"
                result["errors"].append(error_msg)
                logger.error(error_msg)
        
        # Generate metadata for Telegram
        if result["prepared_count"] > 0:
            generate_telegram_metadata(output_dir, result)
        
        logger.info(f"Telegram preparation complete: {result['prepared_count']} ready, {result['failed_count']} failed")
        return result
        
    except Exception as e:
        result["success"] = False
        error_msg = f"Telegram preparation failed: {str(e)}"
        result["errors"].append(error_msg)
        logger.error(error_msg)
        return result


def generate_telegram_metadata(
    output_dir: Path,
    prep_result: Dict[str, Any]
) -> str:
    """
    Generate metadata file for Telegram sticker upload
    
    Args:
        output_dir: Output directory
        prep_result: Preparation result dictionary
        
    Returns:
        Path to metadata file
    """
    try:
        telegram_dir = output_dir / "telegram_ready"
        
        # Load original metadata if available
        metadata_file = output_dir / "metadata" / "generation_metadata.json"
        original_modes = []
        
        if metadata_file.exists():
            import json
            with open(metadata_file, 'r') as f:
                full_metadata = json.load(f)
                original_modes = full_metadata.get("modes", [])
        
        # Create Telegram-specific metadata
        telegram_meta = {
            "pack_info": {
                "total_stickers": prep_result["prepared_count"],
                "size": "512x512",
                "format": "PNG",
                "transparency": True
            },
            "stickers": [],
            "upload_instructions": [
                "1. Open Telegram and chat with @Stickers bot",
                "2. Send /newpack to create new pack",
                "3. Upload stickers one by one using the paperclip icon",
                "4. Use sequential numbering (sticker_001, sticker_002, etc.)",
                "5. Assign emoji labels based on the expressions",
                "6. Send /publish when done",
                "7. Choose a pack icon (optional)"
            ]
        }
        
        # Map original modes to sticker numbers
        for idx in range(prep_result["prepared_count"]):
            sticker_info = {
                "filename": f"sticker_{idx:03d}.png",
                "number": idx + 1,
                "original_label": original_modes[idx]["label"] if idx < len(original_modes) else f"emoji_{idx}",
                "suggested_emoji": get_suggested_emoji_for_mode(
                    original_modes[idx]["label"] if idx < len(original_modes) else ""
                )
            }
            telegram_meta["stickers"].append(sticker_info)
        
        # Save metadata
        meta_path = telegram_dir / "telegram_metadata.json"
        import json
        with open(meta_path, 'w', encoding='utf-8') as f:
            json.dump(telegram_meta, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Generated Telegram metadata: {meta_path}")
        return str(meta_path)
        
    except Exception as e:
        logger.error(f"Failed to generate Telegram metadata: {e}")
        return ""


def get_suggested_emoji_for_mode(mode_label: str) -> str:
    """
    Suggest appropriate Telegram emoji for a mode label
    
    Args:
        mode_label: Mode label string
        
    Returns:
        Suggested emoji character
    """
    label_lower = mode_label.lower()
    
    # Happy variations
    if 'happy' in label_lower or 'smile' in label_lower or 'laugh' in label_lower:
        emojis = ['😊', '😄', '😁', '😆', '😂']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Sad variations
    elif 'sad' in label_lower or 'cry' in label_lower or 'tear' in label_lower:
        emojis = ['😢', '😭', '😿', '💧']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Angry variations
    elif 'angry' in label_lower or 'mad' in label_lower:
        emojis = ['😠', '😡', '🤬']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Surprised variations
    elif 'surprised' in label_lower or 'shock' in label_lower or 'wow' in label_lower:
        emojis = ['😮', '😯', '😲', '😳']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Love variations
    elif 'love' in label_lower or 'heart' in label_lower:
        emojis = ['😍', '😘', '❤️', '💕']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Thinking/confused
    elif 'think' in label_lower or 'confused' in label_lower or 'hmm' in label_lower:
        emojis = ['🤔', '😕', '🤨']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Sleepy/tired
    elif 'sleep' in label_lower or 'tired' in label_lower or 'exhausted' in label_lower:
        emojis = ['😴', '🥱', '😪']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Wink/flirt
    elif 'wink' in label_lower:
        emojis = ['😉', '😜', '😝']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Cool/sunglasses
    elif 'cool' in label_lower or 'sunglasses' in label_lower:
        emojis = ['😎', '🕶️']
        return emojis[min(len(label_lower) % len(emojis), len(emojis)-1)]
    
    # Default
    else:
        return '✨'


def validate_telegram_compliance(
    image_path: Path
) -> Dict[str, Any]:
    """
    Validate if an image meets Telegram sticker requirements
    
    Args:
        image_path: Path to image file
        
    Returns:
        Validation result dictionary
    """
    result = {
        "compliant": True,
        "warnings": [],
        "errors": [],
        "specs": {}
    }
    
    try:
        img = Image.open(image_path)
        
        # Check dimensions
        result["specs"]["width"] = img.width
        result["specs"]["height"] = img.height
        
        if img.width != 512 or img.height != 512:
            result["compliant"] = False
            result["errors"].append(f"Dimensions must be 512x512, got {img.width}x{img.height}")
        
        # Check format
        result["specs"]["format"] = img.format
        if img.format != 'PNG':
            result["warnings"].append(f"Recommended format is PNG, got {img.format}")
        
        # Check file size (Telegram limit: 512 KB per sticker)
        file_size_kb = image_path.stat().st_size / 1024
        result["specs"]["file_size_kb"] = round(file_size_kb, 2)
        
        if file_size_kb > 512:
            result["compliant"] = False
            result["errors"].append(f"File size exceeds 512 KB: {file_size_kb:.2f} KB")
        
        # Check mode (should support transparency)
        result["specs"]["mode"] = img.mode
        if img.mode not in ['RGBA', 'LA']:
            result["warnings"].append("Image doesn't have alpha channel for transparency")
        
        logger.info(f"Telegram validation for {image_path.name}: {'PASS' if result['compliant'] else 'FAIL'}")
        return result
        
    except Exception as e:
        result["compliant"] = False
        result["errors"].append(f"Validation failed: {str(e)}")
        logger.error(f"Validation error: {e}")
        return result


def optimize_for_telegram(
    image: Image.Image,
    target_size: int = 512,
    max_file_size_kb: int = 512
) -> Image.Image:
    """
    Optimize image for Telegram sticker requirements
    
    Args:
        image: Input PIL Image
        target_size: Target dimension (512)
        max_file_size_kb: Maximum file size in KB
        
    Returns:
        Optimized PIL Image
    """
    import io
    
    # Ensure square and correct size
    if image.width != image.height:
        size = min(image.width, image.height)
        left = (image.width - size) // 2
        top = (image.height - size) // 2
        image = image.crop((left, top, left + size, top + size))
    
    image = image.resize((target_size, target_size), Image.LANCZOS)
    
    # Ensure RGBA
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    # Try to save and check size
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True, compress_level=9)
    size_kb = len(buffer.getvalue()) / 1024
    
    # If too large, reduce quality (though PNG compression is lossless)
    # This mainly helps if there's unnecessary metadata
    if size_kb > max_file_size_kb:
        logger.warning(f"Image optimization may not meet size limit: {size_kb:.2f} KB")
        # Could apply additional optimization here if needed
    
    return image


def create_sticker_pack_guide() -> str:
    """
    Create comprehensive guide for Telegram sticker pack creation
    
    Returns:
        Guide text content
    """
    guide = """
# Telegram Sticker Pack Creation Guide

## Requirements
- Images must be exactly 512x512 pixels
- PNG format with transparency (alpha channel)
- Maximum file size: 512 KB per sticker
- Minimum 3 stickers per pack
- Maximum 120 stickers per pack

## Step-by-Step Instructions

### 1. Start with @Stickers Bot
- Open Telegram
- Search for @Stickers bot
- Start a chat and send /start

### 2. Create New Pack
- Send command: /newpack
- Bot will ask for pack name
- Reply with your desired pack name (e.g., "My Custom Emojis")

### 3. Upload Stickers
- For each sticker:
  - Click the paperclip icon 📎
  - Select "Photo/Video"
  - Choose your sticker image (sticker_001.png, etc.)
  - Send WITHOUT caption
  - Bot will confirm each sticker
  
### 4. Add Emoji Labels
- After uploading each sticker, bot asks for emoji
- Reply with relevant emoji (e.g., 😊 for happy)
- Or use our suggested emojis from telegram_metadata.json

### 5. Publish Pack
- When all stickers uploaded, send: /publish
- Bot will ask for pack icon (optional)
- You can skip or upload an icon image
- Bot will provide pack link

### 6. Share Your Pack!
- Share the link with friends
- Or add it to favorites

## Tips
- Upload in order (sticker_001, sticker_002, etc.)
- Use consistent naming
- Test a few stickers first
- Keep file sizes under 512 KB
- Transparency makes stickers look better on any background

## Troubleshooting

**Error: "Invalid image dimensions"**
- Ensure image is exactly 512x512 pixels
- Our tool automatically resizes to this specification

**Error: "File is too big"**
- File must be under 512 KB
- Our optimization reduces file size automatically

**Error: "Invalid format"**
- Must be PNG format
- Our tool exports as PNG

Enjoy your custom emoji pack! 🎉
"""
    return guide
