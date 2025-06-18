# health_app/tasks.py

import os
import pickle
import pandas as pd
from celery import shared_task
from django.conf import settings
import numpy as np 

# --- 1. Define Helper for Recommendations ---
def get_recommendation(bmi_category_index):
    bmi_categories = {
        0: "Extremely Weak",
        1: "Weak",
        2: "Normal",
        3: "Overweight",
        4: "Obesity",
        5: "Extreme Obesity"
    }
    predicted_bmi_category = bmi_categories.get(bmi_category_index, "Unknown Category")

    recommendations = {
        "Extremely Weak": "You are extremely underweight. It's crucial to consult a healthcare professional for a healthy weight gain plan. Focus on nutrient-dense foods.",
        "Weak": "You are underweight. Consider consulting a nutritionist for a balanced diet to gain weight healthily. Ensure adequate calorie intake.",
        "Normal": "You are at a healthy weight. Maintain a balanced diet and consistent exercise routine to stay fit and healthy.",
        "Overweight": "You are overweight. Focus on a balanced diet with reduced calorie intake and increase your physical activity. Aim for at least 150 minutes of moderate-intensity exercise per week.",
        "Obesity": "You are in the obese range. It's highly recommended to consult a doctor or a weight management specialist. A structured exercise and diet plan is essential for your health.",
        "Extreme Obesity": "You are in the extremely obese range. This carries significant health risks. Seek immediate medical advice and professional guidance for a comprehensive weight loss program."
    }
    return predicted_bmi_category, recommendations.get(predicted_bmi_category, "No specific recommendation available.")

# --- 2. Load ML Assets (once when the task module is loaded) ---
# It's better to load these once globally than every time a task runs
# This assumes the files are in health_app/ml_models/
model = None
scaler = None
gender_encoder = None

try:
    model_path = os.path.join(settings.BASE_DIR, 'health_app/ml_models/bmi_classifier_model.pkl')
    scaler_path = os.path.join(settings.BASE_DIR, 'health_app/ml_models/scaler.pkl')
    gender_encoder_path = os.path.join(settings.BASE_DIR, 'health_app/ml_models/gender_encoder.pkl')

    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)
    with open(gender_encoder_path, 'rb') as f:
        gender_encoder = pickle.load(f)
    print("ML models loaded successfully within tasks.py")
except FileNotFoundError as e:
    print(f"Error loading ML models: {e}. Make sure .pkl files are in health_app/ml_models/")
    # You might want to raise an exception or log this more robustly in a real app
    model, scaler, gender_encoder = None, None, None # Reset to None if loading failed

# --- 3. Define the Celery Task ---
@shared_task(bind=True) # bind=True allows access to self (the task instance)
def predict_health_recommendation(self, name, age, gender, height, weight, activity_level):
    if model is None or scaler is None or gender_encoder is None:
        # If models failed to load at startup, handle it gracefully
        print("ML models not loaded. Cannot perform prediction.")
        return {
            'status': 'error',
            'message': 'ML models failed to load on server. Please contact support.',
            'bmi_category': 'N/A',
            'recommendation': 'N/A',
            'calculated_bmi': 'N/A'
        }

    try:
        # Preprocess input data
        input_data = {
            'Gender': gender,
            'Height': height,
            'Weight': weight
        }
        input_df = pd.DataFrame([input_data])

        # Encode 'Gender' using the loaded encoder
        input_df['Gender_Encoded'] = gender_encoder.transform(input_df['Gender'])

        # Scale 'Height' and 'Weight' using the loaded scaler
        input_df[['Height', 'Weight']] = scaler.transform(input_df[['Height', 'Weight']])

        # Select features in the correct order for prediction (Gender_Encoded, Height, Weight)
        features = input_df[['Gender_Encoded', 'Height', 'Weight']]

        # Make prediction
        predicted_index_np = model.predict(features)[0]
        predicted_index = int(predicted_index_np)# <--- FIX: Convert numpy.int64 to Python int

        # Calculate actual BMI for display
        calculated_bmi_val = weight / ((height/100)**2) # height in cm, weight in kg
        calculated_bmi = round(float(calculated_bmi_val), 2) # <--- FIX: Ensure it's a Python float
        # Get recommendation based on prediction
        bmi_category, recommendation_text = get_recommendation(predicted_index)

        return {
            'status': 'success',
            'name': name,
            'age': age,
            'gender': gender,
            'height': height,
            'weight': weight,
            'activity_level': activity_level,
            'predicted_bmi_category_index': predicted_index,
            'predicted_bmi_category': bmi_category,
            'recommendation': recommendation_text,
            'calculated_bmi': round(calculated_bmi, 2)
        }
    except Exception as e:
        print(f"Error during prediction task: {e}")
        return {
            'status': 'error',
            'message': f'An error occurred during prediction: {str(e)}',
            'bmi_category': 'N/A',
            'recommendation': 'N/A',
            'calculated_bmi': 'N/A'
        }




