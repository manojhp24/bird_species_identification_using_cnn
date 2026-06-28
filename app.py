# app.py
# Application entry point that initializes the Flask application and registers blueprints.
from flask import Flask
from config import Config
from routes.main import main_bp
from services.model_loader import ModelLoader
from services.image_preprocessing import ImagePreprocessor
from services.predictor import Predictor

# Global instance of the ModelLoader to load models on boot
model_loader = ModelLoader()

def create_app() -> Flask:
    """
    Application factory pattern to create, configure, and register services in Flask.
    """
    app = Flask(__name__)
    
    # Load settings from Config object
    app.config.from_object(Config)
    
    # Initialize and load models once on application startup
    model_loader.load_models(app)
    
    # Instantiate ImagePreprocessor and Predictor
    preprocessor = ImagePreprocessor()
    predictor = Predictor(
        model_loader=model_loader,
        preprocessor=preprocessor,
        class_names_path=app.config['CLASS_NAMES_PATH']
    )
    
    # Bind loader and predictor to app context for reference inside blueprints
    app.model_loader = model_loader
    app.predictor = predictor
    
    # Register blueprints
    app.register_blueprint(main_bp)
    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)