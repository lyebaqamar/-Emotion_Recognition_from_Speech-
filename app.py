from flask import Flask, render_template, request, jsonify
from audio_processor import AudioProcessor
from model_handler import EmotionModelHandler
import os
import werkzeug

app = Flask(__name__)
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize core microservices
processor = AudioProcessor()
model_engine = EmotionModelHandler()

@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def process_audio_endpoint():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file payload found in the request context."}), 400
        
    file = request.files['audio']
    if file.filename == '':
        return jsonify({"error": "Null filename reference pointer."}), 400
        
    if file:
        # Secure file naming convention to protect server directories
        filename = werkzeug.utils.secure_filename(file.filename)
        # Ensure correct extension fallback for blob blobs recorded via mediaRecorder
        if '.' not in filename:
            filename += '.wav'
            
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # 1. Feature pipeline ingestion
        extracted_features = processor.extract_features(file_path)
        
        # 2. Run inference via neural network layer
        prediction_payload = model_engine.predict_emotion(extracted_features)
        
        # Clean up temporary storage footprint
        try:
            os.remove(file_path)
        except Exception:
            pass
            
        return jsonify(prediction_payload)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
    