"""
Agent 1: Main Gradio Application
Complete UI implementation for emoji generator
"""

import gradio as gr
import os
import sys
from pathlib import Path
from typing import Dict, Any, Tuple, Optional, List
import logging
from datetime import datetime

# Add core to path
sys.path.insert(0, str(Path(__file__).parent))

from core.agent1_ui_utils import (
    validate_image,
    create_progress_html,
    create_sample_gallery,
    get_ui_theme,
    create_mode_options,
    create_quality_options,
    format_seed_info,
    estimate_generation_time
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import core modules (will be implemented by other agents)
try:
    from core.image_preprocess import preprocess_image, remove_background
    from core.file_management import create_zip_archive, save_metadata
    from core.modes import generate_modes_100, generate_modes_1000
    from core.prompts import get_prompt_for_mode
    from core.generation_pipeline import generate_emoji_variations
    from core.telegram_prep import prepare_telegram_output
    CORE_AVAILABLE = True
except ImportError as e:
    logger.warning(f"Core modules not fully available: {e}")
    CORE_AVAILABLE = False


def initialize_generation(
    image,
    mode_count: int,
    quality: str,
    transparency: str,
    seed_mode: str,
    seed_value: int,
    resolution: int,
    telegram_ready: bool
) -> Dict[str, Any]:
    """
    Initialize generation process with validation
    
    Returns:
        Dictionary with initialization status and parameters
    """
    # Validate image
    is_valid, error_msg = validate_image(image)
    if not is_valid:
        return {"success": False, "error": error_msg}
    
    # Prepare generation config
    config = {
        "mode_count": mode_count,
        "quality": quality,
        "transparency": transparency,
        "seed_mode": seed_mode,
        "seed_value": seed_value if seed_mode == "fixed" else None,
        "resolution": resolution,
        "telegram_ready": telegram_ready,
        "timestamp": datetime.now().isoformat()
    }
    
    return {"success": True, "config": config}


def run_generation(
    image,
    mode_count: int,
    quality: str,
    transparency: str,
    seed_mode: str,
    seed_value: int,
    resolution: int,
    telegram_ready: bool,
    progress=gr.Progress()
) -> Tuple[str, str, Optional[str]]:
    """
    Main generation function called by Gradio
    
    Args:
        image: Input character image
        mode_count: Number of emoji modes (3/10/100/1000)
        quality: Quality mode (Fast/Balanced/High)
        transparency: Transparency mode (auto/on/off)
        seed_mode: Seed mode (fixed/random)
        seed_value: Fixed seed value
        resolution: Output resolution (512/768)
        telegram_ready: Telegram-optimized naming
        progress: Gradio progress tracker
        
    Returns:
        Tuple of (status_message, sample_gallery_html, zip_file_path)
    """
    try:
        # Initialize
        init_result = initialize_generation(
            image, mode_count, quality, transparency,
            seed_mode, seed_value, resolution, telegram_ready
        )
        
        if not init_result["success"]:
            return f"❌ Error: {init_result['error']}", "", None
        
        config = init_result["config"]
        
        if not CORE_AVAILABLE:
            return "⚠️ Core modules not available. Running in demo mode.", create_demo_output(), create_demo_zip()
        
        # Run actual generation
        progress(0, desc="Starting generation...")
        
        # Preprocess image
        progress(0.05, desc="Preprocessing image...")
        preprocessed = preprocess_image(image, resolution=config["resolution"])
        
        # Apply background removal if needed
        if config["transparency"] != "off":
            progress(0.1, desc="Removing background...")
            preprocessed = remove_background(preprocessed, auto=(config["transparency"] == "auto"))
        
        # Generate modes
        progress(0.15, desc=f"Generating {mode_count} modes...")
        if mode_count <= 100:
            modes = generate_modes_100()[:mode_count]
        else:
            modes = generate_modes_1000()[:mode_count]
        
        # Generate variations
        output_dir = Path("outputs") / f"generation_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        generated_images = []
        metadata = {
            "settings": config,
            "modes": [],
            "successful": 0,
            "failed": 0,
            "failures": []
        }
        
        for idx, mode in enumerate(modes):
            try:
                progress((0.15 + 0.7 * (idx / len(modes))), desc=f"Generating {mode['label']}...")
                
                # Get prompt for this mode
                prompt = get_prompt_for_mode(mode, config["quality"])
                
                # Generate image
                result = generate_emoji_variations(
                    preprocessed,
                    prompt=prompt,
                    mode=mode,
                    config=config,
                    output_dir=output_dir,
                    index=idx
                )
                
                if result["success"]:
                    generated_images.append(result["image_path"])
                    metadata["successful"] += 1
                    metadata["modes"].append({
                        "label": mode["label"],
                        "prompt": prompt,
                        "index": idx,
                        "seed": result.get("seed", config["seed_value"]),
                        "status": "success"
                    })
                    
                    # Update sample gallery every 10 images
                    if len(generated_images) % 10 == 1:
                        sample_html = create_sample_gallery(generated_images[:9])
                        yield f"✅ Generated {len(generated_images)}/{len(modes)}", sample_html, None
                
                else:
                    metadata["failed"] += 1
                    metadata["failures"].append({
                        "label": mode["label"],
                        "index": idx,
                        "reason": result.get("error", "Unknown error")
                    })
                    
            except Exception as e:
                logger.error(f"Error generating mode {mode['label']}: {e}")
                metadata["failed"] += 1
                metadata["failures"].append({
                    "label": mode["label"],
                    "index": idx,
                    "reason": str(e)
                })
        
        # Save metadata
        progress(0.85, desc="Saving metadata...")
        save_metadata(metadata, output_dir)
        
        # Prepare Telegram output if requested
        if config["telegram_ready"]:
            progress(0.9, desc="Preparing Telegram-ready output...")
            prepare_telegram_output(output_dir)
        
        # Create ZIP archive
        progress(0.95, desc="Creating ZIP archive...")
        zip_path = create_zip_archive(output_dir, config["telegram_ready"])
        
        # Final sample gallery
        sample_html = create_sample_gallery(generated_images[:9])
        
        yield f"✅ Successfully generated {metadata['successful']}/{len(modes)} emojis!", sample_html, zip_path
        
    except Exception as e:
        logger.error(f"Generation failed: {e}", exc_info=True)
        yield f"❌ Generation failed: {str(e)}", "", None


def create_demo_output() -> str:
    """Create demo sample gallery when core is not available"""
    return "<p>Demo mode: Core modules will generate actual samples</p>"


def create_demo_zip() -> str:
    """Create demo ZIP file path"""
    return None


def create_ui() -> gr.Blocks:
    """
    Create the complete Gradio UI
    
    Returns:
        Gradio Blocks application
    """
    with gr.Blocks(theme=get_ui_theme(), title="Emoji Generator AI") as app:
        gr.Markdown("""
        # 🎭 Emoji Character Generator
        
        Upload any character image (person, vegetable, flower, cartoon, etc.) and generate 100 or 1000 emoji-style variations with different emotions and expressions!
        
        **Features:**
        - 🖼️ Upload any character image
        - 😊 Automatic emotion/expression generation
        - 📦 Download complete ZIP with all variations
        - 💬 Telegram-ready sticker format option
        - ⚙️ Customizable quality and settings
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 📤 Upload Character")
                input_image = gr.Image(
                    label="Character Image",
                    type="pil",
                    sources=["upload", "clipboard"],
                    height=300
                )
                
                gr.Markdown("### ⚙️ Generation Settings")
                
                mode_count_dropdown = gr.Dropdown(
                    label="Number of Emojis",
                    choices=list(create_mode_options().keys()),
                    value="Standard (100)",
                    info="Choose how many emoji variations to generate"
                )
                
                quality_dropdown = gr.Dropdown(
                    label="Quality Mode",
                    choices=["Fast", "Balanced", "High"],
                    value="Balanced",
                    info="Higher quality takes more time"
                )
                
                resolution_slider = gr.Slider(
                    label="Resolution",
                    minimum=512,
                    maximum=768,
                    step=256,
                    value=512,
                    info="Output image size in pixels"
                )
                
                transparency_dropdown = gr.Dropdown(
                    label="Transparency",
                    choices=["auto", "on", "off"],
                    value="auto",
                    info="Remove background (auto = try if possible)"
                )
                
                seed_mode_dropdown = gr.Dropdown(
                    label="Seed Mode",
                    choices=["random", "fixed"],
                    value="random",
                    info="Fixed seed for reproducible results"
                )
                
                seed_number = gr.Number(
                    label="Seed Value",
                    value=42,
                    visible=False,
                    info="Random seed for generation"
                )
                
                telegram_checkbox = gr.Checkbox(
                    label="Telegram-ready naming",
                    value=False,
                    info="Optimize file names for Telegram stickers"
                )
                
                generate_btn = gr.Button(
                    "🚀 Generate Emojis",
                    variant="primary",
                    size="lg"
                )
            
            with gr.Column(scale=2):
                gr.Markdown("### 📊 Progress")
                progress_html = gr.HTML(value="<p>Ready to generate...</p>")
                
                gr.Markdown("### 🎨 Sample Output")
                sample_gallery = gr.HTML(value="<p>Samples will appear here...</p>")
                
                gr.Markdown("### 📦 Download")
                download_btn = gr.File(label="Download ZIP Archive")
        
        # Time estimate
        time_estimate = gr.Markdown(visible=False)
        
        # Connect seed visibility
        def toggle_seed_visibility(mode):
            return gr.update(visible=(mode == "fixed"))
        
        seed_mode_dropdown.change(
            fn=toggle_seed_visibility,
            inputs=[seed_mode_dropdown],
            outputs=[seed_number]
        )
        
        # Update time estimate
        def update_time_estimate(mode_count_label, quality):
            mode_options = create_mode_options()
            count = mode_options.get(mode_count_label, 100)
            estimate = estimate_generation_time(count, quality)
            return gr.update(value=f"**⏱️ Estimated time:** {estimate}", visible=True)
        
        mode_count_dropdown.change(
            fn=update_time_estimate,
            inputs=[mode_count_dropdown, quality_dropdown],
            outputs=[time_estimate]
        )
        
        quality_dropdown.change(
            fn=update_time_estimate,
            inputs=[mode_count_dropdown, quality_dropdown],
            outputs=[time_estimate]
        )
        
        # Main generation
        generate_btn.click(
            fn=run_generation,
            inputs=[
                input_image,
                mode_count_dropdown,
                quality_dropdown,
                transparency_dropdown,
                seed_mode_dropdown,
                seed_number,
                resolution_slider,
                telegram_checkbox
            ],
            outputs=[progress_html, sample_gallery, download_btn]
        )
        
        gr.Markdown("""
        ---
        ### ℹ️ How to Use
        1. Upload a clear image of your character (face visible works best)
        2. Choose number of emojis and quality settings
        3. Click "Generate Emojis"
        4. Wait for generation to complete
        5. Download the ZIP file with all variations
        
        **Note:** Generating 1000 emojis may take several minutes. You can see samples during generation.
        """)
    
    return app


# Main entry point
if __name__ == "__main__":
    app = create_ui()
    app.launch(server_name="0.0.0.0", server_port=7860)
