import librosa
import numpy as np
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class AudioProcessor:
    """
    Audio feature extraction for speech emotion recognition.
    
    Extracts MFCC features and their derivatives from audio signals.
    """
    
    def __init__(self, sr: int = 22050, n_mfcc: int = 30, duration: float = 2.5) -> None:
        """
        Initialize audio processor with feature extraction parameters.
        
        Args:
            sr: Sample rate in Hz (default: 22050)
            n_mfcc: Number of MFCC coefficients (default: 30)
            duration: Target audio duration in seconds (default: 2.5)
        """
        self.sr = sr
        self.n_mfcc = n_mfcc
        self.duration = duration
        self.target_length = int(sr * duration)
        
        logger.info(f"AudioProcessor initialized - SR: {sr}Hz, MFCC: {n_mfcc}, Duration: {duration}s")

    def extract_features(self, file_path: str) -> Optional[np.ndarray]:
        """
        Extract MFCC features from audio file.
        
        Process:
        1. Load audio file at specified sample rate
        2. Trim silence from audio
        3. Normalize to target duration (pad or truncate)
        4. Compute MFCC coefficients
        5. Extract delta (velocity) features
        6. Extract delta-delta (acceleration) features
        7. Aggregate features into single vector
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Numpy array of shape (90,) containing aggregated features, or None if error
        """
        
        if not file_path or not os.path.exists(file_path):
            logger.error(f"Audio file not found: {file_path}")
            return None
        
        try:
            # Load audio file
            logger.debug(f"Loading audio file: {file_path}")
            y, sr = librosa.load(file_path, sr=self.sr, mono=True)
            logger.debug(f"Audio loaded - Original length: {len(y)} samples")
            
            # Trim silence
            y, _ = librosa.effects.trim(y, top_db=20)
            logger.debug(f"Silence trimmed - New length: {len(y)} samples")
            
            # Normalize to target duration
            if len(y) < self.target_length:
                # Pad with zeros
                y = np.pad(y, (0, self.target_length - len(y)), mode='constant')
                logger.debug(f"Audio padded to {len(y)} samples")
            else:
                # Truncate
                y = y[:self.target_length]
                logger.debug(f"Audio truncated to {len(y)} samples")
            
            # Extract MFCC features
            mfccs = librosa.feature.mfcc(
                y=y, 
                sr=sr, 
                n_mfcc=self.n_mfcc,
                n_fft=2048,
                hop_length=512
            )
            logger.debug(f"MFCC shape: {mfccs.shape}")
            
            # Extract delta features (first derivative)
            delta_mfccs = librosa.feature.delta(mfccs)
            
            # Extract delta-delta features (second derivative)
            delta2_mfccs = librosa.feature.delta(mfccs, order=2)
            
            # Stack all features
            features = np.vstack([mfccs, delta_mfccs, delta2_mfccs])
            logger.debug(f"Stacked features shape: {features.shape}")
            
            # Aggregate features over time (mean)
            feature_vector = np.mean(features.T, axis=0)
            logger.debug(f"Aggregated feature vector shape: {feature_vector.shape}")
            
            # Validate output shape
            if feature_vector.shape != (90,):
                logger.error(f"Invalid feature vector shape: {feature_vector.shape}, expected (90,)")
                return None
            
            logger.info(f"Features extracted successfully - Vector shape: {feature_vector.shape}")
            return feature_vector
            
        except librosa.exceptions.LibrosaException as e:
            logger.error(f"Librosa error processing audio: {str(e)}")
            return None
            
        except ValueError as e:
            logger.error(f"Value error processing audio: {str(e)}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error processing audio: {str(e)}", exc_info=True)
            return None

        