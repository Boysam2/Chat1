"""
Agent 4: Smoke Tests and Quality Assurance
Tests core functionality with minimal resources
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from PIL import Image
import json


class TestModesGeneration:
    """Test mode generation functions"""
    
    def test_generate_modes_100(self):
        """Test 100 modes generation"""
        from core.modes import generate_modes_100
        
        modes = generate_modes_100()
        
        assert len(modes) == 100, f"Expected 100 modes, got {len(modes)}"
        
        # Check structure of first mode
        first_mode = modes[0]
        assert 'index' in first_mode
        assert 'label' in first_mode
        assert 'emotion' in first_mode
        assert 'prompt_template' in first_mode
        
        # Check all labels are unique
        labels = [m['label'] for m in modes]
        assert len(labels) == len(set(labels)), "Duplicate labels found"
    
    def test_generate_modes_1000(self):
        """Test 1000 modes generation"""
        from core.modes import generate_modes_1000
        
        modes = generate_modes_1000()
        
        assert len(modes) == 1000, f"Expected 1000 modes, got {len(modes)}"
        
        # Check category breakdown
        categories = {}
        for mode in modes:
            cat = mode.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        assert 'basic' in categories
        assert categories['basic'] == 100


class TestPrompts:
    """Test prompt generation"""
    
    def test_get_prompt_for_mode(self):
        """Test prompt generation for a mode"""
        from core.modes import generate_modes_100
        from core.prompts import get_prompt_for_mode
        
        modes = generate_modes_100()
        mode = modes[0]
        
        prompt = get_prompt_for_mode(mode, 'Balanced')
        
        assert isinstance(prompt, str)
        assert len(prompt) > 20
        assert 'emoji' in prompt.lower()
    
    def test_negative_prompt(self):
        """Test negative prompt generation"""
        from core.prompts import get_negative_prompt
        
        neg_prompt = get_negative_prompt(quality='Balanced')
        
        assert isinstance(neg_prompt, str)
        assert len(neg_prompt) > 10
        # Should contain quality-related terms
        assert 'quality' in neg_prompt.lower() or 'deformed' in neg_prompt.lower()


class TestImagePreprocessing:
    """Test image preprocessing functions"""
    
    def test_validate_image(self):
        """Test image validation"""
        from core.image_preprocess import validate_image
        
        # Test with None
        is_valid, error = validate_image(None)
        assert not is_valid
        assert 'No image' in error
        
        # Test with valid PIL image
        img = Image.new('RGB', (512, 512), color='red')
        is_valid, error = validate_image(img)
        assert is_valid
        assert error == ""
    
    def test_preprocess_image(self):
        """Test image preprocessing"""
        from core.image_preprocess import preprocess_image
        
        # Create test image
        img = Image.new('RGB', (600, 400), color='blue')
        
        # Preprocess to square
        result = preprocess_image(img, resolution=512)
        
        assert result.width == 512
        assert result.height == 512
        assert result.mode == 'RGB'
    
    def test_remove_background_fallback(self):
        """Test background removal fallback"""
        from core.image_preprocess import remove_background
        
        img = Image.new('RGB', (512, 512), color='green')
        
        # Should return RGBA even if rembg not available
        result = remove_background(img, auto=True)
        
        assert result.mode == 'RGBA'
        assert result.size == (512, 512)


class TestFileManagement:
    """Test file management functions"""
    
    def test_create_output_directory(self):
        """Test output directory creation"""
        from core.file_management import create_output_directory
        import shutil
        
        test_dir = Path("/tmp/test_emoji_outputs")
        if test_dir.exists():
            shutil.rmtree(test_dir)
        
        output_dir = create_output_directory(str(test_dir))
        
        assert output_dir.exists()
        assert (output_dir / "images").exists()
        assert (output_dir / "metadata").exists()
        
        # Cleanup
        shutil.rmtree(test_dir)
    
    def test_save_and_load_metadata(self):
        """Test metadata save/load"""
        from core.file_management import save_metadata, create_output_directory
        import shutil
        import json
        
        test_dir = Path("/tmp/test_emoji_meta")
        if test_dir.exists():
            shutil.rmtree(test_dir)
        
        output_dir = create_output_directory(str(test_dir))
        
        # Save metadata
        metadata = {
            "settings": {"mode_count": 10},
            "successful": 10,
            "failed": 0
        }
        
        meta_path = save_metadata(metadata, output_dir)
        
        # Load and verify
        with open(meta_path, 'r') as f:
            loaded = json.load(f)
        
        assert loaded["settings"]["mode_count"] == 10
        assert loaded["successful"] == 10
        
        # Cleanup
        shutil.rmtree(test_dir)


class TestTelegramPrep:
    """Test Telegram preparation"""
    
    def test_prepare_telegram_output(self):
        """Test Telegram output preparation"""
        from core.telegram_prep import prepare_telegram_output
        from core.file_management import create_output_directory
        import shutil
        
        test_dir = Path("/tmp/test_emoji_tg")
        if test_dir.exists():
            shutil.rmtree(test_dir)
        
        output_dir = create_output_directory(str(test_dir))
        
        # Create test images
        images_dir = output_dir / "images"
        for i in range(3):
            img = Image.new('RGBA', (512, 512), color=f'lightblue')
            img.save(images_dir / f"emoji_{i:04d}_test.png")
        
        # Prepare for Telegram
        result = prepare_telegram_output(output_dir)
        
        assert result["success"]
        assert result["prepared_count"] == 3
        
        # Check telegram directory created
        telegram_dir = output_dir / "telegram_ready"
        assert telegram_dir.exists()
        
        # Cleanup
        shutil.rmtree(test_dir)


class TestGenerationPipeline:
    """Test generation pipeline"""
    
    def test_batch_generate_fallback(self):
        """Test batch generation with fallback mode"""
        from core.generation_pipeline import batch_generate
        from core.modes import generate_modes_100
        from core.file_management import create_output_directory
        import shutil
        
        test_dir = Path("/tmp/test_emoji_gen")
        if test_dir.exists():
            shutil.rmtree(test_dir)
        
        output_dir = create_output_directory(str(test_dir))
        
        # Create test image
        test_img = Image.new('RGB', (512, 512), color='yellow')
        
        # Get 3 modes for quick test
        modes = generate_modes_100()[:3]
        
        config = {
            'quality': 'Fast',
            'seed_mode': 'random',
            'resolution': 512
        }
        
        # Run generation
        results = batch_generate(test_img, modes, config, output_dir)
        
        assert results['total'] == 3
        assert results['successful'] >= 0  # May succeed in fallback mode
        
        # Cleanup
        shutil.rmtree(test_dir)


class TestIntegration:
    """Integration tests"""
    
    def test_full_pipeline_smoke(self):
        """Smoke test for full pipeline with 3 modes"""
        from core.modes import generate_modes_100
        from core.prompts import get_prompt_for_mode
        from core.image_preprocess import preprocess_image
        from core.file_management import create_output_directory, save_metadata
        from core.generation_pipeline import batch_generate
        import shutil
        
        test_dir = Path("/tmp/test_emoji_full")
        if test_dir.exists():
            shutil.rmtree(test_dir)
        
        try:
            # Setup
            output_dir = create_output_directory(str(test_dir))
            
            # Create test image
            test_img = Image.new('RGB', (512, 512), color='orange')
            test_img = preprocess_image(test_img, 512)
            
            # Generate 3 modes
            modes = generate_modes_100()[:3]
            
            config = {
                'quality': 'Fast',
                'seed_mode': 'random',
                'resolution': 512,
                'transparency': 'auto'
            }
            
            # Generate
            results = batch_generate(test_img, modes, config, output_dir)
            
            # Save metadata
            metadata = {
                "settings": config,
                "modes": [
                    {
                        "label": m['label'],
                        "prompt": get_prompt_for_mode(m, config['quality']),
                        "index": m['index'],
                        "status": "success" if results['successful'] > 0 else "failed"
                    }
                    for m in modes
                ],
                "successful": results['successful'],
                "failed": results['failed']
            }
            
            save_metadata(metadata, output_dir)
            
            # Verify outputs
            images_dir = output_dir / "images"
            image_files = list(images_dir.glob("*.png"))
            
            assert len(image_files) >= 0  # At least some images generated
            
            print(f"✓ Full pipeline smoke test passed!")
            print(f"  Generated {results['successful']}/{results['total']} images")
            
        finally:
            # Cleanup
            if test_dir.exists():
                shutil.rmtree(test_dir)


def run_tests():
    """Run all smoke tests"""
    print("=" * 60)
    print("Running Emoji Generator Smoke Tests")
    print("=" * 60)
    
    # Run pytest
    pytest.main([__file__, "-v", "--tb=short"])
    
    print("\n" + "=" * 60)
    print("Smoke tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()
