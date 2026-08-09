"""
Agent 1: UI/UX Helper Functions
Provides utility functions for the Gradio interface
"""

import gradio as gr
from typing import Dict, Any, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


def validate_image(image) -> Tuple[bool, str]:
    """
    Validate uploaded image
    
    Args:
        image: Gradio image input
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if image is None:
        return False, "No image uploaded"
    
    # Check if it's a valid image format
    try:
        if hasattr(image, 'mode'):
            # PIL Image
            if image.mode not in ['RGB', 'RGBA', 'L']:
                return False, f"Unsupported image mode: {image.mode}"
        elif isinstance(image, dict):
            # Gradio image dict format
            if 'path' not in image and 'data' not in image:
                return False, "Invalid image format"
        else:
            return False, "Unknown image type"
        
        return True, ""
    except Exception as e:
        logger.error(f"Image validation error: {e}")
        return False, f"Image validation failed: {str(e)}"


def create_progress_html(progress_data: Dict[str, Any]) -> str:
    """
    Create HTML progress display
    
    Args:
        progress_data: Dictionary with progress information
            - current: current step
            - total: total steps
            - status: current status message
            - samples: list of sample image paths (optional)
    
    Returns:
        HTML string for progress display
    """
    current = progress_data.get('current', 0)
    total = progress_data.get('total', 100)
    status = progress_data.get('status', 'Initializing...')
    percentage = (current / total * 100) if total > 0 else 0
    
    html = f"""
    <div style="padding: 20px; font-family: Arial, sans-serif;">
        <h3>Generation Progress</h3>
        <div style="background-color: #f0f0f0; border-radius: 10px; padding: 15px;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
                <span><strong>Status:</strong> {status}</span>
                <span><strong>Progress:</strong> {current}/{total}</span>
            </div>
            <div style="background-color: #e0e0e0; border-radius: 5px; height: 20px; overflow: hidden;">
                <div style="background-color: #4CAF50; width: {percentage}%; height: 100%; transition: width 0.3s;"></div>
            </div>
            <div style="text-align: right; margin-top: 5px; color: #666;">{percentage:.1f}%</div>
        </div>
    </div>
    """
    
    return html


def create_sample_gallery(sample_images: list) -> str:
    """
    Create HTML gallery for sample images
    
    Args:
        sample_images: List of image paths or PIL Images
        
    Returns:
        HTML string for gallery
    """
    if not sample_images:
        return "<p>No samples generated yet...</p>"
    
    # Limit to 9 samples for display
    display_samples = sample_images[:9]
    
    html = '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding: 10px;">'
    for idx, img_path in enumerate(display_samples):
        html += f'''
        <div style="border: 1px solid #ddd; border-radius: 5px; padding: 5px; text-align: center;">
            <img src="{img_path}" style="width: 100%; max-width: 150px; height: auto;" alt="Sample {idx+1}">
            <p style="font-size: 12px; margin: 5px 0;">Sample {idx+1}</p>
        </div>
        '''
    html += '</div>'
    
    return html


def get_ui_theme() -> gr.Theme:
    """
    Get custom Gradio theme
    
    Returns:
        Gradio theme object
    """
    return gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="slate",
    ).set(
        button_primary_background_fill="#4CAF50",
        button_primary_background_fill_hover="#45a049",
    )


def create_mode_options() -> Dict[str, int]:
    """
    Create mode count options
    
    Returns:
        Dictionary mapping label to count
    """
    return {
        "Quick Test (3)": 3,
        "Small Set (10)": 10,
        "Standard (100)": 100,
        "Complete (1000)": 1000
    }


def create_quality_options() -> Dict[str, Dict[str, Any]]:
    """
    Create quality mode options with parameters
    
    Returns:
        Dictionary mapping quality name to parameters
    """
    return {
        "Fast": {
            "steps": 20,
            "guidance_scale": 7.0,
            "resolution": 512
        },
        "Balanced": {
            "steps": 30,
            "guidance_scale": 7.5,
            "resolution": 512
        },
        "High": {
            "steps": 50,
            "guidance_scale": 8.0,
            "resolution": 768
        }
    }


def format_seed_info(seed: int, mode: str) -> str:
    """
    Format seed information for display
    
    Args:
        seed: Random seed value
        mode: "fixed" or "random"
        
    Returns:
        Formatted seed info string
    """
    if mode == "fixed":
        return f"Seed: {seed} (Fixed)"
    else:
        return f"Seed: {seed} (Random per generation)"


def estimate_generation_time(mode_count: int, quality: str) -> str:
    """
    Estimate generation time based on parameters
    
    Args:
        mode_count: Number of modes to generate
        quality: Quality mode name
        
    Returns:
        Estimated time string
    """
    base_times = {
        "Fast": 3,
        "Balanced": 5,
        "High": 8
    }
    
    base_time = base_times.get(quality, 5)
    estimated_seconds = mode_count * base_time
    
    if estimated_seconds < 60:
        return f"~{estimated_seconds} seconds"
    elif estimated_seconds < 3600:
        minutes = estimated_seconds / 60
        return f"~{minutes:.1f} minutes"
    else:
        hours = estimated_seconds / 3600
        return f"~{hours:.1f} hours"
