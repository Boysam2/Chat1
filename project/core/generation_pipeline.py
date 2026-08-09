"""
Agent 3: Generation Pipeline Module
Main AI generation logic with fallback strategies
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from PIL import Image
import random

logger = logging.getLogger(__name__)


class EmojiGenerator:
    """
    Main emoji generation pipeline with multiple fallback strategies
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize generator with configuration
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.model_available = False
        self.fallback_mode = False
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize AI models with fallback detection"""
        try:
            # Try to load Stable Diffusion pipeline
            # This will fail gracefully if not available
            from diffusers import StableDiffusionImg2ImgPipeline
            import torch
            
            # Check for GPU
            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {device}")
            
            # Try to initialize pipeline (will fail in demo mode)
            try:
                self.pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
                    "runwayml/stable-diffusion-v1-5",
                    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                    use_safetensors=True
                )
                self.pipe = self.pipe.to(device)
                self.model_available = True
                logger.info("Stable Diffusion pipeline loaded successfully")
            except Exception as e:
                logger.warning(f"Could not load SD pipeline: {e}")
                self.model_available = False
                self.fallback_mode = True
                
        except ImportError:
            logger.warning("diffusers/torch not available, using fallback mode")
            self.fallback_mode = True
    
    def generate_emoji_variations(
        self,
        input_image: Image.Image,
        prompt: str,
        mode: Dict[str, Any],
        config: Dict[str, Any],
        output_dir: Path,
        index: int
    ) -> Dict[str, Any]:
        """
        Generate emoji variation for a specific mode
        
        Args:
            input_image: Preprocessed input character image
            prompt: Generation prompt
            mode: Mode dictionary
            config: Generation configuration
            output_dir: Output directory
            index: Mode index for naming
            
        Returns:
            Result dictionary with success status and image path
        """
        result = {
            'success': False,
            'image_path': None,
            'error': None,
            'seed': None,
            'method': None
        }
        
        try:
            # Determine seed
            if config.get('seed_mode') == 'fixed' and config.get('seed_value'):
                seed = config['seed_value'] + index
            else:
                seed = random.randint(0, 2**32 - 1)
            
            result['seed'] = seed
            
            # Choose generation method
            if self.model_available and not self.fallback_mode:
                result = self._generate_with_sd(
                    input_image, prompt, mode, config, 
                    output_dir, index, seed, result
                )
            else:
                result = self._generate_fallback(
                    input_image, prompt, mode, config,
                    output_dir, index, seed, result
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Generation failed for mode {mode.get('label', index)}: {e}", exc_info=True)
            result['error'] = str(e)
            return result
    
    def _generate_with_sd(
        self,
        input_image: Image.Image,
        prompt: str,
        mode: Dict[str, Any],
        config: Dict[str, Any],
        output_dir: Path,
        index: int,
        seed: int,
        result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate using Stable Diffusion"""
        try:
            from diffusers import StableDiffusionImg2ImgPipeline
            import torch
            
            # Get generation parameters
            strength = 0.75 if config.get('quality') == 'Fast' else 0.65
            num_steps = 20 if config.get('quality') == 'Fast' else 30
            
            # Set generator for reproducibility
            generator = torch.Generator(device=self.pipe.device).manual_seed(seed)
            
            # Generate
            output = self.pipe(
                prompt=prompt,
                image=input_image,
                strength=strength,
                num_inference_steps=num_steps,
                guidance_scale=7.5,
                generator=generator,
                negative_prompt="ugly, deformed, noisy, blurry, low quality"
            )
            
            generated_image = output.images[0]
            
            # Save image
            filename = f"emoji_{index:04d}_{mode.get('label', 'unknown')}.png"
            image_path = output_dir / "images" / filename
            generated_image.save(image_path, format='PNG', optimize=True)
            
            result['success'] = True
            result['image_path'] = str(image_path)
            result['method'] = 'stable_diffusion'
            
            logger.info(f"Generated {filename} using SD")
            return result
            
        except Exception as e:
            logger.warning(f"SD generation failed, falling back: {e}")
            self.fallback_mode = True
            return self._generate_fallback(
                input_image, prompt, mode, config,
                output_dir, index, seed, result
            )
    
    def _generate_fallback(
        self,
        input_image: Image.Image,
        prompt: str,
        mode: Dict[str, Any],
        config: Dict[str, Any],
        output_dir: Path,
        index: int,
        seed: int,
        result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Fallback generation when AI models not available
        Creates stylized version using PIL operations
        """
        try:
            # Apply emoji-style enhancements using PIL
            enhanced = self._apply_emoji_style(input_image, mode, seed)
            
            # Save image
            filename = f"emoji_{index:04d}_{mode.get('label', 'unknown')}.png"
            image_path = output_dir / "images" / filename
            enhanced.save(image_path, format='PNG', optimize=True)
            
            result['success'] = True
            result['image_path'] = str(image_path)
            result['method'] = 'fallback_pil'
            
            logger.info(f"Generated {filename} using fallback method")
            return result
            
        except Exception as e:
            logger.error(f"Fallback generation failed: {e}")
            result['error'] = str(e)
            return result
    
    def _apply_emoji_style(
        self,
        image: Image.Image,
        mode: Dict[str, Any],
        seed: int
    ) -> Image.Image:
        """
        Apply emoji-style transformations using PIL
        This is a placeholder that creates varied outputs
        """
        from PIL import ImageEnhance, ImageFilter, ImageDraw
        import numpy as np
        
        # Start with copy
        result = image.copy()
        
        # Apply color enhancement based on emotion
        emotion = mode.get('emotion', 'happy')
        
        # Color adjustments based on emotion type
        enhancer = ImageEnhance.Color(result)
        if emotion in ['happy', 'love', 'excited']:
            result = enhancer.enhance(1.3)  # More vibrant
        elif emotion in ['sad', 'sleepy']:
            result = enhancer.enhance(0.8)  # Less vibrant
        elif emotion in ['angry']:
            result = enhancer.enhance(1.2)  # Intense
        else:
            result = enhancer.enhance(1.1)
        
        # Contrast adjustment
        enhancer = ImageEnhance.Contrast(result)
        result = enhancer.enhance(1.2)
        
        # Brightness based on intensity
        intensity = mode.get('intensity', 5)
        brightness_factor = 1.0 + (intensity - 5) * 0.02
        enhancer = ImageEnhance.Brightness(result)
        result = enhancer.enhance(brightness_factor)
        
        # Add subtle vignette effect for emoji look
        draw = ImageDraw.Draw(result)
        width, height = result.size
        
        # Create simple border effect
        border_size = max(2, width // 64)
        draw.rectangle([0, 0, width-1, height-1], outline='black', width=border_size)
        
        return result


def generate_emoji_variations(
    input_image: Image.Image,
    prompt: str,
    mode: Dict[str, Any],
    config: Dict[str, Any],
    output_dir: Path,
    index: int
) -> Dict[str, Any]:
    """
    Standalone function for emoji generation
    
    Args:
        input_image: Input character image
        prompt: Generation prompt
        mode: Mode dictionary
        config: Configuration
        output_dir: Output directory
        index: Mode index
        
    Returns:
        Result dictionary
    """
    generator = EmojiGenerator(config)
    return generator.generate_emoji_variations(
        input_image, prompt, mode, config, output_dir, index
    )


def batch_generate(
    input_image: Image.Image,
    modes: List[Dict[str, Any]],
    config: Dict[str, Any],
    output_dir: Path,
    progress_callback=None
) -> Dict[str, Any]:
    """
    Generate emojis in batch
    
    Args:
        input_image: Input character image
        modes: List of modes to generate
        config: Configuration
        output_dir: Output directory
        progress_callback: Optional callback for progress updates
        
    Returns:
        Batch results dictionary
    """
    results = {
        'total': len(modes),
        'successful': 0,
        'failed': 0,
        'results': [],
        'errors': []
    }
    
    generator = EmojiGenerator(config)
    
    for idx, mode in enumerate(modes):
        try:
            prompt = f"emoji style, {mode.get('prompt_template', 'expressive character')}"
            
            result = generator.generate_emoji_variations(
                input_image, prompt, mode, config, output_dir, idx
            )
            
            results['results'].append(result)
            
            if result['success']:
                results['successful'] += 1
            else:
                results['failed'] += 1
                results['errors'].append({
                    'mode': mode.get('label'),
                    'error': result.get('error')
                })
            
            # Progress callback
            if progress_callback:
                progress_callback(idx + 1, len(modes), result)
                
        except Exception as e:
            logger.error(f"Batch generation error for mode {mode.get('label')}: {e}")
            results['failed'] += 1
            results['errors'].append({
                'mode': mode.get('label'),
                'error': str(e)
            })
    
    return results


if __name__ == "__main__":
    # Test generation with dummy image
    print("Testing generation pipeline...")
    
    # Create test image
    test_img = Image.new('RGB', (512, 512), color='lightblue')
    
    # Test config
    config = {
        'quality': 'Balanced',
        'seed_mode': 'random',
        'resolution': 512
    }
    
    # Test mode
    from core.modes import generate_modes_100
    modes = generate_modes_100()[:3]  # Test with 3 modes
    
    from pathlib import Path
    output_dir = Path("/tmp/test_emoji_gen")
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "images").mkdir(exist_ok=True)
    
    # Run batch generation
    results = batch_generate(test_img, modes, config, output_dir)
    
    print(f"\nBatch Results:")
    print(f"  Total: {results['total']}")
    print(f"  Successful: {results['successful']}")
    print(f"  Failed: {results['failed']}")
    
    if results['errors']:
        print(f"  Errors: {results['errors']}")
