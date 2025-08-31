// Main application JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('predictionForm');
    const predictBtn = document.getElementById('predictBtn');
    const btnText = predictBtn.querySelector('.btn-text');
    const spinner = predictBtn.querySelector('.spinner-border');
    const resultCard = document.getElementById('resultCard');
    const resultContent = document.getElementById('resultContent');

    // Form validation and real-time feedback
    const inputs = form.querySelectorAll('input, select');
    inputs.forEach(input => {
        input.addEventListener('input', validateInput);
        input.addEventListener('blur', validateInput);
    });

    function validateInput(e) {
        const input = e.target;
        const value = parseFloat(input.value);
        
        // Remove existing validation classes
        input.classList.remove('is-valid', 'is-invalid');
        
        if (input.checkValidity()) {
            // Additional range validations for number inputs
            if (input.type === 'number') {
                const min = parseFloat(input.min);
                const max = parseFloat(input.max);
                
                if (value >= min && value <= max) {
                    input.classList.add('is-valid');
                } else {
                    input.classList.add('is-invalid');
                }
            } else {
                input.classList.add('is-valid');
            }
        } else {
            input.classList.add('is-invalid');
        }
    }

    // Form submission
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Validate form
        if (!form.checkValidity()) {
            form.classList.add('was-validated');
            showAlert('Please fill in all required fields correctly.', 'danger');
            return;
        }

        // Show loading state
        setLoadingState(true);
        hideResult();

        try {
            const formData = new FormData(form);
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                showResult(data);
            } else {
                showAlert(data.error || 'An error occurred during prediction.', 'danger');
            }
        } catch (error) {
            console.error('Error:', error);
            showAlert('Network error. Please check your connection and try again.', 'danger');
        } finally {
            setLoadingState(false);
        }
    });

    function setLoadingState(loading) {
        if (loading) {
            predictBtn.disabled = true;
            btnText.textContent = 'Analyzing...';
            spinner.classList.remove('d-none');
            form.classList.add('loading');
        } else {
            predictBtn.disabled = false;
            btnText.textContent = 'Predict Heart Disease Risk';
            spinner.classList.add('d-none');
            form.classList.remove('loading');
        }
    }

    function showResult(data) {
        const hasDisease = data.prediction;
        const confidence = data.confidence;
        const message = data.message;

        // Create result HTML
        const resultHTML = `
            <div class="result-content">
                <div class="result-icon ${hasDisease ? 'text-danger' : 'text-success'}">
                    <i class="fas ${hasDisease ? 'fa-exclamation-triangle' : 'fa-check-circle'}"></i>
                </div>
                <h3 class="result-title ${hasDisease ? 'text-danger' : 'text-success'}">
                    ${message}
                </h3>
                <div class="confidence-meter">
                    <h5 class="mb-3">Confidence Level: ${confidence}%</h5>
                    <div class="confidence-bar">
                        <div class="confidence-fill ${getConfidenceClass(confidence)}" 
                             style="width: ${confidence}%"></div>
                    </div>
                </div>
                <div class="result-details mt-4">
                    <div class="row text-center">
                        <div class="col-md-6">
                            <div class="detail-item">
                                <i class="fas fa-brain text-info"></i>
                                <h6>AI Analysis</h6>
                                <p>Machine Learning Model</p>
                            </div>
                        </div>
                        <div class="col-md-6">
                            <div class="detail-item">
                                <i class="fas fa-shield-alt text-warning"></i>
                                <h6>Recommendation</h6>
                                <p>${hasDisease ? 'Consult a cardiologist' : 'Maintain healthy lifestyle'}</p>
                            </div>
                        </div>
                    </div>
                </div>
                ${hasDisease ? `
                <div class="alert alert-warning mt-3">
                    <i class="fas fa-info-circle me-2"></i>
                    <strong>Important:</strong> This prediction indicates potential risk. Please consult with a healthcare professional for proper evaluation and diagnosis.
                </div>
                ` : `
                <div class="alert alert-success mt-3">
                    <i class="fas fa-heart me-2"></i>
                    <strong>Great news!</strong> The model suggests low risk, but continue maintaining a healthy lifestyle and regular check-ups.
                </div>
                `}
            </div>
        `;

        resultContent.innerHTML = resultHTML;
        resultCard.className = `card result-card ${hasDisease ? 'result-positive' : 'result-negative'}`;
        resultCard.classList.remove('d-none');
        
        // Smooth scroll to result
        setTimeout(() => {
            resultCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 100);

        // Animate confidence bar
        setTimeout(() => {
            const confidenceFill = resultCard.querySelector('.confidence-fill');
            if (confidenceFill) {
                confidenceFill.style.width = `${confidence}%`;
            }
        }, 500);
    }

    function getConfidenceClass(confidence) {
        if (confidence >= 80) return 'high';
        if (confidence >= 60) return 'medium';
        return 'low';
    }

    function hideResult() {
        resultCard.classList.add('d-none');
    }

    function showAlert(message, type) {
        // Remove existing alerts
        const existingAlerts = document.querySelectorAll('.alert-temp');
        existingAlerts.forEach(alert => alert.remove());

        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show alert-temp`;
        alertDiv.innerHTML = `
            <i class="fas fa-${type === 'danger' ? 'exclamation-triangle' : 'info-circle'} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        // Insert alert before the form
        form.parentNode.insertBefore(alertDiv, form);

        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    // Add smooth animations to form elements
    inputs.forEach((input, index) => {
        input.style.animationDelay = `${index * 0.05}s`;
        input.classList.add('animate__animated', 'animate__fadeInUp');
    });

    // Add input focus effects
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });

        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
    });

    // Add hover effects to form groups
    const formGroups = document.querySelectorAll('.form-group');
    formGroups.forEach(group => {
        group.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(5px)';
        });

        group.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
        });
    });

    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});

// Add CSS for focused form groups
const style = document.createElement('style');
style.textContent = `
    .form-group {
        transition: transform 0.2s ease;
    }
    
    .form-group.focused {
        transform: translateX(5px);
    }
    
    .form-group.focused .form-label {
        color: var(--accent-color);
    }
    
    .detail-item {
        padding: 1rem;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.05);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .detail-item:hover {
        background: rgba(255, 255, 255, 0.1);
        transform: translateY(-2px);
    }
    
    .detail-item i {
        font-size: 2rem;
        margin-bottom: 0.5rem;
        display: block;
    }
    
    .detail-item h6 {
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    
    .detail-item p {
        margin-bottom: 0;
        font-size: 0.9rem;
        opacity: 0.8;
    }
`;
document.head.appendChild(style);