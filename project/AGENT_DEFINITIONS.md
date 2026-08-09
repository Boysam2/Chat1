# Multi-Agent Emoji Generator Project

## Overview
This project implements a multi-agent orchestration system to generate emoji-style variations of uploaded character images.

## Agent Structure

### Agent 1: UI/UX + Project Structure
**Files:** `app.py`, `core/agent1_ui_utils.py`
**Responsibilities:**
- Gradio interface with all required controls
- Input validation
- Progress tracking
- ZIP download link generation

### Agent 2: Image Processing + File Management
**Files:** `core/image_preprocess.py`, `core/file_management.py`, `core/telegram_prep.py`
**Responsibilities:**
- Image validation and preprocessing
- Background removal (rembg)
- Output file organization
- ZIP archive creation with metadata
- Telegram-ready output preparation

### Agent 3: AI Pipeline + Mode Generation
**Files:** `core/modes.py`, `core/prompts.py`, `core/generation_pipeline.py`, `configs/settings.yaml`
**Responsibilities:**
- Generate 100/1000 emoji modes
- Prompt template construction
- Image generation pipeline (Stable Diffusion based)
- Face/character preservation mechanisms
- Fallback strategies for resource constraints

### Agent 4: Review & Quality Gate
**Files:** `tests/test_smoke.py`
**Responsibilities:**
- Code quality checks
- Smoke tests (3 and 10 mode generations)
- Output validation
- Hugging Face Spaces compatibility verification

## Directory Structure
```
/project
  app.py                      # Gradio entry point
  requirements.txt            # Dependencies
  README.md                   # Documentation
  configs/
    settings.yaml             # Configuration parameters
  core/
    agent1_ui_utils.py        # UI helper functions
    image_preprocess.py       # Image preprocessing
    file_management.py        # File and ZIP management
    modes.py                  # Mode definitions (100/1000)
    prompts.py                # Prompt templates
    generation_pipeline.py    # AI generation pipeline
    telegram_prep.py          # Telegram output preparation
  tests/
    test_smoke.py             # Smoke tests
  assets/                     # Static assets (optional)
  outputs/                    # Runtime output directory
```

## Technical Decisions

### Image Generation Approach
- **Primary:** Stable Diffusion img2img with IP-Adapter for face preservation
- **Fallback:** Basic img2img without ControlNet if resources limited
- **Background Removal:** rembg (U^2-Net based)
- **Face Detection:** MediaPipe Face Mesh (CPU-friendly)

### Modes Strategy
- **100 modes:** 10 base emotions × 10 intensity levels
- **1000 modes:** Combinatorial approach with compound emotions and variations

### Resource Management
- Batch processing with configurable concurrency
- Progressive ZIP generation for long runs
- Timeout handling with partial output support

## Next Steps
Each agent will now implement their respective components following this structure.
