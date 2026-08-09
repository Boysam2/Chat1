"""
Agent 3: Prompt Templates Module
Generates and manages prompt templates for emoji generation
"""

import logging
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)


# Quality-based generation parameters
QUALITY_PRESETS = {
    'Fast': {
        'steps': 20,
        'guidance_scale': 7.0,
        'negative_prompt_strength': 0.7,
        'description': 'Quick generation with good quality'
    },
    'Balanced': {
        'steps': 30,
        'guidance_scale': 7.5,
        'negative_prompt_strength': 0.8,
        'description': 'Balanced quality and speed'
    },
    'High': {
        'steps': 50,
        'guidance_scale': 8.0,
        'negative_prompt_strength': 0.9,
        'description': 'Maximum quality, slower generation'
    }
}

# Base prompt components
BASE_PROMPT_PREFIX = "emoji style character, expressive, vibrant colors, clean lines, sticker art, cartoon style"

BASE_NEGATIVE_PROMPT = """
ugly, deformed, noisy, blurry, low quality, distorted, out of focus, 
bad anatomy, extra limbs, poorly drawn face, poorly drawn hands, 
mutated hands, fused fingers, too many fingers, bad proportions, 
signature, watermark, text, username, artist name, jpeg artifacts
"""

# Style modifiers for different quality levels
STYLE_MODIFIERS = {
    'Fast': 'simple shading, basic details',
    'Balanced': 'smooth shading, moderate details, refined edges',
    'High': 'detailed shading, fine details, crisp edges, professional illustration'
}

# Emotion-specific prompt enhancements
EMOTION_ENHANCEMENTS = {
    'happy': '+bright eyes, upturned mouth corners, cheerful expression',
    'sad': '+downturned mouth, droopy eyes, melancholic atmosphere',
    'angry': '+furrowed brows, tense jaw, intense gaze',
    'surprised': '+wide eyes, raised eyebrows, open mouth',
    'fear': '+widened eyes, tense expression, worried look',
    'disgust': '+wrinkled nose, curled lip, skeptical expression',
    'love': '+heart-shaped pupils, blushing cheeks, adoring gaze',
    'cool': '+relaxed posture, confident smile, laid-back vibe',
    'sleepy': '+half-closed eyes, relaxed features, drowsy expression',
    'thinking': '+contemplative gaze, hand on chin, thoughtful expression'
}


def get_prompt_for_mode(
    mode: Dict[str, Any],
    quality: str = 'Balanced'
) -> str:
    """
    Generate complete prompt for a specific mode
    
    Args:
        mode: Mode dictionary from modes.py
        quality: Quality preset ('Fast', 'Balanced', 'High')
        
    Returns:
        Complete prompt string for image generation
    """
    # Get base template from mode
    base_template = mode.get('prompt_template', '')
    
    # Build complete prompt
    prompt_parts = [
        BASE_PROMPT_PREFIX,
        STYLE_MODIFIERS.get(quality, STYLE_MODIFIERS['Balanced']),
        base_template
    ]
    
    # Add emotion-specific enhancement if applicable
    emotion = mode.get('emotion', '').split('+')[0].split(',')[0]  # Get primary emotion
    if emotion in EMOTION_ENHANCEMENTS:
        prompt_parts.append(EMOTION_ENHANCEMENTS[emotion])
    
    # Combine all parts
    complete_prompt = ', '.join(prompt_parts)
    
    logger.debug(f"Generated prompt for mode {mode.get('label', 'unknown')}: {complete_prompt[:100]}...")
    return complete_prompt


def get_negative_prompt(
    mode: Optional[Dict[str, Any]] = None,
    quality: str = 'Balanced'
) -> str:
    """
    Generate negative prompt for image generation
    
    Args:
        mode: Optional mode dictionary for context-specific negatives
        quality: Quality preset
        
    Returns:
        Negative prompt string
    """
    negative = BASE_NEGATIVE_PROMPT.strip()
    
    # Add quality-specific negatives
    if quality == 'Fast':
        negative += ", minimal details to speed up generation"
    elif quality == 'High':
        negative += ", avoid oversimplification, maintain fine details"
    
    # Add mode-specific negatives if provided
    if mode:
        category = mode.get('category', '')
        
        # For compound emotions, ensure both are visible
        if category == 'compound':
            negative += ", avoid single emotion dominance, show both emotions"
        
        # For actions, ensure action is clear
        if category == 'action':
            negative += ", avoid ambiguous expressions, make action clear"
    
    return negative


def create_character_description(
    image_features: Optional[Dict[str, Any]] = None
) -> str:
    """
    Create character description prompt component
    
    Args:
        image_features: Detected features from input image (landmarks, etc.)
        
    Returns:
        Character description string
    """
    if not image_features:
        return "unique character design, distinctive features"
    
    description_parts = ["character with"]
    
    # Add detected features
    if image_features.get('face_detected'):
        description_parts.append("clear facial features")
    
    if image_features.get('has_transparency'):
        description_parts.append("transparent background")
    
    # Default fallback
    if len(description_parts) == 1:
        description_parts.append("distinctive appearance")
    
    return ', '.join(description_parts)


def build_img2img_prompt(
    base_prompt: str,
    character_desc: str,
    strength: float = 0.7
) -> str:
    """
    Build prompt specifically for img2img generation
    
    Args:
        base_prompt: Main emotion/expression prompt
        character_desc: Character description
        strength: Image transformation strength (0.0-1.0)
        
    Returns:
        Formatted img2img prompt
    """
    # Adjust prompt based on strength
    if strength < 0.5:
        # Low strength: preserve more of original
        prefix = "maintain character identity,"
    elif strength < 0.75:
        # Medium strength: balance
        prefix = "transform expression while keeping character recognizable,"
    else:
        # High strength: more creative freedom
        prefix = "reinterpret character in emoji style,"
    
    full_prompt = f"{prefix} {character_desc}, {base_prompt}"
    
    return full_prompt


