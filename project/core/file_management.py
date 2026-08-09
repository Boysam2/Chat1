"""
Agent 2: File Management Module
Handles file organization, ZIP creation, and metadata management
"""

import os
import json
import zipfile
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from PIL import Image

logger = logging.getLogger(__name__)


def create_output_directory(base_path: str = "outputs") -> Path:
    """
    Create timestamped output directory
    
    Args:
        base_path: Base directory for outputs
        
    Returns:
        Path to created directory
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = Path(base_path) / f"generation_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create subdirectories
    (output_dir / "images").mkdir(exist_ok=True)
    (output_dir / "metadata").mkdir(exist_ok=True)
    (output_dir / "logs").mkdir(exist_ok=True)
    
    logger.info(f"Created output directory: {output_dir}")
    return output_dir


def save_image(
    image: Image.Image,
    output_dir: Path,
    filename: str,
    format: str = "PNG"
) -> str:
    """
    Save image to output directory
    
    Args:
        image: PIL Image to save
        output_dir: Output directory path
        filename: Filename (without extension)
        format: Image format (PNG, JPG, etc.)
        
    Returns:
        Full path to saved image
    """
    # Ensure images directory exists
    images_dir = output_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    
    # Create full path
    file_path = images_dir / f"{filename}.{format.lower()}"
    
    # Save image
    try:
        # Ensure proper mode for format
        if format.upper() == "PNG" and image.mode not in ['RGBA', 'RGB']:
            image = image.convert('RGBA')
        elif format.upper() == "JPG" and image.mode not in ['RGB']:
            image = image.convert('RGB')
        
        # Save with optimization
        save_params = {
            'format': format,
            'optimize': True,
        }
        
        if format.upper() == "PNG":
            save_params['compress_level'] = 6
        
        image.save(file_path, **save_params)
        logger.info(f"Saved image: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Failed to save image {filename}: {e}")
        raise


def save_metadata(
    metadata: Dict[str, Any],
    output_dir: Path,
    filename: str = "generation_metadata.json"
) -> str:
    """
    Save generation metadata as JSON
    
    Args:
        metadata: Metadata dictionary
        output_dir: Output directory path
        filename: Metadata filename
        
    Returns:
        Full path to saved metadata file
    """
    metadata_dir = output_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = metadata_dir / filename
    
    try:
        # Add timestamp if not present
        if "timestamp" not in metadata:
            metadata["timestamp"] = datetime.now().isoformat()
        
        # Write JSON with pretty formatting
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Saved metadata: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Failed to save metadata: {e}")
        raise


def save_modes_list(
    modes: List[Dict[str, Any]],
    output_dir: Path,
    filename: str = "modes.json"
) -> str:
    """
    Save list of generated modes
    
    Args:
        modes: List of mode dictionaries
        output_dir: Output directory path
        filename: Output filename
        
    Returns:
        Full path to saved file
    """
    metadata_dir = output_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = metadata_dir / filename
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(modes, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Saved modes list: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Failed to save modes list: {e}")
        raise


def create_zip_archive(
    output_dir: Path,
    telegram_ready: bool = False,
    compression: int = zipfile.ZIP_DEFLATED
) -> str:
    """
    Create ZIP archive of generation output
    
    Args:
        output_dir: Output directory path
        telegram_ready: Use Telegram-optimized structure
        compression: ZIP compression level
        
    Returns:
        Path to created ZIP file
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    zip_name = f"emoji_generation_{timestamp}.zip"
    zip_path = output_dir.parent / zip_name
    
    try:
        with zipfile.ZipFile(zip_path, 'w', compression=compression) as zipf:
            # Add images directory
            images_dir = output_dir / "images"
            if images_dir.exists():
                for img_file in images_dir.glob("*"):
                    if img_file.is_file():
                        arcname = f"images/{img_file.name}"
                        zipf.write(img_file, arcname)
            
            # Add metadata directory
            metadata_dir = output_dir / "metadata"
            if metadata_dir.exists():
                for meta_file in metadata_dir.glob("*.json"):
                    if meta_file.is_file():
                        arcname = f"metadata/{meta_file.name}"
                        zipf.write(meta_file, arcname)
            
            # Add logs if present
            logs_dir = output_dir / "logs"
            if logs_dir.exists():
                for log_file in logs_dir.glob("*.log"):
                    if log_file.is_file():
                        arcname = f"logs/{log_file.name}"
                        zipf.write(log_file, arcname)
            
            # Add README if telegram_ready
            if telegram_ready:
                readme_content = generate_telegram_readme()
                zipf.writestr("README_Telegram.txt", readme_content)
        
        logger.info(f"Created ZIP archive: {zip_path}")
        return str(zip_path)
        
    except Exception as e:
        logger.error(f"Failed to create ZIP archive: {e}")
        raise


