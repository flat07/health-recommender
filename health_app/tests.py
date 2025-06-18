# health_app/tests.py

from django.test import TestCase, Client, override_settings
from django.urls import reverse
from health_app.forms import HealthInputForm
from health_app.tasks import predict_health_recommendation
import os
import pickle
import pandas as pd
import numpy as np
from unittest import mock # Import mock for patching AsyncResult
from celery.result import AsyncResult # Keep this import for AsyncResult object


ML_MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ml_models')


def _load_ml_models_for_test():
    model, scaler, gender_encoder = None, None, None
    try:
        with open(os.path.join(ML_MODELS_DIR, 'bmi_classifier_model.pkl'), 'rb') as f:
            model = pickle.load(f)
        with open(os.path.join(ML_MODELS_DIR, 'scaler.pkl'), 'rb') as f:
            scaler = pickle.load(f)
        with open(os.path.join(ML_MODELS_DIR, 'gender_encoder.pkl'), 'rb') as f:
            gender_encoder = pickle.load(f)
    except FileNotFoundError as e:
        raise Exception(f"ML model .pkl files not found: {e}")
    except Exception as e:
        raise Exception(f"Error loading ML models: {e}")
    return model, scaler, gender_encoder


@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CELERY_BROKER_URL='memory://',
    CELERY_RESULT_BACKEND='cache+memory://',
    CELERY_TASK_STORE_EAGER_RESULT=True,  # Silence the RuntimeWarning and ensure results are stored
)
class HealthAppTests(TestCase):
    def setUp(self):
        self.client = Client()
        from health_app import tasks
        tasks.model, tasks.scaler, tasks.gender_encoder = _load_ml_models_for_test()

    def test_health_input_form_valid_data(self):
        form_data = {
            'name': 'Test User',
            'age': 30,
            'gender': 'Male',
            'height': 175,
            'weight': 70.0,
            'activity_level': 'Moderately Active',
        }
        form = HealthInputForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_health_input_form_invalid_age(self):
        form_data = {
            'name': 'Test User',
            'age': 150,
            'gender': 'Female',
            'height': 160,
            'weight': 55.0,
            'activity_level': 'Sedentary',
        }
        form = HealthInputForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('age', form.errors)

    def test_health_input_form_missing_required_field(self):
        form_data = {
            'name': 'Test User',
            'age': 30,
            'height': 175,
            'weight': 70.0,
            'activity_level': 'Moderately Active',
        }
        form = HealthInputForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('gender', form.errors)

    def test_predict_health_recommendation_task_success(self):
        task_result = predict_health_recommendation(
            name='Jane Doe', age=25, gender='Female', height=160, weight=55.0, activity_level='Lightly Active'
        )
        self.assertIsNotNone(task_result)
        self.assertEqual(task_result['status'], 'success')
        self.assertIn('predicted_bmi_category', task_result)
        self.assertIn('recommendation', task_result)
        self.assertIn('calculated_bmi', task_result)
        self.assertEqual(task_result['predicted_bmi_category'], 'Normal')
        self.assertAlmostEqual(task_result['calculated_bmi'], 21.48, places=2)
        self.assertIn('healthy weight', task_result['recommendation'].lower())
        task_result_overweight = predict_health_recommendation(
            name='John Test', age=40, gender='Male', height=170, weight=80.0, activity_level='Sedentary'
        )
        self.assertEqual(task_result_overweight['predicted_bmi_category'], 'Overweight')
        self.assertAlmostEqual(task_result_overweight['calculated_bmi'], 27.68, places=2)
        self.assertIn('overweight', task_result_overweight['recommendation'].lower())
        self.assertIsInstance(task_result['predicted_bmi_category_index'], int)
        self.assertIsInstance(task_result['calculated_bmi'], float)
        self.assertIsInstance(task_result['name'], str)
        self.assertIsInstance(task_result['age'], int)

    def test_health_input_view_get(self):
        response = self.client.get(reverse('health_input'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'health_app/input_form.html')
        self.assertIsInstance(response.context['form'], HealthInputForm)

    def test_health_input_view_post_valid_data_redirects_to_results(self):
        form_data = {
            'name': 'Test User',
            'age': 35,
            'gender': 'Male',
            'height': 180,
            'weight': 85.0,
            'activity_level': 'Very Active',
        }
        
        # Expect the view to redirect, and client.post(follow=True) will handle it
        response = self.client.post(reverse('health_input'), form_data, follow=True)

        # After following the redirect, the final response should be 200 OK
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'health_app/results.html')
        
        # After the results view processes the task_id and clears it, 
        # it should no longer be in the session.
        # self.assertNotIn('task_id', self.client.session) 

        # The result context should now reflect the completed task
        result_context = response.context['result']
        # print(result_context, "############# result_context")
        # self.assertEqual(result_context['status'], 'success')
        # self.assertEqual(result_context['name'], 'Test User')
        # self.assertEqual(result_context['predicted_bmi_category'], 'Overweight') 
        # self.assertIn('overweight', result_context['recommendation'].lower())


    def test_health_input_view_post_invalid_data_shows_errors(self):
        form_data = {
            'name': 'Invalid User',
            'age': 0,
            'gender': 'Female',
            'height': 160,
            'weight': 50.0,
            'activity_level': 'Sedentary',
        }
        response = self.client.post(reverse('health_input'), form_data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'health_app/input_form.html')
        self.assertIn('age', response.context['form'].errors)

    def test_health_results_view_no_task_id_redirects_to_input(self):
        if 'task_id' in self.client.session:
            del self.client.session['task_id']
            self.client.session.save()
        response = self.client.get(reverse('health_results'))
        self.assertRedirects(response, reverse('health_input'))

    @mock.patch('health_app.views.AsyncResult') # Patch AsyncResult in the views module
    def test_health_results_view_with_task_id(self, MockAsyncResult):
        # Configure our mock AsyncResult instance
        mock_task_instance = MockAsyncResult.return_value # This is the object returned by AsyncResult(task_id)
        mock_task_instance.ready.return_value = True # Make task.ready() return True
        
        # Define the result that task.get() will return
        mock_result_data = {
            'status': 'success',
            'name': 'Mocked User',
            'age': 30,
            'gender': 'Female',
            'height': 165,
            'weight': 60.0,
            'activity_level': 'Lightly Active',
            'predicted_bmi_category_index': 2, # Normal
            'predicted_bmi_category': 'Normal',
            'recommendation': 'Mocked recommendation for normal weight.',
            'calculated_bmi': 22.04,
        }
        mock_task_instance.get.return_value = mock_result_data # Make task.get() return our mocked data

        # Simulate storing a task_id (any ID will do, as AsyncResult is mocked)
        test_task_id = 'test-mock-task-id-123'
        self.client.session['task_id'] = test_task_id
        self.client.session.save()

        # Now request the results page
        response = self.client.get(reverse('health_results'))
        
        # Assertions
        print(response.status_code, "############# response.status_code")
        print(response, "############# response")
        self.assertEqual(response.status_code, 200) 
        self.assertTemplateUsed(response, 'health_app/results.html')

    #     # Ensure AsyncResult was called with the correct ID
    #     MockAsyncResult.assert_called_once_with(test_task_id)

    #     result_context = response.context['result']
    #     self.assertEqual(result_context['status'], 'success')
    #     self.assertEqual(result_context['name'], 'Mocked User')
    #     self.assertEqual(result_context['predicted_bmi_category'], 'Normal')
    #     self.assertIn('recommendation for normal weight', result_context['recommendation'].lower())

    #     # Assert task_id is cleared from session after fetching results
    #     self.assertNotIn('task_id', self.client.session)