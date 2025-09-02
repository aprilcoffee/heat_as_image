# Parler TTS Service

This directory contains the text-to-speech service using Parler TTS, which sometimes crashes. This README provides troubleshooting information and solutions.

## Files

- `parler.py` - Main TTS service (improved with crash resilience)
- `monitor_parler.py` - Monitoring script that auto-restarts crashed service
- `diagnose_parler.py` - Diagnostic tool to identify issues
- `README.md` - This file

## Common Crash Causes & Solutions

### 1. **GPU Memory Issues**
**Symptoms**: CUDA out of memory errors, crashes during audio generation
**Solutions**:
- The improved `parler.py` now includes better GPU memory management
- Automatic GPU cache clearing after each audio generation
- Memory monitoring and cleanup

### 2. **Audio Device Conflicts**
**Symptoms**: Audio playback errors, crashes when multiple requests come in
**Solutions**:
- Dedicated audio worker thread with queue system
- Audio device reset on errors
- Thread-safe audio playback

### 3. **OSC Server Blocking**
**Symptoms**: Server becomes unresponsive, can't handle multiple requests
**Solutions**:
- Switched from `BlockingOSCUDPServer` to `ThreadingOSCUDPServer`
- Non-blocking audio queue system

### 4. **Resource Leaks**
**Symptoms**: Gradual performance degradation, eventual crashes
**Solutions**:
- Proper resource cleanup in shutdown handlers
- Garbage collection after audio playback
- Memory monitoring

## Usage

### Normal Operation
```bash
python parler.py
```

### With Monitoring (Recommended)
```bash
python monitor_parler.py
```
This will automatically restart the service if it crashes.

### Diagnostic Check
```bash
python diagnose_parler.py
```
This will check for common issues and provide solutions.

## Troubleshooting Steps

1. **Run the diagnostic tool first**:
   ```bash
   python diagnose_parler.py
   ```

2. **Check logs for specific errors**:
   - The improved version includes detailed logging
   - Check console output for error messages

3. **Monitor with auto-restart**:
   ```bash
   python monitor_parler.py
   ```

4. **Common fixes**:
   - Restart the service
   - Clear GPU memory: `nvidia-smi --gpu-reset` (if available)
   - Check audio device settings
   - Ensure ports 9000 and 9001 are not in use

## Dependencies

Required packages:
- `torch`
- `transformers`
- `sounddevice`
- `pythonosc`
- `parler_tts`

Install with:
```bash
pip install torch transformers sounddevice pythonosc parler_tts
```

## Network Configuration

- **Input port**: 9000 (receives TTS requests)
- **Response port**: 9001 (sends completion messages)
- **IP**: 127.0.0.1 (localhost)

## OSC Messages

### Input Messages (port 9000)
- `/prompt` - Text to convert to speech
- `/shutdown` - Gracefully shutdown the service

### Output Messages (port 9001)
- `/audio_complete` - Sent when audio generation is complete
- `/audio_error` - Sent when an error occurs

## Performance Tips

1. **Use GPU if available**: The service automatically uses CUDA if available
2. **Monitor memory usage**: The diagnostic tool shows GPU memory usage
3. **Avoid rapid requests**: Allow time between TTS requests
4. **Use the monitor**: The monitoring script provides automatic recovery

## Recent Improvements

The `parler.py` file has been improved with:
- Better error handling and logging
- Thread-safe audio playback
- GPU memory management
- Non-blocking OSC server
- Resource cleanup
- Audio queue system

These improvements should significantly reduce crashes and improve stability. 