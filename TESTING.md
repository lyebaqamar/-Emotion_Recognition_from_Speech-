# Testing Guide for VOXANALYTICA

This document provides guidance on testing the Speech Emotion Recognition system.

## Prerequisites

- Python 3.10+
- All dependencies installed via `pip install -r requirements.txt`
- Virtual environment activated (optional but recommended)

## Unit Testing

### Test Audio Processing

```python
from audio_processor import AudioProcessor
import numpy as np

# Initialize processor
processor = AudioProcessor(sr=22050, n_mfcc=30, duration=2.5)

# Test with a sample audio file
features = processor.extract_features('path/to/test/audio.wav')

# Validate output
assert features is not None, "Features should not be None"
assert isinstance(features, np.ndarray), "Features should be numpy array"
assert features.shape == (90,), f"Expected shape (90,), got {features.shape}"
print("✓ Audio processing test passed")
```

### Test Model Prediction

```python
from model_handler import EmotionModelHandler
import numpy as np

# Initialize model
model = EmotionModelHandler()

# Create dummy feature vector
dummy_features = np.random.randn(90)

# Make prediction
result = model.predict_emotion(dummy_features)

# Validate result structure
assert result['status'] == 'success', "Prediction should succeed"
assert 'dominant_emotion' in result, "Result should have dominant_emotion"
assert 'confidence' in result, "Result should have confidence"
assert 'breakdown' in result, "Result should have breakdown"
assert isinstance(result['confidence'], (int, float)), "Confidence should be numeric"
assert 0 <= result['confidence'] <= 100, "Confidence should be 0-100"
print("✓ Model prediction test passed")
```

### Test Validation Functions

```python
from validators import validate_feature_vector, validate_prediction_result

# Test feature validation
import numpy as np
features = np.random.randn(90)
is_valid, msg = validate_feature_vector(features)
assert is_valid, f"Feature validation failed: {msg}"
print("✓ Feature validation test passed")

# Test prediction result validation
result = {
    'status': 'success',
    'dominant_emotion': 'Happy',
    'confidence': 85.5,
    'breakdown': {'Happy': 85.5, 'Calm': 10.0}
}
is_valid, msg = validate_prediction_result(result)
assert is_valid, f"Prediction validation failed: {msg}"
print("✓ Prediction validation test passed")
```

## Integration Testing

### Test API Endpoint

```bash
# Test with curl
curl -X POST http://localhost:7860/api/predict \
  -F "audio=@test_audio.wav"

# Expected response:
# {
#   "status": "success",
#   "dominant_emotion": "Happy",
#   "confidence": 87.45,
#   "breakdown": {...}
# }
```

### Test with Python requests

```python
import requests

url = 'http://localhost:7860/api/predict'
audio_file = 'test_audio.wav'

with open(audio_file, 'rb') as f:
    files = {'audio': f}
    response = requests.post(url, files=files)

print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")

assert response.status_code == 200, "Request should succeed"
data = response.json()
assert data['status'] == 'success', "Prediction should succeed"
print("✓ API endpoint test passed")
```

## Error Testing

### Test Invalid Audio File

```python
from validators import validate_audio_file

# Test non-existent file
is_valid, msg = validate_audio_file('/nonexistent/file.wav')
assert not is_valid, "Should reject non-existent file"

# Test invalid extension
is_valid, msg = validate_audio_file('test.txt', allowed_extensions={'.wav', '.mp3'})
assert not is_valid, "Should reject invalid extension"

print("✓ File validation error handling test passed")
```

### Test None Input

```python
from model_handler import EmotionModelHandler

model = EmotionModelHandler()
result = model.predict_emotion(None)

assert result['status'] == 'error', "Should return error for None input"
print("✓ None input error handling test passed")
```

## Manual Testing Checklist

