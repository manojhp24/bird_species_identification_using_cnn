import os
import io
import numpy as np
import tensorflow as tf
from PIL import Image
from typing import Tuple, Union, Any

# Define a configuration mapping for all supported CNN models.
# This makes it easy to register new models by only updating this dictionary.
MODEL_CONFIG = {
    "vgg16": {
        "input_size": (224, 224),
        "preprocess_fn": tf.keras.applications.vgg16.preprocess_input,
        "display_name": "VGG16"
    },
    "resnet50": {
        "input_size": (224, 224),
        "preprocess_fn": tf.keras.applications.resnet50.preprocess_input,
        "display_name": "ResNet50"
    },
    "efficientnetb3": {
        "input_size": (300, 300),  # EfficientNetB3 is designed for 300x300 inputs
        "preprocess_fn": tf.keras.applications.efficientnet.preprocess_input,
        "display_name": "EfficientNetB3"
    }
}

class PreprocessingError(Exception):
    """Custom exception raised when image loading, format conversion, or preprocessing fails."""
    pass

class ImagePreprocessor:
    """
    A service class responsible for reading, resizing, converting, and applying model-specific
    preprocessing transformations on input images before running them through the CNN models.
    """
    
    def preprocess(self, image_source: Union[str, Any], model_name: str) -> Tuple[np.ndarray, Image.Image]:
        """
        Reads, converts, resizes, and preprocesses an image source to prepare it for CNN inference.
        
        Args:
            image_source: An image file path string or a file-like object (e.g. Werkzeug FileStorage).
            model_name: String identifier of the target CNN model (e.g., 'vgg16', 'resnet50', 'efficientnetb3').
            
        Returns:
            Tuple[np.ndarray, Image.Image]:
                - processed_image: Preprocessed image tensor with shape (1, H, W, 3).
                - original_pil_image: Original loaded PIL Image in RGB format.
                
        Raises:
            PreprocessingError: If any stage of the loading or processing pipeline fails.
        """
        # 1. Validate and retrieve model configurations
        clean_model_name = model_name.strip().lower()
        if clean_model_name not in MODEL_CONFIG:
            raise PreprocessingError(
                f"Unsupported model: '{model_name}'. "
                f"Supported models are: {list(MODEL_CONFIG.keys())}"
            )
            
        config = MODEL_CONFIG[clean_model_name]
        input_size = config["input_size"]
        preprocess_fn = config["preprocess_fn"]
        display_name = config["display_name"]
        
        # 2. Read and verify image safely
        print("Reading image...")
        try:
            if isinstance(image_source, str):
                # Ensure the local path exists
                if not os.path.exists(image_source):
                    raise PreprocessingError(f"Image file does not exist at path: {image_source}")
                
                # Verify file integrity
                with Image.open(image_source) as temp_img:
                    temp_img.verify()
                
                # Re-open for actual operations
                pil_img = Image.open(image_source)
            elif hasattr(image_source, "read"):
                # Handle Werkzeug FileStorage or file-like streams
                image_source.seek(0)
                file_bytes = image_source.read()
                image_source.seek(0)  # Reset pointer to start for safety
                
                if not file_bytes:
                    raise PreprocessingError("Uploaded image file stream is empty.")
                
                # Verify stream integrity
                with Image.open(io.BytesIO(file_bytes)) as temp_img:
                    temp_img.verify()
                
                # Re-open stream for actual operations
                pil_img = Image.open(io.BytesIO(file_bytes))
            else:
                raise PreprocessingError("Invalid image source type. Expected a file path string or a file-like object.")
        except PreprocessingError as pe:
            raise pe
        except Exception as e:
            raise PreprocessingError(f"Corrupted or invalid image: Failed to open image. Detail: {str(e)}")

        # 3. Convert image format to RGB
        print("Converting image to RGB...")
        try:
            # Convert to RGB mode (handles PNG alpha channels or grayscale conversions)
            rgb_img = pil_img.convert("RGB")
            
            # Keep a separate, detached copy of the original PIL image to return
            original_pil = rgb_img.copy()
        except Exception as e:
            raise PreprocessingError(f"Failed to process image format / convert to RGB: {str(e)}")
            
        # 4. Resize the image
        w, h = input_size
        print(f"Resizing image to {w}x{h}...")
        try:
            resized_img = rgb_img.resize((w, h), Image.Resampling.BILINEAR)
        except Exception as e:
            raise PreprocessingError(f"Failed to resize image to target dimensions ({w}x{h}): {str(e)}")
            
        # 5. Convert to NumPy array & expand dimensions to (1, H, W, 3)
        try:
            img_array = np.array(resized_img, dtype=np.float32)
            expanded_img = np.expand_dims(img_array, axis=0)
        except Exception as e:
            raise PreprocessingError(f"Failed to convert image to NumPy array: {str(e)}")
            
        # 6. Apply Keras model-specific preprocessing function
        print(f"Applying {display_name} preprocessing...")
        try:
            if preprocess_fn is not None:
                processed_img = preprocess_fn(expanded_img)
            else:
                processed_img = expanded_img
        except Exception as e:
            raise PreprocessingError(f"Failed during Keras preprocessing operations: {str(e)}")
            
        print("Image preprocessing completed successfully.")
        return processed_img, original_pil
