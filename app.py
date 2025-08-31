import os
import logging
import pandas as pd
import numpy as np
import joblib
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for

# Set up logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")

# Load the trained model, scaler, and feature names
try:
    model = joblib.load("model.pkl")
    scaler = joblib.load("scaler.pkl")
    feature_names = joblib.load("feature_names.pkl")
    logging.info("Model, scaler, and feature names loaded successfully")
except Exception as e:
    logging.error(f"Error loading model files: {e}")
    model = None
    scaler = None
    feature_names = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        if model is None or scaler is None or feature_names is None:
            return jsonify({
                'success': False,
                'error': 'Model not loaded properly. Please check server configuration.'
            })

        # Get form data
        data = request.form.to_dict()
        
        # Validate required fields
        required_fields = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak', 
                          'sex', 'cp', 'fbs', 'restecg', 'exang', 'slope', 'ca', 'thal']
        
        for field in required_fields:
            if field not in data or data[field] == '':
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                })

        # Convert and validate data types
        try:
            input_data = {
                'age': int(data['age']),
                'trestbps': float(data['trestbps']),
                'chol': float(data['chol']),
                'thalach': float(data['thalach']),
                'oldpeak': float(data['oldpeak']),
                'sex': int(data['sex']),
                'cp': int(data['cp']),
                'fbs': int(data['fbs']),
                'restecg': int(data['restecg']),
                'exang': int(data['exang']),
                'slope': int(data['slope']),
                'ca': int(data['ca']),
                'thal': int(data['thal'])
            }
        except (ValueError, TypeError) as e:
            return jsonify({
                'success': False,
                'error': f'Invalid data format: {e}'
            })

        # Validate ranges
        if not (20 <= input_data['age'] <= 100):
            return jsonify({'success': False, 'error': 'Age must be between 20 and 100'})
        if not (80 <= input_data['trestbps'] <= 200):
            return jsonify({'success': False, 'error': 'Resting blood pressure must be between 80 and 200'})
        if not (100 <= input_data['chol'] <= 600):
            return jsonify({'success': False, 'error': 'Cholesterol must be between 100 and 600'})
        if not (70 <= input_data['thalach'] <= 220):
            return jsonify({'success': False, 'error': 'Max heart rate must be between 70 and 220'})
        if not (0.0 <= input_data['oldpeak'] <= 6.2):
            return jsonify({'success': False, 'error': 'ST depression must be between 0.0 and 6.2'})

        # Convert to DataFrame
        input_df = pd.DataFrame([input_data])

        # One-hot encode categorical variables
        categorical_cols = ['sex', 'cp', 'fbs', 'restecg', 'exang', 'slope', 'ca', 'thal']
        input_df = pd.get_dummies(input_df, columns=categorical_cols, drop_first=False)

        # Match training columns
        final_input = pd.DataFrame(0, index=[0], columns=feature_names)
        for col in input_df.columns:
            if col in final_input.columns:
                final_input[col] = input_df[col]

        # Scale continuous features
        continuous_features = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak']
        final_input[continuous_features] = scaler.transform(final_input[continuous_features])

        # Make prediction
        prediction = model.predict(final_input)
        prediction_proba = model.predict_proba(final_input)

        # Prepare response
        has_disease = bool(prediction[0] == 1)
        confidence = float(max(prediction_proba[0]) * 100)

        return jsonify({
            'success': True,
            'prediction': has_disease,
            'confidence': round(confidence, 1),
            'message': 'Heart Disease Detected' if has_disease else 'No Heart Disease Detected'
        })

    except Exception as e:
        logging.error(f"Prediction error: {e}")
        return jsonify({
            'success': False,
            'error': 'An error occurred during prediction. Please try again.'
        })

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('index.html'), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)