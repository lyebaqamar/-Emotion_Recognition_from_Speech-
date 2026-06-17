from flask import Flask, render_template, request, jsonify
from audio_processor import AudioProcessor
from model_handler import EmotionModelHandler
import os
import werkzeug
import logging
from typing import Tuple
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
ALLOWED_AUDIO_EXTENSIONS = {'.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB max file size

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize models and processors
try:
    processor = AudioProcessor()
    model_engine = EmotionModelHandler()
    logger.info("Audio processor and emotion model initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize models: {str(e)}")
    raise


@app.route('/')
def dashboard() -> str:
    """Serve the main dashboard UI."""
    return render_template('index.html')


@app.route('/api/predict', methods=['POST'])
def process_audio_endpoint() -> Tuple[dict, int]:
    """
    API endpoint for emotion prediction from audio files.
    
    Expected: Multipart form data with 'audio' field containing audio file
    Returns: JSON with emotion prediction results
    """
    
    # Validate request has audio file
    if 'audio' not in request.files:
        logger.warning("Audio prediction request missing audio file")
        return jsonify({
            "status": "error",
            "message": "No audio file provided. Please upload an audio file.",
            "dominant_emotion": None,
            "confidence": 0
        }), 400
    
    file = request.files['audio']
    
    # Validate filename
    if not file or file.filename == '':
        logger.warning("Audio prediction request has empty filename")
        return jsonify({
            "status": "error",
            "message": "Invalid filename. Please provide a valid audio file.",
            "dominant_emotion": None,
            "confidence": 0
        }), 400
    
    try:
        # Sanitize filename
        filename = werkzeug.utils.secure_filename(file.filename)
        
        # Validate file extension
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext not in ALLOWED_AUDIO_EXTENSIONS:
            logger.warning(f"Invalid file extension: {file_ext}")
            return jsonify({
                "status": "error",
                "message": f"Invalid file format. Supported formats: {', '.join(ALLOWED_AUDIO_EXTENSIONS)}",
                "dominant_emotion": None,
                "confidence": 0
            }), 400
        
        # Add extension if missing
        if '.' not in filename:
            filename += '.wav'
        
        # Create unique filename to avoid collisions
        import uuid
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Save file
        file.save(file_path)
        logger.info(f"Audio file saved: {unique_filename}")
        
        # Extract features
        extracted_features = processor.extract_features(file_path)
        
        if extracted_features is None:
            logger.error(f"Feature extraction failed for {unique_filename}")
            return jsonify({
                "status": "error",
                "message": "Failed to process audio file. Please ensure the file is a valid audio format.",
                "dominant_emotion": None,
                "confidence": 0
            }), 400
        
        # Get prediction
        prediction_result = model_engine.predict_emotion(extracted_features)
        
        # Log successful prediction
        if prediction_result.get("status") == "success":
            logger.info(f"Prediction successful: {prediction_result.get('dominant_emotion')} ({prediction_result.get('confidence')}%)")
        else:
            logger.error(f"Prediction failed: {prediction_result.get('message')}")
        
        return jsonify(prediction_result), 200
        
    except Exception as e:
        logger.error(f"Unexpected error in prediction endpoint: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "message": "An unexpected error occurred while processing your audio.",
            "dominant_emotion": None,
            "confidence": 0
        }), 500
        
    finally:
        # Clean up uploaded file
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.debug(f"Cleaned up temporary file: {unique_filename}")
        except Exception as e:
            logger.warning(f"Failed to clean up temporary file: {str(e)}")


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error."""
    logger.warning("File upload exceeded maximum size")
    return jsonify({
        "status": "error",
        "message": f"File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024}MB",
        "dominant_emotion": None,
        "confidence": 0
    }), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "status": "error",
        "message": "Resource not found",
        "dominant_emotion": None,
        "confidence": 0
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        "status": "error",
        "message": "Internal server error. Please try again later.",
        "dominant_emotion": None,
        "confidence": 0
    }), 500


if __name__ == '__main__':
    # Get environment for proper configuration
    is_production = os.getenv('FLASK_ENV') == 'production'
    
    logger.info(f"Starting VOXANALYTICA application (Production: {is_production})")
    
    app.run(
        debug=not is_production,  # Debug mode OFF in production
        host='0.0.0.0',
        port=7860,  # Hugging Face Spaces default port
        use_reloader=False
    )
