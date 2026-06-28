// static/js/script.js
// Client-side JavaScript handling file upload previews, validation, and loading indicators.

document.addEventListener('DOMContentLoaded', () => {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');
    const validationError = document.getElementById('validationError');
    const imagePreviewContainer = document.getElementById('imagePreviewContainer');
    const imagePreview = document.getElementById('imagePreview');
    const removeImageBtn = document.getElementById('removeImageBtn');
    const imageFilename = document.getElementById('imageFilename');
    const previewDimensions = document.getElementById('previewDimensions');
    const uploadForm = document.getElementById('uploadForm');
    const predictBtn = document.getElementById('predictBtn');
    const spinner = document.getElementById('spinner');
    const btnText = document.getElementById('btnText');

    const successBanner = document.getElementById('successBanner');
    const errorBanner = document.getElementById('errorBanner');

    const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB in bytes
    const ALLOWED_TYPES = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp'];

    // Trigger file selection dialog when clicking on the dropzone
    if (dropzone && fileInput) {
        dropzone.addEventListener('click', () => {
            fileInput.click();
        });

        // Highlight dropzone on dragover
        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.remove('border-gray-300');
            dropzone.classList.add('border-green-500', 'bg-green-50/10');
        });

        // Remove highlights on dragleave
        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('border-green-500', 'bg-green-50/10');
            dropzone.classList.add('border-gray-300');
        });

        // Handle drop event
        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('border-green-500', 'bg-green-50/10');
            dropzone.classList.add('border-gray-300');

            if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                const file = e.dataTransfer.files[0];
                fileInput.files = e.dataTransfer.files; // Assign files to real input
                handleFileSelection(file);
            }
        });
    }

    // Handle standard file selection change
    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            if (e.target.files && e.target.files.length > 0) {
                handleFileSelection(e.target.files[0]);
            }
        });
    }

    // Handle removing the selected image
    if (removeImageBtn) {
        removeImageBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // Avoid triggering dropzone click
            clearFileSelection();
        });
    }

    // Process selected file
    function handleFileSelection(file) {
        // Clear previous validation and backend status messages
        hideError();
        clearBackendBanners();

        // 1. Validate File Format
        if (!ALLOWED_TYPES.includes(file.type)) {
            showError('Invalid file format. Please upload a PNG, JPG, JPEG, or WEBP image.');
            clearFileSelection();
            return;
        }

        // 2. Validate File Size
        if (file.size > MAX_FILE_SIZE) {
            showError('File is too large. Maximum size allowed is 10MB.');
            clearFileSelection();
            return;
        }

        // 3. Show Image Preview & Enable Action
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            imageFilename.textContent = `${file.name} (${formatBytes(file.size)})`;
            
            // Extract resolution dimensions dynamically
            const tempImg = new Image();
            tempImg.onload = function() {
                if (previewDimensions) {
                    previewDimensions.textContent = `${this.width} × ${this.height} px`;
                }
            };
            tempImg.src = e.target.result;

            imagePreviewContainer.classList.remove('hidden');
            imagePreviewContainer.classList.add('flex');
            
            // Enable Predict Button
            if (predictBtn) {
                predictBtn.disabled = false;
            }
            
            // Scroll preview into view
            imagePreviewContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        };
        reader.readAsDataURL(file);
    }

    // Reset file input, preview container, and Predict button
    function clearFileSelection() {
        if (fileInput) fileInput.value = '';
        if (imagePreviewContainer) {
            imagePreviewContainer.classList.add('hidden');
            imagePreviewContainer.classList.remove('flex');
        }
        if (imagePreview) imagePreview.src = '#';
        if (imageFilename) imageFilename.textContent = '';
        if (previewDimensions) previewDimensions.textContent = 'Loading...';
        
        // Disable Predict Button
        if (predictBtn) {
            predictBtn.disabled = true;
        }
    }

    // Display error message
    function showError(message) {
        if (validationError) {
            validationError.textContent = message;
            validationError.classList.remove('hidden');
        }
    }

    // Hide error message
    function hideError() {
        if (validationError) {
            validationError.classList.add('hidden');
            validationError.textContent = '';
        }
    }

    // Clear backend messages when user interacts/uploads new file
    function clearBackendBanners() {
        if (successBanner) {
            const container = successBanner.closest('.bg-green-50');
            if (container) container.remove();
        }
        if (errorBanner) {
            const container = errorBanner.closest('.bg-red-50');
            if (container) container.remove();
        }
    }

    // Format bytes to readable size string
    function formatBytes(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    // Handle form submission and set loading states
    if (uploadForm) {
        uploadForm.addEventListener('submit', (e) => {
            // Verify file input holds a file (or that an image is loaded, e.g., if re-submitting after page reload)
            const hasFile = fileInput.files && fileInput.files.length > 0;
            const hasPreview = !imagePreviewContainer.classList.contains('hidden') && imagePreview.src !== '#';

            if (!hasFile && !hasPreview) {
                e.preventDefault();
                showError('Please choose a bird image file first.');
                return;
            }

            // Set loading styles
            if (predictBtn) {
                predictBtn.disabled = true;
            }

            if (spinner) {
                spinner.classList.remove('hidden');
            }

            if (btnText) {
                btnText.textContent = 'Predicting...';
            }
        });
    }
});
