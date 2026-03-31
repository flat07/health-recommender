# Health Recommendation System

## Overview

This project is a web-based **Health Recommendation System** built with **Django** and leveraging **Celery** for asynchronous task processing. It allows users to input their personal health metrics (age, gender, height, weight, activity level) and receive an instant BMI calculation, a predicted BMI category, and personalized health recommendations powered by a pre-trained Machine Learning model.

The core innovation lies in the asynchronous processing of health predictions. Instead of blocking the user interface while the prediction model runs, the system offloads this heavy computation to a Celery worker. This ensures a responsive user experience, making the application feel fast and efficient, especially as the complexity of the prediction model scales.

---

## Features

* **User-Friendly Input Form:** A clean and intuitive web interface for entering health data.
* **BMI Calculation:** Accurately calculates Body Mass Index (BMI) based on user-provided height and weight.
* **ML-Powered BMI Categorization:** Utilizes a pre-trained Machine Learning model (e.g., a classification model trained on health datasets) to predict the user's BMI category (e.g., Underweight, Normal, Overweight, Obese).
* **Personalized Health Recommendations:** Provides tailored advice based on the predicted BMI category and activity level.
* **Asynchronous Processing with Celery:**
    * Health predictions are offloaded to a background task queue (Celery).
    * Ensures a non-blocking user interface.
    * Real-time status updates for pending predictions.
* **Responsive Web Design:** Built with Django's templating engine for a modern and accessible experience.

---

## Technology Stack

