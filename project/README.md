# Emoji Character Generator - Multi-Agent AI Project

## Overview
Professional multi-agent orchestration system for generating 100 or 1000 emoji-style variations from any uploaded character image. Built for deployment on Hugging Face Spaces with Gradio interface.

## Features

### Core Capabilities
- 🖼️ **Universal Character Support**: Works with any character type (person, vegetable, flower, cartoon, etc.)
- 😊 **100/1000 Emoji Modes**: Automatic generation of emotional variations with standardized labels
- 🎨 **AI-Powered Generation**: Stable Diffusion img2img with intelligent fallback strategies
- 💬 **Telegram Ready**: Optional Telegram sticker pack preparation
- 📦 **Professional Output**: ZIP archive with metadata and organized structure

### UI Features
- Image upload with validation
- Quality modes: Fast / Balanced / High
- Resolution options: 512px or 768px
- Transparency control: auto/on/off
- Seed mode: fixed/random for reproducibility
- Real-time progress tracking
- Sample gallery during generation
- One-click ZIP download

## Installation

### Requirements
```bash
pip install -r requirements.txt
```

### Local Development
```bash
cd project
python app.py
```

The app will start on `http://localhost:7860`

### Hugging Face Spaces Deployment

1. Create a new Space on Hugging Face
2. Select "Gradio" as SDK
3. Choose GPU tier (recommended for 1000 emoji generation)
4. Upload all project files
5. Space will automatically deploy

**Note**: For 1000 emoji generation, use at least A10G Small tier for reasonable performance.

## Usage

### Basic Workflow
1. Upload a character image (PNG/JPG)
2. Select number of emojis (3/10/100/1000)
3. Choose quality mode
4. Configure optional settings (transparency, seed, etc.)
5. Click "Generate Emojis"
6. Monitor progress and view samples
7. Download ZIP when complete

### Output Structure
```
emoji_generation_YYYYMMDD_HHMMSS.zip
├── images/
│   ├── emoji_0001_happy_s0.png
│   ├── emoji_0002_happy_s1.png
│   └── ...
├── metadata/
│   ├── generation_metadata.json
│   └── modes.json
├── logs/
│   └── generation.log
└── README_Telegram.txt (if telegram_ready enabled)
```

### Metadata Format
```json
{
  "settings": {
    "mode_count": 100,
    "quality": "Balanced",
    "resolution": 512,
    "timestamp": "2024-01-01T12:00:00"
  },
  "modes": [
    {
      "label": "happy_s0",
      "prompt": "emoji style character, happy expression...",
      "index": 0,
      "seed": 12345,
      "status": "success"
    }
  ],
  "successful": 100,
  "failed": 0
}
```

## Architecture

### Multi-Agent Design

#### Agent 1: UI/UX + Project Structure
- **Files**: `app.py`, `core/agent1_ui_utils.py`
- **Responsibilities**: Gradio interface, input validation, progress tracking

#### Agent 2: Image Processing + File Management
- **Files**: `core/image_preprocess.py`, `core/file_management.py`, `core/telegram_prep.py`
- **Responsibilities**: Image validation, background removal, ZIP creation, Telegram prep

#### Agent 3: AI Pipeline + Mode Generation
- **Files**: `core/modes.py`, `core/prompts.py`, `core/generation_pipeline.py`
- **Responsibilities**: Mode definitions, prompt templates, image generation

#### Agent 4: Review & Quality Gate
- **Files**: `tests/test_smoke.py`
- **Responsibilities**: Testing, validation, quality assurance

### Generation Pipeline

1. **Preprocessing**
   - Image validation
   - Resize to target resolution
   - Background removal (optional)

2. **Mode Selection**
   - 100 modes: 10 emotions × 10 intensities
   - 1000 modes: + compound emotions, actions, contexts

3. **Generation**
   - Primary: Stable Diffusion img2img
   - Fallback: PIL-based stylization
   - Automatic failure recovery

4. **Post-processing**
   - Resize for Telegram (if enabled)
   - Metadata generation
   - ZIP packaging

## Configuration

### Quality Presets
| Quality | Steps | Guidance Scale | Est. Time/Emoji |
|---------|-------|----------------|-----------------|
| Fast    | 20    | 7.0            | ~3 seconds      |
| Balanced| 30    | 7.5            | ~5 seconds      |
| High    | 50    | 8.0            | ~8 seconds      |

### Mode Categories (1000 mode set)
- **Basic** (100): 10 emotions × 10 intensities
- **Compound** (300): Emotion combinations
- **Action** (300): Facial expressions/actions
- **Context** (300): Situational variations

## Error Handling

### Graceful Degradation
- If face detection fails → continue without landmarks
- If background removal fails → use original with alpha
- If SD model unavailable → use PIL fallback
- If individual generation fails → skip and continue

### Partial Output
- Timeout protection with partial ZIP
- Failed generations logged in metadata
- Minimum viable output guaranteed

## Performance

### Estimated Generation Times
| Modes | Quality | CPU Time | GPU Time |
|-------|---------|----------|----------|
| 3     | Fast    | ~10s     | ~3s      |
| 10    | Fast    | ~30s     | ~10s     |
| 100   | Balanced| ~8min    | ~2min    |
| 1000  | Balanced| ~80min   | ~20min   |

**Recommendations**:
- Use GPU for 100+ modes
- Start with "Quick Test" (3 modes) to verify
- Use "Fast" quality for testing

## Telegram Integration

When "Telegram-ready naming" is enabled:
- All images resized to 512×512
- Sequential naming: `sticker_001.png`, `sticker_002.png`, etc.
- Includes `telegram_metadata.json` with emoji suggestions
- Includes upload instructions

### Creating Telegram Sticker Pack
1. Open Telegram, chat with @Stickers bot
2. Send `/newpack` command
3. Follow bot instructions
4. Upload generated stickers
5. Assign emojis (use suggestions from metadata)
6. Publish pack

## Troubleshooting

### Common Issues

**"No image uploaded"**
- Ensure file is valid PNG/JPG
- Check minimum size (64×64 pixels)

**Generation very slow**
- Switch to "Fast" quality mode
- Reduce mode count for testing
- Use GPU-enabled Space

**Some emojis failed**
- Check metadata for failure reasons
- Partial ZIP still contains successful generations
- Try with different seed

**Background not removed**
- Some images difficult to segment automatically
- Try with clearer subject/background separation
- Or use transparency="off" mode

## Development

### Running Tests
```bash
cd project
python -m pytest tests/
```

### Code Structure
```
project/
├── app.py                      # Main Gradio app
├── requirements.txt            # Dependencies
├── README.md                   # This file
├── configs/
│   └── settings.yaml          # Configuration
├── core/
│   ├── agent1_ui_utils.py     # UI helpers
│   ├── image_preprocess.py    # Image processing
│   ├── file_management.py     # File/ZIP handling
│   ├── modes.py               # Mode definitions
│   ├── prompts.py             # Prompt templates
│   ├── generation_pipeline.py # AI generation
│   └── telegram_prep.py       # Telegram prep
├── tests/
│   └── test_smoke.py          # Smoke tests
├── assets/                     # Static files
└── outputs/                    # Generated content
```

## License

MIT License - See LICENSE file for details

## Credits

Built with:
- Gradio for UI
- Stable Diffusion for generation
- rembg for background removal
- MediaPipe for face detection
- Pillow for image processing

---

**Ready to create your emoji pack? Upload a character and start generating! 🎉**
