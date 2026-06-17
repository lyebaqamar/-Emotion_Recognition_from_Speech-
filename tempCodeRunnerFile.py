import librosa
import numpy as np
import os

class AudioProcessor:
    def __init__(self, sr=22050, n_mfcc=30, duration=2.5):
        self.sr = sr
        self.n_mfcc = n_mfcc
        self.max_pad_len = int((sr * duration) / 512) + 1 # Target time frames for 2.5s window

    def extract_features(self, file_path):
        """
        Loads an audio file, truncates/pads it to a fixed length, and extracts MFCCs.
        Optimized for real-time inference pipelines.
        """
        try:
            # 1. Load audio with fixed sample rate and convert to mono
            y, sr = librosa.load(file_path, sr=self.sr, mono=True)
            
            # 2. Pre-processing: Trim leading and trailing silence
            y, _ = librosa.effects.trim(y, top_db=20)
            
            # 3. Enforce fixed length (Pad if short, truncate if long)
            target_length = int(self.sr * 2.5) # 2.5 seconds fixed frame
            if len(y) < target_length:
                y = np.pad(y, (0, target_length - len(y)), mode='constant')
            else:
                y = y[:target_length]
                
            # 4. Extract Mel-Frequency Cepstral Coefficients (MFCCs)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=self.n_mfcc, n_fft=2048, hop_length=512)
            
            # 5. Delta and Delta-Delta MFCCs (Captures dynamic transitions in speech)
            delta_mfccs = librosa.feature.delta(mfccs)
            delta2_mfccs = librosa.feature.delta(mfccs, order=2)
            
            # Combine features vertically (Shape becomes: [30 * 3, time_frames])
            features = np.vstack([mfccs, delta_mfccs, delta2_mfccs])
            
            # Take the mean across time frames to create a robust structural feature vector
            feature_vector = np.mean(features.T, axis=0)
            
            return feature_vector
            
        except Exception as e:
            print(f"Error processing audio file {file_path}: {str(e)}")
            return None
        