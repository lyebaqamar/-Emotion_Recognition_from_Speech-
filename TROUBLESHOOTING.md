# Troubleshooting Guide - VOXANALYTICA

Common issues and solutions for the Speech Emotion Recognition system.

## Application Won't Start

### Error: `ModuleNotFoundError: No module named 'flask'`
**Solution:**
```bash
pip install -r requirements.txt
```

### Error: `Port 7860 already in use`
**Solution (Windows):**
```powershell
netstat -ano | findstr :7860
taskkill /PID <PID> /F
```

**Solution (macOS/Linux):**
```bash
lsof -ti:7860 | xargs kill -9
```

### Error: `No module named 'librosa'`
**Solution:**
```bash
pip install librosa==0.10.1
```

---

## Audio Processing Issues

### Error: `Error processing audio: [Errno 2] No such file or directory`
**Cause:** Audio file path is incorrect
**Solution:** 
- Verify file exists and path is correct
- Use absolute paths instead of relative paths
- Check file permissions

### Error: `ValueError: Requested audio length (55050) exceeds input length (12000)`
**Cause:** Audio file is too short (<1 second)
**Solution:**
- Use longer audio clips (2.5+ seconds recommended)
- Ensure audio file is not corrupted
- Try a different audio file

### Error: `Error processing audio: 'NoneType' object has no attribute 'shape'`
**Cause:** Audio loading failed silently
**Solution:**
- Verify audio file format (WAV, MP3, FLAC, OGG supported)
- Check that file is not corrupted
- Try converting to WAV format using ffmpeg:
```bash
ffmpeg -i input.mp3 -acodec pcm_s16le -ar 22050 output.wav
```

---

## Model Issues

### Error: `model is not initialized`
**Cause:** TensorFlow model failed to build
**Solution:**
- Ensure TensorFlow is installed: `pip install tensorflow==2.15.0`
- Check if you have GPU drivers installed (optional)
- Verify Python version is 3.10+

### Error: `ValueError: layers must be a list`
**Cause:** Keras/TensorFlow API incompatibility
**Solution:**
```bash
pip install --upgrade tensorflow==2.15.0
```

### Prediction returns all zeros or NaNs
**Cause:** Model weights not properly loaded
**Solution:**
- Model will use fresh random initialization if no weights provided
- To use pre-trained weights, set `MODEL_PATH` environment variable
- Train the model with your dataset for better results

---

## API Issues

### Error: `Failed to process audio. Please ensure the file is a valid audio format.`
**Cause:** Unsupported audio format or corrupted file
**Solution:**
- Supported formats: WAV, MP3, FLAC, OGG, AAC, M4A
- Convert file to WAV:
```bash
ffmpeg -i input.mp3 -acodec pcm_s16le -ar 22050 output.wav
```
- Check file is not corrupted

### Error: `File too large. Maximum size: 50MB`
**Cause:** Audio file exceeds size limit
**Solution:**
- Reduce file size (most voice samples are under 5MB)
- Compress audio file:
```bash
ffmpeg -i input.wav -ab 128k output.wav
```

### Error: `No audio file payload found`
**Cause:** API request missing audio file
**Solution:**
- Ensure file is attached with `audio` form field name
- Use correct Content-Type: `multipart/form-data`
- Test with curl:
```bash
curl -X POST http://localhost:7860/api/predict \
  -F "audio=@test.wav"
```

### API returns 500 error
**Solution:**
- Check application logs: `tail -f app.log`
- Verify all dependencies are installed
- Restart the application
- Try with a different audio file

---

## Microphone Issues

### Error: `Permission denied. Please allow microphone access.`
**Cause:** Browser permission not granted
**Solution:**
- Click "Allow" when browser prompts for microphone access
- Check browser settings for microphone permissions
- On macOS: System Preferences → Security & Privacy → Microphone

### Error: `No microphone device found`
**Cause:** No audio input device
**Solution:**
- Plug in microphone or USB audio device
- Check device manager for audio inputs
- Test microphone in system settings

### Microphone input not working after error
**Cause:** Permission/Device state issue
**Solution:**
- Refresh web page
- Restart browser
- Disconnect and reconnect microphone
- Try different audio device

---

