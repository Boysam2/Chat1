"""
Agent 3: Emoji Modes Definition Module
Generates standardized sets of 100 and 1000 emoji modes/emotions
"""

import logging
from typing import List, Dict, Any, Optional
from itertools import product

logger = logging.getLogger(__name__)


# Base emotion categories
BASE_EMOTIONS = {
    'happy': {
        'base_prompt': 'happy expression, smiling, joyful',
        'variations': ['smile', 'laugh', 'grin', 'beam', 'chuckle']
    },
    'sad': {
        'base_prompt': 'sad expression, frowning, melancholic',
        'variations': ['frown', 'pout', 'gloomy', 'downcast', 'tearful']
    },
    'angry': {
        'base_prompt': 'angry expression, furrowed brows, frustrated',
        'variations': ['mad', 'furious', 'annoyed', 'irate', 'livid']
    },
    'surprised': {
        'base_prompt': 'surprised expression, wide eyes, shocked',
        'variations': ['shock', 'astonished', 'amazed', 'stunned', 'wow']
    },
    'fear': {
        'base_prompt': 'fearful expression, scared, frightened',
        'variations': ['scared', 'terrified', 'nervous', 'anxious', 'worried']
    },
    'disgust': {
        'base_prompt': 'disgusted expression, repulsed, displeased',
        'variations': ['repulsed', 'displeased', 'skeptical', 'dubious', 'grossed']
    },
    'love': {
        'base_prompt': 'loving expression, adoring, affectionate',
        'variations': ['adore', 'affection', 'romantic', 'heart_eyes', 'blush']
    },
    'cool': {
        'base_prompt': 'cool expression, confident, relaxed',
        'variations': ['confident', 'relaxed', 'chill', 'sunglasses', 'swagger']
    },
    'sleepy': {
        'base_prompt': 'sleepy expression, tired, drowsy',
        'variations': ['tired', 'exhausted', 'drowsy', 'yawn', 'bored']
    },
    'thinking': {
        'base_prompt': 'thinking expression, contemplative, pondering',
        'variations': ['contemplative', 'pondering', 'curious', 'wondering', 'hmm']
    }
}

# Intensity levels (s0-s9)
INTENSITY_LEVELS = [
    'subtle',      # s0 - very mild
    'slight',      # s1 - barely noticeable
    'mild',        # s2 - light
    'moderate',    # s3 - medium
    'noticeable',  # s4 - clear
    'distinct',    # s5 - obvious
    'strong',      # s6 - pronounced
    'intense',     # s7 - very strong
    'extreme',     # s8 - maximum
    'overwhelming' # s9 - exaggerated
]


def generate_modes_100() -> List[Dict[str, Any]]:
    """
    Generate 100 standard emoji modes
    
    Structure: 10 base emotions × 10 intensity levels = 100 modes
    
    Returns:
        List of mode dictionaries with label, prompt_template, intensity, etc.
    """
    modes = []
    mode_index = 0
    
    for emotion_name, emotion_data in BASE_EMOTIONS.items():
        for intensity_idx, intensity_name in enumerate(INTENSITY_LEVELS):
            label = f"{emotion_name}_s{intensity_idx}"
            
            mode = {
                'index': mode_index,
                'label': label,
                'emotion': emotion_name,
                'intensity': intensity_idx,
                'intensity_name': intensity_name,
                'variation': emotion_data['variations'][intensity_idx % len(emotion_data['variations'])],
                'prompt_template': create_prompt_template(
                    emotion_name,
                    emotion_data,
                    intensity_idx,
                    intensity_name
                ),
                'category': 'basic'
            }
            
            modes.append(mode)
            mode_index += 1
    
    logger.info(f"Generated {len(modes)} basic emoji modes")
    return modes


def generate_modes_1000() -> List[Dict[str, Any]]:
    """
    Generate 1000 comprehensive emoji modes
    
    Structure:
    - First 100: Basic emotions (same as generate_modes_100)
    - Next 300: Compound emotions (combinations)
    - Next 300: Action-based expressions
    - Next 300: Context-specific variations
    
    Returns:
        List of mode dictionaries
    """
    modes = []
    
    # Add first 100 basic modes
    modes.extend(generate_modes_100())
    
    # Generate compound emotions (300 modes)
    compound_modes = generate_compound_emotions()
    modes.extend(compound_modes)
    
    # Generate action-based expressions (300 modes)
    action_modes = generate_action_expressions()
    modes.extend(action_modes)
    
    # Generate context-specific variations (300 modes)
    context_modes = generate_context_variations()
    modes.extend(context_modes)
    
    # Ensure exactly 1000 modes
    if len(modes) > 1000:
        modes = modes[:1000]
    
    # Re-index all modes
    for idx, mode in enumerate(modes):
        mode['index'] = idx
    
    logger.info(f"Generated {len(modes)} comprehensive emoji modes")
    return modes