### Frontend Testing
- [ ] Load web interface at http://localhost:7860
- [ ] Microphone recording works (click record button)
- [ ] Timer counts down correctly
- [ ] File upload via drag-and-drop works
- [ ] File upload via click works
- [ ] Results display correctly after prediction
- [ ] Emotion bars render properly
- [ ] Dark theme displays correctly

### API Testing
- [ ] POST /api/predict with WAV file returns prediction
- [ ] POST /api/predict with MP3 file returns prediction
- [ ] POST /api/predict with invalid file returns 400 error
- [ ] POST /api/predict with oversized file returns 413 error
- [ ] GET / returns HTML dashboard
- [ ] 404 errors return proper JSON
- [ ] 500 errors return proper JSON

### Error Handling Testing
- [ ] Invalid audio file generates clear error message
- [ ] Missing audio file generates clear error message
- [ ] Corrupted audio file generates clear error message
- [ ] Network error is handled gracefully
- [ ] Timeout is handled gracefully

### Performance Testing

```bash
# Time a prediction
time curl -X POST http://localhost:7860/api/predict \
  -F "audio=@test_audio.wav"

# Should complete in < 500ms
```

### Security Testing
- [ ] File upload with suspicious filename is sanitized
- [ ] Oversized file is rejected
- [ ] Invalid file type is rejected
- [ ] Path traversal attempt is blocked (../)

## Continuous Integration

### Run All Tests

```bash
# Create test runner script
python -m pytest tests/ -v

# Or run individual tests
python -m pytest tests/test_model.py -v
python -m pytest tests/test_audio.py -v
python -m pytest tests/test_api.py -v
```

## Performance Benchmarking

### CPU Benchmark

```python
import time
from audio_processor import AudioProcessor
from model_handler import EmotionModelHandler
import numpy as np

# Setup
processor = AudioProcessor()
model = EmotionModelHandler()

# Benchmark feature extraction
start = time.time()
for _ in range(10):
    features = np.random.randn(90)
duration_features = time.time() - start

# Benchmark model prediction
start = time.time()
for _ in range(100):
    result = model.predict_emotion(np.random.randn(90))
duration_prediction = time.time() - start

print(f"Feature extraction (10x): {duration_features:.3f}s")
print(f"Model prediction (100x): {duration_prediction:.3f}s")
print(f"Avg per prediction: {(duration_prediction/100)*1000:.1f}ms")
```

## Logging Inspection

```bash
# View recent logs
tail -f app.log

# View error logs only
grep "ERROR" app.log

# View debug logs
grep "DEBUG" app.log
```

## Browser Developer Tools Testing

1. Open browser DevTools (F12)
2. Go to Network tab
3. Make a prediction
4. Verify API response:
   - Status: 200
   - Response type: application/json
   - Payload includes all required fields

## Stress Testing

```python
import concurrent.futures
import requests
import time

def test_prediction():
    with open('test_audio.wav', 'rb') as f:
        files = {'audio': f}
        response = requests.post('http://localhost:7860/api/predict', files=files)
    return response.status_code

# Test with multiple concurrent requests
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    start = time.time()
    futures = [executor.submit(test_prediction) for _ in range(20)]
    results = [f.result() for f in concurrent.futures.as_completed(futures)]
    duration = time.time() - start

print(f"20 concurrent requests completed in {duration:.1f}s")
print(f"Success rate: {results.count(200)}/20")
```

## Troubleshooting Test Failures

### Test fails: "Module not found"
```bash
pip install -r requirements.txt
```

### Test fails: "Port already in use"
```bash
# Kill process on port 7860
lsof -ti:7860 | xargs kill -9
```

### Test fails: "Audio file not found"
- Ensure test audio files are in the correct directory
- Use absolute paths if relative paths don't work

### Test fails: "Model not initialized"
- Check TensorFlow installation
- Verify CUDA/cuDNN installation if using GPU

---

For more information, see [README.md](README.md) and [CHANGELOG.md](CHANGELOG.md).