def create_partial_zip(
    output_dir: Path,
    completed_count: int,
    total_count: int
) -> Optional[str]:
    """
    Create partial ZIP archive for interrupted generation
    
    Args:
        output_dir: Output directory path
        completed_count: Number of completed generations
        total_count: Total expected generations
        
    Returns:
        Path to ZIP file or None if failed
    """
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        zip_name = f"emoji_generation_partial_{completed_count}_of_{total_count}_{timestamp}.zip"
        zip_path = output_dir.parent / zip_name
        
        # Create minimal metadata for partial generation
        partial_metadata = {
            "status": "partial",
            "completed": completed_count,
            "total": total_count,
            "timestamp": datetime.now().isoformat(),
            "note": "Generation was interrupted or timed out"
        }
        
        save_metadata(partial_metadata, output_dir, "partial_metadata.json")
        
        # Create ZIP with available files
        return create_zip_archive(output_dir)
        
    except Exception as e:
        logger.error(f"Failed to create partial ZIP: {e}")
        return None


def generate_telegram_readme() -> str:
    """
    Generate README for Telegram sticker pack
    
    Returns:
        README content string
    """
    content = """Telegram Sticker Pack Instructions
=====================================

Your emoji variations are ready for Telegram!

How to create a sticker pack:
1. Open Telegram and start a chat with @Stickers bot
2. Send /newpack to create a new sticker pack
3. Follow the bot's instructions
4. When asked for stickers, upload these PNG images one by one
5. Each image should be exactly 512x512 pixels with transparency
6. Name each sticker with the corresponding emotion/label

Tips:
- Images are already sized correctly (512x512)
- PNG format with transparency is supported
- You can use the metadata.json file to see which label corresponds to each image
- Maximum 120 stickers per pack (you may need multiple packs for 1000 emojis)

File Naming:
- Standard mode: emoji_XXX_label.png
- Telegram mode: sticker_XXX.png (sequential numbering for easy upload)

Enjoy your custom emoji pack! 🎉
"""
    return content


def cleanup_old_outputs(
    base_path: str = "outputs",
    keep_hours: int = 24
) -> int:
    """
    Clean up old output directories
    
    Args:
        base_path: Base outputs directory
        keep_hours: Keep outputs newer than this many hours
        
    Returns:
        Number of directories removed
    """
    import shutil
    from datetime import timedelta
    
    base = Path(base_path)
    if not base.exists():
        return 0
    
    cutoff = datetime.now() - timedelta(hours=keep_hours)
    removed = 0
    
    for dir_path in base.glob("generation_*"):
        if dir_path.is_dir():
            # Extract timestamp from directory name
            try:
                dir_time = datetime.strptime(dir_path.name, "generation_%Y%m%d_%H%M%S")
                if dir_time < cutoff:
                    shutil.rmtree(dir_path)
                    removed += 1
                    logger.info(f"Removed old output: {dir_path.name}")
            except ValueError:
                continue
    
    logger.info(f"Cleaned up {removed} old output directories")
    return removed


def get_file_size_mb(file_path: str) -> float:
    """
    Get file size in megabytes
    
    Args:
        file_path: Path to file
        
    Returns:
        File size in MB
    """
    size_bytes = os.path.getsize(file_path)
    return size_bytes / (1024 * 1024)


def estimate_zip_size(
    output_dir: Path,
    image_count: int,
    avg_image_size_kb: int = 150
) -> float:
    """
    Estimate ZIP file size
    
    Args:
        output_dir: Output directory
        image_count: Number of images
        avg_image_size_kb: Average image size in KB
        
    Returns:
        Estimated ZIP size in MB
    """
    # Estimate with compression
    total_images_mb = (image_count * avg_image_size_kb) / 1024
    # ZIP compression typically achieves 60-80% for PNG
    estimated_zip_mb = total_images_mb * 0.7
    
    # Add metadata overhead
    estimated_zip_mb += 0.5  # metadata and structure
    
    return round(estimated_zip_mb, 2)


def validate_output_structure(output_dir: Path) -> Dict[str, Any]:
    """
    Validate output directory structure
    
    Args:
        output_dir: Output directory path
        
    Returns:
        Validation result dictionary
    """
    result = {
        "valid": True,
        "errors": [],
        "warnings": [],
        "stats": {}
    }
    
    # Check required directories
    required_dirs = ["images", "metadata"]
    for dir_name in required_dirs:
        dir_path = output_dir / dir_name
        if not dir_path.exists():
            result["errors"].append(f"Missing directory: {dir_name}")
            result["valid"] = False
    
    # Count images
    images_dir = output_dir / "images"
    if images_dir.exists():
        image_files = list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg"))
        result["stats"]["image_count"] = len(image_files)
        
        # Check for empty images
        for img_file in image_files:
            if img_file.stat().st_size == 0:
                result["warnings"].append(f"Empty image file: {img_file.name}")
    
    # Check metadata
    metadata_dir = output_dir / "metadata"
    if metadata_dir.exists():
        metadata_files = list(metadata_dir.glob("*.json"))
        result["stats"]["metadata_count"] = len(metadata_files)
        
        # Validate main metadata
        main_meta = metadata_dir / "generation_metadata.json"
        if main_meta.exists():
            try:
                with open(main_meta, 'r') as f:
                    meta = json.load(f)
                
                # Check required fields
                required_fields = ["settings", "successful"]
                for field in required_fields:
                    if field not in meta:
                        result["warnings"].append(f"Metadata missing field: {field}")
                        
            except Exception as e:
                result["errors"].append(f"Invalid metadata JSON: {e}")
                result["valid"] = False
    
    return result