## File Upload Issues

### Error: `Failed to upload file`
**Cause:** Various possible causes
**Solution:**
- Check file size (max 50MB)
- Verify file format is supported
- Check browser console for detailed error
- Try a different file

### Drag-and-drop not working
**Cause:** Browser compatibility or setup
**Solution:**
- Try clicking upload zone instead
- Update browser to latest version
- Try different browser
- Check browser console for JavaScript errors

### File appears uploaded but no results
**Cause:** Processing failed silently
**Solution:**
- Check browser console (F12)
- Check application logs
- Try smaller/different audio file
- Verify network connection

---

## Frontend Issues

### UI not displaying correctly
**Cause:** CSS/JavaScript loading issue
**Solution:**
- Hard refresh page (Ctrl+Shift+R or Cmd+Shift+R)
- Clear browser cache
- Check browser console for errors
- Verify Flask is serving static files correctly

### Buttons not responding
**Cause:** JavaScript error or initialization issue
**Solution:**
- Check browser console (F12)
- Hard refresh page
- Restart application
- Try different browser

### Results not showing after prediction
**Cause:** JavaScript rendering issue
**Solution:**
- Check browser console for errors
- Verify API response is valid JSON
- Check network tab for HTTP errors
- Try different audio file

---

## Performance Issues

### Application slow/laggy
**Cause:** Resource constraints
**Solution:**
- Close other applications
- Restart the application
- Check system resources (CPU, RAM)
- Use GPU if available (install CUDA)

### Predictions taking too long (>500ms)
**Cause:** CPU-only inference or heavy load
**Solution:**
- Install GPU support (CUDA + cuDNN)
- Reduce concurrent requests
- Upgrade hardware (CPU/GPU)
- Check system load with `top` or Task Manager

### High memory usage
**Cause:** Model loading or memory leak
**Solution:**
- Verify model size is reasonable
- Check for file handle leaks
- Restart application periodically
- Monitor with `ps aux | grep python`

---

## Logging & Debugging

### Check application logs
```bash
tail -f app.log
```

### Enable verbose logging
Set in `.env`:
```
LOG_LEVEL=DEBUG
```

### View specific error types
```bash
# Errors only
grep "ERROR" app.log

# Warnings and above
grep -E "ERROR|WARNING" app.log

# Debug info
grep "DEBUG" app.log
```

### Log to different file
Set in `.env`:
```
LOG_FILE=/var/log/voxanalytica/app.log
```

---

## Docker Issues

### Error: `docker: command not found`
**Solution:** Install Docker from https://www.docker.com/

### Error: `port already allocated`
**Solution:**
```bash
docker rm <container-id>
# Or use different port
docker run -p 8000:7860 voxanalytica:latest
```

### Container exits immediately
**Solution:**
```bash
docker logs <container-id>
docker run -it voxanalytica:latest /bin/bash
```

---

## Database/Storage Issues

### Error: `Permission denied` when creating upload folder
**Solution:**
```bash
mkdir -p static/uploads
chmod 755 static/uploads
```

### Temporary files not being cleaned up
**Cause:** Permissions or exception handling
**Solution:**
- Verify file permissions
- Check logs for cleanup errors
- Manual cleanup:
```bash
rm -rf static/uploads/*
```

---

## Advanced Troubleshooting

### Enable Python debugger
```python
import pdb; pdb.set_trace()
```

### Test individual components
```bash
python -c "from audio_processor import AudioProcessor; print('AudioProcessor OK')"
python -c "from model_handler import EmotionModelHandler; print('Model OK')"
```

### Create detailed error log
```bash
FLASK_ENV=development LOG_LEVEL=DEBUG python app.py
```

### Check TensorFlow installation
```bash
python -c "import tensorflow as tf; print(tf.__version__); print(tf.config.list_physical_devices())"
```

---

## Getting Help

1. **Check logs** - Most issues are logged
2. **Review TESTING.md** - See test examples
3. **Check QUALITY_IMPROVEMENTS.md** - Recent fixes
4. **Search GitHub Issues** - Community solutions
5. **Read error messages carefully** - They're specific now!

---

**Last Updated:** 2024  
**Applies to:** VOXANALYTICA v1.1.0+
