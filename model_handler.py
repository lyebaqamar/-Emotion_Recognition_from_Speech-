import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Conv1D, MaxPooling1D, Flatten, BatchNormalization
import logging
from typing import Optional, Dict, List
import os

logger = logging.getLogger(__name__)


class EmotionModelHandler:
    """
    Speech Emotion Recognition model handler using 1D CNN architecture.
    
    This class manages the CNN model for emotion classification from audio features.
    The model is trained to classify 8 distinct emotional states from MFCC features.
    """
    
    def __init__(self, model_path: Optional[str] = None) -> None:
        """
        Initialize the emotion model handler.
        
        Args:
            model_path: Optional path to pre-trained model weights. If None, creates a new model.
        """
        self.emotions: List[str] = [
            'Neutral', 'Calm', 'Happy', 'Sad', 'Angry', 'Fearful', 'Disgust', 'Surprised'
        ]
        self.input_shape: tuple = (90, 1)
        self.model_path = model_path
        
        try:
            self.model = self._build_or_load_model()
            logger.info(f"Model initialized successfully with {len(self.emotions)} emotion classes")
        except Exception as e:
            logger.error(f"Failed to initialize model: {str(e)}")
            raise
        
    def _build_or_load_model(self) -> Sequential:
        """
        Build a new CNN model or load pre-trained weights if available.
        
        Returns:
            Sequential: Compiled Keras model for emotion classification
        """
        model = self._build_cnn_architecture()
        
        # Attempt to load pre-trained weights if path provided
        if self.model_path and os.path.exists(self.model_path):
            try:
                model.load_weights(self.model_path)
                logger.info(f"Loaded pre-trained weights from {self.model_path}")
            except Exception as e:
                logger.warning(f"Could not load pre-trained weights: {str(e)}. Using fresh model.")
        
        return model
        
    def _build_cnn_architecture(self) -> Sequential:
        """
        Build 1D CNN architecture for speech emotion recognition.
        
        Returns:
            Sequential: Uncompiled Keras Sequential model
        """
        model = Sequential([
            Conv1D(64, kernel_size=5, strides=1, padding='same', 
                  activation='relu', input_shape=self.input_shape, name='conv1d_1'),
            BatchNormalization(),
            MaxPooling1D(pool_size=5, strides=2, padding='same'),
            
            Conv1D(128, kernel_size=5, strides=1, padding='same', 
                  activation='relu', name='conv1d_2'),
            BatchNormalization(),
            MaxPooling1D(pool_size=5, strides=2, padding='same'),
            Dropout(0.3),
            
            Conv1D(256, kernel_size=3, strides=1, padding='same', 
                  activation='relu', name='conv1d_3'),
            BatchNormalization(),
            MaxPooling1D(pool_size=3, strides=2, padding='same'),
            Dropout(0.4),
            
            Flatten(),
            Dense(128, activation='relu', name='dense_1'),
            Dropout(0.3),
            Dense(len(self.emotions), activation='softmax', name='output')
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model

    def predict_emotion(self, feature_vector: Optional[np.ndarray]) -> Dict:
        """
        Predict emotion from audio feature vector.
        
        Args:
            feature_vector: Numpy array of audio features (90 dimensions)
            
        Returns:
            Dict: Prediction result with dominant emotion, confidence, and probability breakdown
            
        Raises:
            ValueError: If feature vector is invalid
        """
        if feature_vector is None:
            logger.error("Invalid feature vector: None received")
            return {
                "status": "error",
                "message": "Invalid feature array: received None",
                "dominant_emotion": "Error",
                "confidence": 0.0,
                "breakdown": {}
            }
        
        if not isinstance(feature_vector, np.ndarray) or feature_vector.shape != (90,):
            logger.error(f"Invalid feature vector shape: {feature_vector.shape if isinstance(feature_vector, np.ndarray) else 'not an array'}")
            return {
                "status": "error",
                "message": f"Invalid feature vector shape. Expected (90,), got {feature_vector.shape}",
                "dominant_emotion": "Error",
                "confidence": 0.0,
                "breakdown": {}
            }
        
        try:
            # Reshape for model input: (90,) -> (1, 90, 1)
            features_reshaped = feature_vector.reshape(1, 90, 1).astype(np.float32)
            
            # Get model predictions
            predictions = self.model.predict(features_reshaped, verbose=0)[0]
            
            # Create results dictionary
            results = {}
            for idx, emotion in enumerate(self.emotions):
                results[emotion] = float(predictions[idx] * 100)
            
            # Sort by confidence
            sorted_emotions = sorted(results.items(), key=lambda x: x[1], reverse=True)
            top_emotion, top_confidence = sorted_emotions[0]
            
            logger.debug(f"Prediction: {top_emotion} ({top_confidence:.2f}%)")
            
            return {
                "status": "success",
                "dominant_emotion": top_emotion,
                "confidence": round(top_confidence, 2),
                "breakdown": {k: round(v, 2) for k, v in sorted_emotions}
            }
            
        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            return {
                "status": "error",
                "message": f"Prediction failed: {str(e)}",
                "dominant_emotion": "Error",
                "confidence": 0.0,
                "breakdown": {}
            }
    