def get_generation_params(
    quality: str,
    resolution: int = 512
) -> Dict[str, Any]:
    """
    Get generation parameters for a quality preset
    
    Args:
        quality: Quality preset name
        resolution: Target resolution
        
    Returns:
        Dictionary of generation parameters
    """
    if quality not in QUALITY_PRESETS:
        quality = 'Balanced'
    
    preset = QUALITY_PRESETS[quality]
    
    params = {
        'num_inference_steps': preset['steps'],
        'guidance_scale': preset['guidance_scale'],
        'negative_prompt': get_negative_prompt(quality=quality),
        'width': resolution,
        'height': resolution,
        'strength': 0.75 if quality == 'Fast' else (0.65 if quality == 'Balanced' else 0.6),
        'num_images_per_prompt': 1
    }
    
    return params


def adapt_prompt_for_model(
    prompt: str,
    model_type: str = 'stable_diffusion'
) -> str:
    """
    Adapt prompt for specific model types
    
    Args:
        prompt: Original prompt
        model_type: Model type identifier
        
    Returns:
        Adapted prompt
    """
    if model_type == 'stable_diffusion':
        # SD prefers detailed, comma-separated prompts
        return prompt
    
    elif model_type == 'midjourney':
        # Midjourney prefers more natural language
        adapted = prompt.replace(',', ' with')
        adapted = adapted.replace('style', 'styled')
        return adapted
    
    elif model_type == 'dalle':
        # DALL-E prefers descriptive sentences
        adapted = f"Create an emoji-style character {prompt}"
        return adapted
    
    else:
        return prompt


def validate_prompt(prompt: str) -> Dict[str, Any]:
    """
    Validate prompt for common issues
    
    Args:
        prompt: Prompt string to validate
        
    Returns:
        Validation result dictionary
    """
    result = {
        'valid': True,
        'warnings': [],
        'suggestions': []
    }
    
    # Check length
    if len(prompt) > 2000:
        result['warnings'].append("Prompt is very long (>2000 chars), may be truncated")
    
    if len(prompt) < 20:
        result['warnings'].append("Prompt is very short, may produce poor results")
    
    # Check for problematic terms
    problematic_terms = ['nude', 'nsfw', 'violence', 'gore']
    for term in problematic_terms:
        if term.lower() in prompt.lower():
            result['warnings'].append(f"Potentially problematic term: {term}")
    
    # Check for repetition
    words = prompt.lower().split()
    word_counts = {}
    for word in words:
        word_counts[word] = word_counts.get(word, 0) + 1
    
    for word, count in word_counts.items():
        if count > 3 and len(word) > 3:
            result['suggestions'].append(f"Word '{word}' repeated {count} times")
    
    # Ensure key elements present
    required_elements = ['character', 'emoji', 'expression']
    prompt_lower = prompt.lower()
    for element in required_elements:
        if element not in prompt_lower:
            result['suggestions'].append(f"Consider adding '{element}' for better results")
    
    return result


def create_batch_prompts(
    modes: List[Dict[str, Any]],
    quality: str = 'Balanced'
) -> List[str]:
    """
    Create batch of prompts for multiple modes
    
    Args:
        modes: List of mode dictionaries
        quality: Quality preset
        
    Returns:
        List of prompt strings
    """
    prompts = []
    for mode in modes:
        prompt = get_prompt_for_mode(mode, quality)
        prompts.append(prompt)
    
    logger.info(f"Created {len(prompts)} prompts for batch generation")
    return prompts


def optimize_prompt_length(
    prompt: str,
    max_length: int = 1500
) -> str:
    """
    Optimize prompt to fit within token limits
    
    Args:
        prompt: Original prompt
        max_length: Maximum character length
        
    Returns:
        Optimized prompt
    """
    if len(prompt) <= max_length:
        return prompt
    
    # Split into components
    parts = prompt.split(', ')
    
    # Remove least important parts first
    importance_order = {
        'emoji style': 0,
        'character': 1,
        'expressive': 2,
        'vibrant': 3,
        'clean': 4,
    }
    
    # Sort by importance (keep most important)
    def get_importance(part):
        part_lower = part.lower()
        for keyword, importance in importance_order.items():
            if keyword in part_lower:
                return importance
        return 10  # Default low importance
    
    sorted_parts = sorted(parts, key=get_importance)
    
    # Rebuild prompt
    optimized = sorted_parts[0]
    for part in sorted_parts[1:]:
        if len(optimized) + len(part) + 2 <= max_length:
            optimized += ', ' + part
        else:
            break
    
    logger.info(f"Optimized prompt from {len(prompt)} to {len(optimized)} characters")
    return optimized


if __name__ == "__main__":
    # Test prompt generation
    from core.modes import generate_modes_100
    
    print("Testing prompt generation...")
    modes = generate_modes_100()
    
    for quality in ['Fast', 'Balanced', 'High']:
        print(f"\n{quality} quality:")
        prompt = get_prompt_for_mode(modes[0], quality)
        print(f"  First mode prompt: {prompt[:100]}...")
        
        neg_prompt = get_negative_prompt(modes[0], quality)
        print(f"  Negative prompt: {neg_prompt[:80]}...")
        
        params = get_generation_params(quality)
        print(f"  Steps: {params['num_inference_steps']}, Guidance: {params['guidance_scale']}")
    
    # Test validation
    test_prompt = "emoji style character, happy expression, smiling"
    validation = validate_prompt(test_prompt)
    print(f"\nValidation result: {validation}")