* **Backend Framework:** [Django 5.x](https://www.djangoproject.com/) - High-level Python web framework.
* **Asynchronous Task Queue:** [Celery](https://celeryq.dev/) - Distributed task queue for Python.
* **Message Broker:** [Redis](https://redis.io/) (or RabbitMQ) - Used by Celery for message passing between Django and workers.
* **Result Backend:** [Redis](https://redis.io/) (or a database) - Used by Celery to store task results.
* **Machine Learning:** [Scikit-learn](https://scikit-learn.org/stable/) - For the pre-trained BMI classification model and data preprocessing (scaler, encoder).
* **Data Manipulation:** [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/) - For handling and processing data within the ML pipeline.
* **Frontend:** HTML, CSS (Django Templates)
* **Database:** SQLite (default for development), easily configurable for PostgreSQL/MySQL in production.
* **Development Environment:** Python 3.10+

---

## Architecture Highlights

The application follows a classic web architecture with an asynchronous twist:

1.  **User Input:** A user submits health data via a Django form (`health_input_view`).
2.  **Task Offloading:** Instead of processing the prediction immediately, `health_input_view` dispatches the prediction request to a Celery task (`predict_health_recommendation.delay()`). This task returns an immediate `task_id`.
3.  **Session Storage:** The `task_id` is stored in the user's Django session.
4.  **Redirect to Results:** The user is immediately redirected to the `health_results_view`.
5.  **Polling for Results:** The `health_results_view` uses the `task_id` to periodically check the status of the Celery task.
    * If the task is **pending**, the page might refresh (using meta-refresh in the template) to check again later, providing a loading state to the user.
    * If the task is **successful**, the view retrieves the computed BMI, category, and recommendations, rendering them on the page. The `task_id` is then cleared from the session.
6.  **Celery Worker:** A separate Celery worker process continuously monitors the message broker for new tasks. When a `predict_health_recommendation` task arrives, it:
    * Loads the pre-trained ML model, scaler, and gender encoder.
    * Preprocesses the input data.
    * Performs the BMI calculation and prediction.
    * Stores the results in the result backend.

This design ensures that even complex ML computations don't freeze the user interface, demonstrating proficiency in building scalable and responsive web applications.

---

## Getting Started

Follow these steps to set up and run the project locally.

### Prerequisites

* Python 3.10+
* pip (Python package installer)
* A Redis server (for Celery broker and backend). You can install it locally or use a Docker container.

    * **Local Redis (Ubuntu/Debian):** `sudo apt update && sudo apt install redis-server`
    * **Local Redis (macOS with Homebrew):** `brew install redis`
    * **Docker Redis (recommended for easy setup):** `docker run --name my-redis -p 6379:6379 -d redis/redis-stack-server:latest`

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/flat07/health-recommender.git
    cd health-recommender
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Place ML Models:**
    Ensure your pre-trained ML models (`bmi_classifier_model.pkl`, `scaler.pkl`, `gender_encoder.pkl`) are located in the `health_app/ml_models/` directory. (These are typically generated from a separate training script).

    *If you don't have these, the application will not function correctly.*

5.  **Apply database migrations:**
    ```bash
    python manage.py migrate
    ```

### Running the Application

You'll need to run three separate processes: the Redis server (if not already running), the Celery worker, and the Django development server.

1.  **Start Redis Server** (if you're not using Docker or it's not already running):
    ```bash
    redis-server
    ```
    (Or ensure your Docker container is running: `docker start my-redis`)

2.  **Start the Celery Worker:**
    Open a **new terminal window**, activate your virtual environment, and run:
    ```bash
    cd health-recommender
    source .venv/bin/activate
    celery -A health_recommender worker -l info
    ```

3.  **Start the Django Development Server:**
    Open another **new terminal window**, activate your virtual environment, and run:
    ```bash
    cd health-recommender
    source .venv/bin/activate
    python manage.py runserver
    ```

Once all three are running, open your web browser and navigate to:
[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## Usage

1.  **Input Form:** On the homepage, fill out the health details.
2.  **Submit:** Click the "Get Recommendation" button.
3.  **View Results:** You'll be redirected to the results page, where you'll see a loading indicator while the prediction is processed. Once complete, your BMI, category, and personalized recommendations will appear.

---

## Project Structure

Okay, this is a great idea for a LinkedIn showcase! A well-structured README.md is essential.

Here's a draft for your README.md file, designed to be professional, informative, and engaging for a portfolio showcase.

Markdown

# Health Recommendation System

## Overview

This project is a web-based **Health Recommendation System** built with **Django** and leveraging **Celery** for asynchronous task processing. It allows users to input their personal health metrics (age, gender, height, weight, activity level) and receive an instant BMI calculation, a predicted BMI category, and personalized health recommendations powered by a pre-trained Machine Learning model.

The core innovation lies in the asynchronous processing of health predictions. Instead of blocking the user interface while the prediction model runs, the system offloads this heavy computation to a Celery worker. This ensures a responsive user experience, making the application feel fast and efficient, especially as the complexity of the prediction model scales.

---

## Features

* **User-Friendly Input Form:** A clean and intuitive web interface for entering health data.
* **BMI Calculation:** Accurately calculates Body Mass Index (BMI) based on user-provided height and weight.
* **ML-Powered BMI Categorization:** Utilizes a pre-trained Machine Learning model (e.g., a classification model trained on health datasets) to predict the user's BMI category (e.g., Underweight, Normal, Overweight, Obese).
* **Personalized Health Recommendations:** Provides tailored advice based on the predicted BMI category and activity level.
* **Asynchronous Processing with Celery:**
    * Health predictions are offloaded to a background task queue (Celery).
    * Ensures a non-blocking user interface.
    * Real-time status updates for pending predictions.
* **Responsive Web Design:** Built with Django's templating engine for a modern and accessible experience.

---

## Technology Stack

* **Backend Framework:** [Django 5.x](https://www.djangoproject.com/) - High-level Python web framework.
* **Asynchronous Task Queue:** [Celery](https://celeryq.dev/) - Distributed task queue for Python.
* **Message Broker:** [Redis](https://redis.io/) (or RabbitMQ) - Used by Celery for message passing between Django and workers.
* **Result Backend:** [Redis](https://redis.io/) (or a database) - Used by Celery to store task results.
* **Machine Learning:** [Scikit-learn](https://scikit-learn.org/stable/) - For the pre-trained BMI classification model and data preprocessing (scaler, encoder).
* **Data Manipulation:** [Pandas](https://pandas.pydata.org/) & [NumPy](https://numpy.org/) - For handling and processing data within the ML pipeline.
* **Frontend:** HTML, CSS (Django Templates)
* **Database:** SQLite (default for development), easily configurable for PostgreSQL/MySQL in production.
* **Development Environment:** Python 3.10+

---

## Architecture Highlights

The application follows a classic web architecture with an asynchronous twist:

1.  **User Input:** A user submits health data via a Django form (`health_input_view`).
2.  **Task Offloading:** Instead of processing the prediction immediately, `health_input_view` dispatches the prediction request to a Celery task (`predict_health_recommendation.delay()`). This task returns an immediate `task_id`.
3.  **Session Storage:** The `task_id` is stored in the user's Django session.
4.  **Redirect to Results:** The user is immediately redirected to the `health_results_view`.
5.  **Polling for Results:** The `health_results_view` uses the `task_id` to periodically check the status of the Celery task.
    * If the task is **pending**, the page might refresh (using meta-refresh in the template) to check again later, providing a loading state to the user.
    * If the task is **successful**, the view retrieves the computed BMI, category, and recommendations, rendering them on the page. The `task_id` is then cleared from the session.
6.  **Celery Worker:** A separate Celery worker process continuously monitors the message broker for new tasks. When a `predict_health_recommendation` task arrives, it:
    * Loads the pre-trained ML model, scaler, and gender encoder.
    * Preprocesses the input data.
    * Performs the BMI calculation and prediction.
    * Stores the results in the result backend.

This design ensures that even complex ML computations don't freeze the user interface, demonstrating proficiency in building scalable and responsive web applications.

---

## Getting Started

Follow these steps to set up and run the project locally.

### Prerequisites

* Python 3.10+
* pip (Python package installer)
* A Redis server (for Celery broker and backend). You can install it locally or use a Docker container.

    * **Local Redis (Ubuntu/Debian):** `sudo apt update && sudo apt install redis-server`
    * **Local Redis (macOS with Homebrew):** `brew install redis`
    * **Docker Redis (recommended for easy setup):** `docker run --name my-redis -p 6379:6379 -d redis/redis-stack-server:latest`

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/flat07/health-recommender.git
    cd health-recommender
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Place ML Models:**
    Ensure your pre-trained ML models (`bmi_classifier_model.pkl`, `scaler.pkl`, `gender_encoder.pkl`) are located in the `health_app/ml_models/` directory. (These are typically generated from a separate training script).

    *If you don't have these, the application will not function correctly.*

5.  **Apply database migrations:**
    ```bash
    python manage.py migrate
    ```

### Running the Application

You'll need to run three separate processes: the Redis server (if not already running), the Celery worker, and the Django development server.

1.  **Start Redis Server** (if you're not using Docker or it's not already running):
    ```bash
    redis-server
    ```
    (Or ensure your Docker container is running: `docker start my-redis`)

2.  **Start the Celery Worker:**
    Open a **new terminal window**, activate your virtual environment, and run:
    ```bash
    cd health-recommender
    source .venv/bin/activate
    celery -A health_recommender worker -l info
    ```

3.  **Start the Django Development Server:**
    Open another **new terminal window**, activate your virtual environment, and run:
    ```bash
    cd health-recommender
    source .venv/bin/activate
    python manage.py runserver
    ```

Once all three are running, open your web browser and navigate to:
[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## Usage

1.  **Input Form:** On the homepage, fill out the health details.
2.  **Submit:** Click the "Get Recommendation" button.
3.  **View Results:** You'll be redirected to the results page, where you'll see a loading indicator while the prediction is processed. Once complete, your BMI, category, and personalized recommendations will appear.

---

## Project Structure

health-recommender/
├── .venv/                      # Python virtual environment
├── health_app/                 # Django app
│   ├── migrations/
│   ├── ml_models/              # Directory for your .pkl ML models
│   │   ├── bmi_classifier_model.pkl
│   │   ├── scaler.pkl
│   │   └── gender_encoder.pkl
│   ├── templates/
│   │   └── health_app/
│   │       ├── input_form.html # HTML template for input form
│   │       └── results.html    # HTML template for results display
│   ├── init.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py                # Django form for input
│   ├── models.py
│   ├── tasks.py                # Celery tasks (predict_health_recommendation)
│   ├── tests.py                # Unit and integration tests
│   ├── urls.py                 # App-specific URL configurations
│   └── views.py                # Django views
├── health_recommender/         # Main Django project settings
│   ├── init.py
│   ├── asgi.py
│   ├── celery.py               # Celery configuration
│   ├── settings.py             # Project settings
│   ├── urls.py                 # Project-level URL configurations
│   └── wsgi.py
├── manage.py                   # Django management utility
└── requirements.txt            # Project dependencies

---

## Screenshots

**(IMPORTANT: Replace these placeholders with actual screenshots of your application!)**

* **Input Form:**
    ![Screenshot of the input form](health_recommender/static/img/health1.jpg)

* **Loading/Pending State:**
    ![Screenshot of the loading/pending state](health_recommender/static/img/health2.jpg)

* **Results Page:**
    ![Screenshot of the results page with recommendations](health_recommender/static/img/health3.jpg)

---

## Future Enhancements (Ideas for expansion)

* User authentication and profiles to save past recommendations.
* More sophisticated ML models (e.g., neural networks) for predictions.
* Integration with external health APIs for richer data.
* Interactive charts and visualizations of health data.
* Dockerize the entire application for easier deployment.
* Deploy to a cloud platform (e.g., AWS, Heroku).

---

## Contributing

Contributions are welcome! If you have suggestions or find issues, please open an issue or submit a pull request.

---

## License

This project is licensed under the MIT License - see the MIT License file for details.

---

## Connect with Me

Feel free to connect with me on LinkedIn to discuss this project or other exciting opportunities!

**Alisher Khalikulov**
linkedin.com/in/alisher-khalikulov

---