def generate_compound_emotions() -> List[Dict[str, Any]]:
    """
    Generate compound emotion combinations (300 modes)
    
    Examples: happy_surprised, angry_sad, love_thinking, etc.
    """
    modes = []
    mode_index = 0
    
    # Define valid compound pairs
    compound_pairs = [
        ('happy', 'surprised'),   # excited, delighted
        ('happy', 'love'),         # adoring, enamored
        ('sad', 'angry',),         # bitter, resentful
        ('surprised', 'fear'),     # startled, alarmed
        ('love', 'sleepy'),        # dreamy, lovestruck
        ('angry', 'disgust'),      # contemptuous, scornful
        ('fear', 'sad'),           # despairing, hopeless
        ('thinking', 'surprised'), # intrigued, fascinated
        ('cool', 'happy'),         # smug, pleased
        ('disgust', 'angry'),      # outraged, indignant
    ]
    
    # For each pair, generate 30 intensity combinations
    for base_emotion, secondary_emotion in compound_pairs:
        base_data = BASE_EMOTIONS[base_emotion]
        secondary_data = BASE_EMOTIONS[secondary_emotion]
        
        for intensity_idx in range(30):
            primary_intensity = intensity_idx % 10
            secondary_intensity = (intensity_idx // 10) % 3
            
            label = f"{base_emotion}_{secondary_emotion}_c{mode_index}"
            
            mode = {
                'index': mode_index,
                'label': label,
                'emotion': f"{base_emotion}+{secondary_emotion}",
                'primary_emotion': base_emotion,
                'secondary_emotion': secondary_emotion,
                'intensity': primary_intensity,
                'secondary_intensity': secondary_intensity,
                'prompt_template': f"{base_data['base_prompt']} mixed with {secondary_data['base_prompt']}, intensity level {primary_intensity}, compound emotion",
                'category': 'compound'
            }
            
            modes.append(mode)
            mode_index += 1
    
    logger.info(f"Generated {len(modes)} compound emotion modes")
    return modes


def generate_action_expressions() -> List[Dict[str, Any]]:
    """
    Generate action-based facial expressions (300 modes)
    
    Examples: wink, tongue_out, eyebrow_raise, bite_lip, etc.
    """
    modes = []
    mode_index = 0
    
    action_types = [
        ('wink', 'winking one eye, playful'),
        ('tongue_out', 'sticking out tongue, cheeky'),
        ('eyebrow_raise', 'raised eyebrow, skeptical'),
        ('bite_lip', 'biting lip, nervous or flirtatious'),
        ('puff_cheeks', 'puffed cheeks, holding breath or cute'),
        ('squint', 'squinting eyes, suspicious or focused'),
        ('mouth_open', 'mouth open, speaking or gasping'),
        ('lips_pursed', 'pursed lips, thinking or whistling'),
        ('grit_teeth', 'gritted teeth, determined or stressed'),
        ('smirk', 'smirking, smug or mischievous'),
    ]
    
    # 10 actions × 30 variations (intensities + contexts) = 300
    for action_name, action_desc in action_types:
        for variation_idx in range(30):
            intensity = variation_idx % 10
            context = variation_idx // 10  # 0=subtle, 1=normal, 2=exaggerated
            
            context_names = ['subtle', 'normal', 'exaggerated']
            label = f"{action_name}_{context_names[context]}_i{intensity}_a{mode_index}"
            
            mode = {
                'index': mode_index,
                'label': label,
                'action': action_name,
                'action_description': action_desc,
                'intensity': intensity,
                'context': context_names[context],
                'prompt_template': f"character {action_desc}, {context_names[context]} expression, intensity {intensity}/10",
                'category': 'action'
            }
            
            modes.append(mode)
            mode_index += 1
    
    logger.info(f"Generated {len(modes)} action expression modes")
    return modes


def generate_context_variations() -> List[Dict[str, Any]]:
    """
    Generate context-specific emoji variations (300 modes)
    
    Examples: morning_groggy, party_excited, work_stressed, etc.
    """
    modes = []
    mode_index = 0
    
    contexts = [
        ('morning', 'just woke up, groggy, bedhead'),
        ('coffee', 'drinking coffee, energized, caffeinated'),
        ('work', 'working, focused, professional'),
        ('party', 'celebrating, partying, festive'),
        ('relaxing', 'relaxing, calm, peaceful'),
        ('eating', 'eating food, enjoying meal, hungry'),
        ('exercise', 'exercising, sweaty, active'),
        ('reading', 'reading, intellectual, focused'),
        ('gaming', 'gaming, competitive, engaged'),
        ('sleeping', 'sleeping, peaceful, dreaming'),
    ]
    
    # 10 contexts × 30 variations = 300
    for context_name, context_desc in contexts:
        for variation_idx in range(30):
            emotion_idx = variation_idx % 10
            time_of_day = variation_idx // 10  # 0=morning, 1=afternoon, 2=evening
            
            time_names = ['morning', 'afternoon', 'evening']
            emotion = list(BASE_EMOTIONS.keys())[emotion_idx]
            emotion_data = BASE_EMOTIONS[emotion]
            
            label = f"{context_name}_{time_names[time_of_day]}_{emotion}_v{mode_index}"
            
            mode = {
                'index': mode_index,
                'label': label,
                'context': context_name,
                'context_description': context_desc,
                'time_of_day': time_names[time_of_day],
                'underlying_emotion': emotion,
                'prompt_template': f"character in {context_name} context, {context_desc}, {time_names[time_of_day]}, showing {emotion_data['base_prompt']}",
                'category': 'context'
            }
            
            modes.append(mode)
            mode_index += 1
    
    logger.info(f"Generated {len(modes)} context variation modes")
    return modes


def create_prompt_template(
    emotion_name: str,
    emotion_data: Dict,
    intensity: int,
    intensity_name: str
) -> str:
    """
    Create a prompt template for a specific emotion and intensity
    
    Args:
        emotion_name: Name of the base emotion
        emotion_data: Emotion data dictionary
        intensity: Intensity level (0-9)
        intensity_name: Human-readable intensity name
        
    Returns:
        Prompt template string
    """
    base = emotion_data['base_prompt']
    variation = emotion_data['variations'][intensity % len(emotion_data['variations'])]
    
    # Scale additional descriptors based on intensity
    if intensity <= 2:
        modifier = "subtle, restrained"
    elif intensity <= 4:
        modifier = "gentle, soft"
    elif intensity <= 6:
        modifier = "clear, noticeable"
    elif intensity <= 8:
        modifier = "strong, pronounced"
    else:
        modifier = "extreme, exaggerated, dramatic"
    
    template = f"{base}, {variation}, {intensity_name} intensity, {modifier}, emoji style, expressive face"
    
    return template


def get_mode_by_label(modes: List[Dict], label: str) -> Optional[Dict]:
    """
    Find a mode by its label
    
    Args:
        modes: List of all modes
        label: Label to search for
        
    Returns:
        Mode dictionary or None
    """
    for mode in modes:
        if mode['label'] == label:
            return mode
    return None


def get_modes_by_category(modes: List[Dict], category: str) -> List[Dict]:
    """
    Filter modes by category
    
    Args:
        modes: List of all modes
        category: Category name ('basic', 'compound', 'action', 'context')
        
    Returns:
        Filtered list of modes
    """
    return [mode for mode in modes if mode.get('category') == category]


def get_modes_by_emotion(modes: List[Dict], emotion: str) -> List[Dict]:
    """
    Filter modes by emotion
    
    Args:
        modes: List of all modes
        emotion: Emotion name
        
    Returns:
        Filtered list of modes
    """
    result = []
    for mode in modes:
        mode_emotion = mode.get('emotion', '')
        if emotion.lower() in mode_emotion.lower():
            result.append(mode)
    return result


if __name__ == "__main__":
    # Test mode generation
    print("Generating 100 modes...")
    modes_100 = generate_modes_100()
    print(f"Generated {len(modes_100)} modes")
    print(f"First mode: {modes_100[0]}")
    print(f"Last mode: {modes_100[-1]}")
    
    print("\nGenerating 1000 modes...")
    modes_1000 = generate_modes_1000()
    print(f"Generated {len(modes_1000)} modes")
    
    # Show category breakdown
    categories = {}
    for mode in modes_1000:
        cat = mode.get('category', 'unknown')
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f"\nCategory breakdown: {categories}")
