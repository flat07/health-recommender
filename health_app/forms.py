# health_app/forms.py
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Div, Row, Column, Field, Submit

class HealthInputForm(forms.Form):
    name = forms.CharField(label='Your Name (optional)', max_length=100, required=False,)
    age = forms.IntegerField(label='Age', min_value=1, max_value=120)
    gender = forms.ChoiceField(label='Gender', choices=[('Male', 'Male'), ('Female', 'Female')])
    height = forms.IntegerField(label='Height (cm)', min_value=50, max_value=250)
    weight = forms.FloatField(label='Weight (kg)', min_value=1.0, max_value=300.0)
    activity_level = forms.ChoiceField(
        label='Activity Level',
        choices=[
            ('Sedentary', 'Sedentary (little to no exercise)'),
            ('Lightly Active', 'Lightly Active (light exercise/sports 1-3 days/week)'),
            ('Moderately Active', 'Moderately Active (moderate exercise/sports 3-5 days/week)'),
            ('Very Active', 'Very Active (hard exercise/sports 6-7 days a week)'),
            ('Super Active', 'Super Active (very hard exercise/physical job)'),
        ]
    )
    
