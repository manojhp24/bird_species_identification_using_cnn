import os

class Config:
    # Directory to store uploaded bird images
    UPLOAD_FOLDER = os.path.join('static', 'uploads')
    
    # Supported image extensions
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    
    # Maximum allowed payload size: 10 MB
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    
    # Secret key for session signing (should be loaded from environment variable in production)
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev_key_bird_species_identification_9921')

    # CNN Model File Paths
    VGG16_MODEL_PATH = os.path.join('models', 'bird_species_vgg16.keras')
    RESNET50_MODEL_PATH = os.path.join('models', 'bird_classifier_resnet50.keras')
    EFFICIENTNETB3_MODEL_PATH = os.path.join('models', 'efficientnetb3_best.keras')
    CLASS_NAMES_PATH = os.path.join('models', 'class_names.json')
