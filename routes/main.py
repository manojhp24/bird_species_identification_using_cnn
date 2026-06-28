import os
from flask import Blueprint, render_template, request, current_app
from services.upload_service import save_uploaded_file, UploadError
from services.predictor import PredictorError

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """
    Renders the main upload page with available models in the dropdown.
    """
    models = current_app.model_loader.get_available_models()
    return render_template('index.html', models=models)

@main_bp.route('/predict', methods=['POST'])
def predict():
    """
    Coordinates file uploading, model validation, and calling the Predictor service.
    Renders the results page on success, or stays on the index page with error alerts.
    """
    print("Received prediction request...")
    models = current_app.model_loader.get_available_models()
    
    if 'file' not in request.files:
        print("Request completed.")
        return render_template('index.html', error_message="No image file provided in the request.", models=models)

    file = request.files['file']
    model_name = request.form.get('model', '').strip().lower()

    # 1. Validate file selected
    if not file or file.filename == '':
        print("Request completed.")
        return render_template('index.html', error_message="No file selected. Please choose a bird image to upload.", models=models)

    # 2. Validate selected model name
    if model_name not in models:
        print("Request completed.")
        return render_template('index.html', error_message=f"Unsupported model selected. Supported models: {models}", models=models)

    try:
        # 3. Save uploaded image
        print("Saving uploaded image...")
        saved_filename = save_uploaded_file(file)
        
        # Resolve target local path to run preprocessing/inference on
        upload_dir = current_app.config.get('UPLOAD_FOLDER', 'static/uploads')
        local_path = os.path.join(upload_dir, saved_filename)
        
        # 4. Call prediction service
        print("Calling prediction service...")
        result = current_app.predictor.predict(local_path, model_name)
        
        # Web-accessible path for browser rendering
        image_url = f"/static/uploads/{saved_filename}"

        # 5. Render result page
        print("Rendering result page...")
        print("Request completed.")
        return render_template(
            'result.html',
            image_path=image_url,
            predicted_species=result['predicted_species'],
            confidence_score=result['confidence'],
            model_name=result['model'],
            prediction_time=result['prediction_time'],
            top_predictions=result['top5_predictions']
        )

    except (UploadError, PredictorError) as e:
        print("Request completed.")
        return render_template('index.html', error_message=str(e), models=models)
    except Exception as e:
        # Log details to Flask logs, but keep user alert message generic
        current_app.logger.error(f"Unexpected prediction pipeline error: {str(e)}", exc_info=True)
        print("Request completed.")
        return render_template(
            'index.html',
            error_message="An internal server error occurred while processing your request. Please try again later.",
            models=models
        )

@main_bp.app_errorhandler(413)
def request_entity_too_large(error):
    """
    Flask error handler to catch files exceeding the MAX_CONTENT_LENGTH setting.
    """
    # Fetch available models so the dropdown still renders on error
    models = current_app.model_loader.get_available_models()
    return render_template('index.html', error_message="Upload failed: File size exceeds the maximum limit of 10MB.", models=models), 413
