import os
import sys
import tensorflow as tf
from flask import Flask
from typing import List

# Ensure standard output supports UTF-8 characters (like checkmarks) on all terminals
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# Patch Keras Dense layer to pop quantization_config, preventing deserialization crashes
try:
    from keras.layers import Dense
    old_init = Dense.__init__
    def patched_init(self, *args, **kwargs):
        kwargs.pop('quantization_config', None)
        return old_init(self, *args, **kwargs)
    Dense.__init__ = patched_init
except Exception:
    pass

class ModelLoader:
    """
    Singleton-like loader class designed to initialize, load, and manage CNN models 
    in-memory during application startup to avoid costly reloads during HTTP requests.
    """
    def __init__(self) -> None:
        # Dictionary caching the loaded Keras models in memory
        self._models = {}
        # Mapping model identifiers to their configuration variable names
        self._config_mapping = {
            'vgg16': 'VGG16_MODEL_PATH',
            'resnet50': 'RESNET50_MODEL_PATH',
            'efficientnetb3': 'EFFICIENTNETB3_MODEL_PATH'
        }

    def load_models(self, app: Flask) -> None:
        """
        Loads VGG16 and ResNet50 Keras models into memory.
        If a model path is unconfigured or the file is missing, displays a clear
        error message to stderr/stdout and raises an exception to block Flask startup.
        """
        for model_name, config_key in self._config_mapping.items():
            model_path = app.config.get(config_key)
            
            # Print exact log line to initiate loading process
            print(f"Loading {model_name.upper()} model...")

            if not model_path:
                print(f"CRITICAL ERROR: Configuration variable '{config_key}' is missing or empty.")
                raise ValueError(f"Configuration key '{config_key}' is not set.")

            # Validate file existence before calling keras load API to prevent startup
            if not os.path.exists(model_path):
                print(f"\nCRITICAL ERROR: Trained model file is missing at path: {os.path.abspath(model_path)}")
                print("Application startup aborted. Please ensure models are generated or placed in the configured directories.\n")
                raise FileNotFoundError(f"Trained model for {model_name.upper()} not found at {os.path.abspath(model_path)}")

            try:
                # Load the .keras model into memory
                self._models[model_name] = tf.keras.models.load_model(model_path)
                print(f"✓ {model_name.upper()} loaded\n")
            except Exception as e:
                print(f"\nCRITICAL ERROR: Keras loading failed for model file at {model_path}. Error: {str(e)}\n")
                raise RuntimeError(f"Failed to load {model_name.upper()} Keras model: {str(e)}")

        print("All models loaded successfully.")

    def get_model(self, model_name: str) -> tf.keras.Model:
        """
        Retrieves the cached in-memory Keras model by its name.
        
        Raises:
            ValueError: If the requested model name is invalid or unsupported.
            RuntimeError: If the model has not been loaded yet.
        """
        clean_name = model_name.strip().lower()
        if clean_name not in self._config_mapping:
            raise ValueError(
                f"Invalid model name '{model_name}'. "
                f"Supported models are: {self.get_available_models()}"
            )

        model = self._models.get(clean_name)
        if model is None:
            raise RuntimeError(f"Model '{clean_name}' has not been loaded during initialization.")

        return model

    def get_available_models(self) -> List[str]:
        """
        Returns a list of supported model name strings.
        """
        return list(self._config_mapping.keys())
