import json
import time
import numpy as np
from typing import Dict, Any, List

class PredictorError(Exception):
    """Custom exception raised when prediction operations fail."""
    pass

class Predictor:
    """
    A service class that orchestrates ModelLoader and ImagePreprocessor
    to perform bird species classification using a selected CNN architecture.
    """
    def __init__(self, model_loader: Any, preprocessor: Any, class_names_path: str) -> None:
        """
        Initializes the predictor with dependency-injected model loader and image preprocessor,
        and loads class names mapping configuration from JSON.
        """
        self.model_loader = model_loader
        self.preprocessor = preprocessor
        self.class_names_path = class_names_path
        self.class_names = []
        self._load_class_names()

    def _load_class_names(self) -> None:
        """
        Helper method to parse class names from config JSON path.
        """
        try:
            with open(self.class_names_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            if isinstance(data, list):
                self.class_names = data
            elif isinstance(data, dict):
                # Handle name-to-index (e.g. {"Crow": 1}) or index-to-name (e.g. {"1": "Crow"}) formatting
                temp_list = [None] * len(data)
                for k, v in data.items():
                    if k.isdigit():
                        temp_list[int(k)] = v
                    elif isinstance(v, int):
                        temp_list[v] = k
                self.class_names = temp_list
            else:
                raise ValueError("JSON must contain either a List or a Map of class names.")
                
            if not self.class_names or any(x is None for x in self.class_names):
                raise ValueError("Parsed class names array is empty or contains incomplete indexing mapping.")
        except Exception as e:
            raise PredictorError(f"Prediction initialization failed: Unable to load class names. Detail: {str(e)}")

    def predict(self, image_source: Any, model_name: str) -> Dict[str, Any]:
        """
        Performs end-to-end bird species identification on an image using the selected model.
        
        Args:
            image_source: Image file path string or file-like stream object.
            model_name: The CNN model key ('vgg16', 'resnet50', 'efficientnetb3').
            
        Returns:
            Dict[str, Any]: Structured prediction results with predicted species,
                            confidence percentage, selected model, inference time,
                            and the sorted list of top-5 class probabilities.
                            
        Raises:
            PredictorError: If validation, model loading, preprocessing, or inference fails.
        """
        print("Prediction started...")
        start_time = time.perf_counter()

        # 1. Validate class names existence
        if not self.class_names or len(self.class_names) == 0:
            raise PredictorError(f"Prediction failed: Empty class names list loaded from {self.class_names_path}")

        # 2. Retrieve loaded model from memory
        print("Loading selected model...")
        try:
            model = self.model_loader.get_model(model_name)
        except Exception as e:
            raise PredictorError(f"Prediction failed: Model retrieval error. Detail: {str(e)}")

        # 3. Preprocess the image
        print("Preprocessing image...")
        try:
            processed_tensor, _ = self.preprocessor.preprocess(image_source, model_name)
        except Exception as e:
            raise PredictorError(f"Prediction failed: Image preprocessing failure. Detail: {str(e)}")

        # 4. Run model inference
        print("Running inference...")
        try:
            # Run feed-forward model pass
            predictions = model.predict(processed_tensor, verbose=0)
        except Exception as e:
            raise PredictorError(f"Prediction failed: Inference execution failure. Detail: {str(e)}")

        # 5. Process inference probabilities
        try:
            # Flatten to 1D array of class probabilities
            probabilities = predictions[0]
            
            # Primary prediction identification
            predicted_idx = int(np.argmax(probabilities))
            if predicted_idx >= len(self.class_names):
                predicted_species = f"Unknown Species (Index {predicted_idx})"
            else:
                predicted_species = self.class_names[predicted_idx]

            # Primary confidence calculation
            primary_confidence = float(probabilities[predicted_idx]) * 100
            primary_confidence_rounded = round(primary_confidence, 2)

            # 6. Generate sorted Top-5 predictions
            print("Generating Top-5 predictions...")
            # Sort indices descending by probability score
            top_indices = np.argsort(probabilities)[::-1][:5]
            
            top5_list = []
            for idx in top_indices:
                idx_val = int(idx)
                species_name = self.class_names[idx_val] if idx_val < len(self.class_names) else f"Unknown (Index {idx_val})"
                conf_val = float(probabilities[idx_val]) * 100
                top5_list.append({
                    "species": species_name,
                    "confidence": round(conf_val, 2)
                })
        except Exception as e:
            raise PredictorError(f"Prediction failed: Result post-processing failure. Detail: {str(e)}")

        prediction_time = time.perf_counter() - start_time
        prediction_time_rounded = round(prediction_time, 2)

        # Normalize model key to clean display name
        display_names = {
            "vgg16": "VGG16",
            "resnet50": "ResNet50",
            "efficientnetb3": "EfficientNetB3"
        }
        display_model = display_names.get(model_name.lower().strip(), model_name)

        print("Prediction completed successfully.")
        
        return {
            "predicted_species": predicted_species,
            "confidence": primary_confidence_rounded,
            "model": display_model,
            "prediction_time": prediction_time_rounded,
            "top5_predictions": top5_list
        }
