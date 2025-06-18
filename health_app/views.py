# health_app/views.py

from django.shortcuts import render, redirect
from django.urls import reverse
from health_app.forms import HealthInputForm
from django.http import JsonResponse
from health_app.tasks import predict_health_recommendation # Import your Celery task
from celery.result import AsyncResult # To fetch results

def health_input_view(request):
    if request.method == 'POST':
        form = HealthInputForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            age = form.cleaned_data['age']
            gender = form.cleaned_data['gender']
            height = form.cleaned_data['height']
            weight = form.cleaned_data['weight']
            activity_level = form.cleaned_data['activity_level']

            # Trigger Celery task
            task = predict_health_recommendation.delay(
                name, age, gender, height, weight, activity_level
            )
            request.session['task_id'] = task.id
            return redirect('health_results') # Redirect to the results page
        else:
            # Form is invalid, render the form again with errors
            return render(request, 'health_app/input_form.html', {'form': form})
    else:
        form = HealthInputForm()
    return render(request, 'health_app/input_form.html', {'form': form})


def health_results_view(request):
    task_id = request.session.get('task_id')

    if not task_id:
        # No task ID in session, redirect to input form
        return redirect('health_input')

    task = AsyncResult(task_id) # Get the Celery AsyncResult object

    if task.ready():
        # Task has completed (success or failure)
        result = task.get() # Get the actual result/exception
        
        # --- IMPORTANT FIX: CLEAR TASK_ID FROM SESSION ---
        if 'task_id' in request.session:
            del request.session['task_id'] 
        # --- END IMPORTANT FIX ---

        return render(request, 'health_app/results.html', {'result': result})
    else:
        # Task is still pending, keep refreshing the page until it's ready
        # This typically involves a meta refresh or JavaScript reload
        return render(request, 'health_app/results.html', {'result': {'status': 'pending'}})

# Optional: View for polling status (more advanced, but good to know)
# For a real-time update, you'd use AJAX from the frontend to hit this endpoint
# periodically, or WebSockets.
def check_task_status(request, task_id):
    task = AsyncResult(task_id)
    if task.ready():
        return JsonResponse({'status': 'ready', 'result': task.get()})
    else:
        return JsonResponse({'status': 'pending'})