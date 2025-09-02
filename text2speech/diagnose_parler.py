#!/usr/bin/env python3
"""
Diagnostic script for Parler TTS
Checks for common issues that might cause crashes
"""

import sys
import importlib
import subprocess
import torch
import sounddevice as sd
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check Python version compatibility"""
    logger.info("Checking Python version...")
    version = sys.version_info
    logger.info(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        logger.error("Python 3.8+ is required")
        return False
    logger.info("✓ Python version is compatible")
    return True

def check_dependencies():
    """Check if all required dependencies are installed"""
    logger.info("Checking dependencies...")
    
    required_packages = [
        'torch',
        'transformers',
        'sounddevice',
        'pythonosc',
        'parler_tts'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            logger.info(f"✓ {package} is installed")
        except ImportError:
            logger.error(f"✗ {package} is missing")
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing packages: {missing_packages}")
        logger.info("Install missing packages with: pip install " + " ".join(missing_packages))
        return False
    
    logger.info("✓ All dependencies are installed")
    return True

def check_gpu():
    """Check GPU availability and CUDA"""
    logger.info("Checking GPU/CUDA...")
    
    if not torch.cuda.is_available():
        logger.warning("CUDA is not available - will use CPU (slower)")
        logger.info("GPU info: Not available")
        return True
    
    logger.info("✓ CUDA is available")
    
    # Check GPU memory
    try:
        gpu_count = torch.cuda.device_count()
        logger.info(f"Number of GPUs: {gpu_count}")
        
        for i in range(gpu_count):
            gpu_name = torch.cuda.get_device_name(i)
            gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1024**3
            logger.info(f"GPU {i}: {gpu_name} ({gpu_memory:.1f} GB)")
            
            # Check current memory usage
            torch.cuda.set_device(i)
            allocated = torch.cuda.memory_allocated(i) / 1024**3
            cached = torch.cuda.memory_reserved(i) / 1024**3
            logger.info(f"  Memory usage: {allocated:.1f} GB allocated, {cached:.1f} GB cached")
            
    except Exception as e:
        logger.error(f"Error checking GPU: {e}")
        return False
    
    return True

def check_audio_devices():
    """Check audio device availability"""
    logger.info("Checking audio devices...")
    
    try:
        devices = sd.query_devices()
        logger.info(f"Found {len(devices)} audio devices")
        
        # Find default output device
        default_output = sd.query_devices(kind='output')
        logger.info(f"Default output device: {default_output['name']}")
        
        # Test audio playback capability
        logger.info("Testing audio playback...")
        test_audio = sd.play([0] * 44100, 44100)  # 1 second of silence
        sd.wait()
        logger.info("✓ Audio playback test successful")
        
    except Exception as e:
        logger.error(f"Audio device error: {e}")
        return False
    
    return True

def check_model_download():
    """Check if the Parler TTS model can be downloaded"""
    logger.info("Checking model download capability...")
    
    try:
        from transformers import AutoTokenizer
        from parler_tts import ParlerTTSForConditionalGeneration
        
        # Try to load tokenizer (this will download if not cached)
        logger.info("Testing tokenizer download...")
        tokenizer = AutoTokenizer.from_pretrained("parler-tts/parler-tts-mini-v1")
        logger.info("✓ Tokenizer loaded successfully")
        
        # Try to load model (this will download if not cached)
        logger.info("Testing model download...")
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        model = ParlerTTSForConditionalGeneration.from_pretrained("parler-tts/parler-tts-mini-v1").to(device)
        logger.info("✓ Model loaded successfully")
        
        # Clean up
        del model, tokenizer
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
    except Exception as e:
        logger.error(f"Model download error: {e}")
        return False
    
    return True

def check_network_ports():
    """Check if required network ports are available"""
    logger.info("Checking network ports...")
    
    import socket
    
    ports_to_check = [9000, 9001]  # Parler TTS ports
    
    for port in ports_to_check:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('127.0.0.1', port))
                logger.info(f"✓ Port {port} is available")
        except OSError:
            logger.warning(f"⚠ Port {port} is already in use")
    
    return True

def run_stress_test():
    """Run a simple stress test"""
    logger.info("Running stress test...")
    
    try:
        # Import the parler module
        sys.path.append(str(Path(__file__).parent))
        from parler import ParlerHandler
        
        # Create handler
        logger.info("Creating ParlerHandler...")
        handler = ParlerHandler()
        
        # Test audio generation
        test_text = "Hello, this is a test."
        logger.info(f"Testing audio generation with: '{test_text}'")
        
        audio_arr, sampling_rate = handler.generate_audio(test_text)
        logger.info(f"✓ Audio generated successfully: {len(audio_arr)} samples at {sampling_rate} Hz")
        
        # Clean up
        del handler
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
    except Exception as e:
        logger.error(f"Stress test failed: {e}")
        return False
    
    return True

def main():
    """Run all diagnostic checks"""
    logger.info("=" * 50)
    logger.info("Parler TTS Diagnostic Tool")
    logger.info("=" * 50)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("GPU/CUDA", check_gpu),
        ("Audio Devices", check_audio_devices),
        ("Network Ports", check_network_ports),
        ("Model Download", check_model_download),
        ("Stress Test", run_stress_test),
    ]
    
    results = []
    
    for check_name, check_func in checks:
        logger.info(f"\n--- {check_name} ---")
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            logger.error(f"Check failed with exception: {e}")
            results.append((check_name, False))
    
    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("DIAGNOSTIC SUMMARY")
    logger.info("=" * 50)
    
    passed = 0
    total = len(results)
    
    for check_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{check_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{total} checks passed")
    
    if passed == total:
        logger.info("✓ All checks passed! Parler TTS should work correctly.")
    else:
        logger.warning("⚠ Some checks failed. Review the issues above.")
        logger.info("\nCommon solutions:")
        logger.info("1. Install missing packages: pip install <package_name>")
        logger.info("2. Update GPU drivers if CUDA issues")
        logger.info("3. Check audio device settings")
        logger.info("4. Ensure network ports are not in use")

if __name__ == "__main__":
    main() 