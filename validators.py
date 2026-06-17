"""
Utility functions for input validation and error handling.
"""

import os
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_audio_file(file_path: str, max_size: int = None, 
                       allowed_extensions: set = None) -> Tuple[bool, str]:
    """
    Validate audio file path, size, and extension.
    
    Args:
        file_path: Path to audio file
        max_size: Maximum file size in bytes (None for no limit)
        allowed_extensions: Set of allowed file extensions (e.g., {'.wav', '.mp3'})
    
    Returns:
        Tuple of (is_valid, message)
    """
    
    if not file_path:
        return False, "File path is empty"
    
    if not os.path.exists(file_path):
        return False, f"File does not exist: {file_path}"
    
    if not os.path.isfile(file_path):
        return False, f"Path is not a file: {file_path}"
    
    # Check file extension
    if allowed_extensions:
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in allowed_extensions:
            return False, f"File extension {ext} not allowed. Allowed: {allowed_extensions}"
    
    # Check file size
    if max_size:
        file_size = os.path.getsize(file_path)
        if file_size > max_size:
            size_mb = file_size / 1024 / 1024
            max_mb = max_size / 1024 / 1024
            return False, f"File too large: {size_mb:.2f}MB (max: {max_mb:.2f}MB)"
    
    return True, "File validation passed"


def validate_feature_vector(features, expected_shape: tuple = (90,)) -> Tuple[bool, str]:
    """
    Validate feature vector shape and type.
    
    Args:
        features: Feature vector to validate
        expected_shape: Expected shape of feature vector
    
    Returns:
        Tuple of (is_valid, message)
    """
    
    if features is None:
        return False, "Feature vector is None"
    
    try:
        import numpy as np
        
        if not isinstance(features, np.ndarray):
            return False, f"Features must be numpy array, got {type(features)}"
        
        if features.shape != expected_shape:
            return False, f"Invalid feature shape: {features.shape}, expected {expected_shape}"
        
        if not np.isfinite(features).all():
            return False, "Feature vector contains NaN or Inf values"
        
        return True, "Feature vector validation passed"
        
    except Exception as e:
        return False, f"Error validating features: {str(e)}"


def validate_prediction_result(result: dict) -> Tuple[bool, str]:
    """
    Validate emotion prediction result structure.
    
    Args:
        result: Prediction result dictionary
    
    Returns:
        Tuple of (is_valid, message)
    """
    
    if not isinstance(result, dict):
        return False, "Result must be a dictionary"
    
    required_fields = {'status', 'dominant_emotion', 'confidence'}
    missing_fields = required_fields - set(result.keys())
    
    if missing_fields:
        return False, f"Missing required fields: {missing_fields}"
    
    if result.get('status') not in ['success', 'error']:
        return False, f"Invalid status: {result.get('status')}"
    
    if result.get('status') == 'success':
        if not isinstance(result.get('confidence'), (int, float)):
            return False, "Confidence must be numeric"
        
        if result.get('confidence') < 0 or result.get('confidence') > 100:
            return False, f"Confidence out of range: {result.get('confidence')}"
        
        if not result.get('dominant_emotion'):
            return False, "Dominant emotion is empty"
    
    return True, "Prediction result validation passed"


def safe_get_dict_value(dictionary: dict, key: str, default=None, 
                        expected_type=None):
    """
    Safely get dictionary value with type checking.
    
    Args:
        dictionary: Dictionary to get value from
        key: Key to retrieve
        default: Default value if key not found
        expected_type: Expected type of value (for validation)
    
    Returns:
        Value or default if not found
    
    Raises:
        TypeError: If value type doesn't match expected_type
    """
    
    value = dictionary.get(key, default)
    
    if value is not None and expected_type and not isinstance(value, expected_type):
        raise TypeError(f"Expected {expected_type.__name__}, got {type(value).__name__}")
    
    return value
