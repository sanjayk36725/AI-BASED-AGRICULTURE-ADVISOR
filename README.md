# AI Agriculture Advisor

AI Agriculture Advisor is a Flask-based smart farming web application that combines machine learning, deep learning, weather integration, and rule-based advisory features to support farmers with everyday decisions.

## Features

- Crop recommendation using N, P, K, temperature, humidity, pH, and rainfall inputs
- Fertilizer recommendation based on nutrient gaps and selected crop conditions
- Plant leaf disease detection using a CNN workflow with image upload support
- Live weather advisory using the OpenWeatherMap API
- Rule-based farmer chatbot for common guidance
- SQLite prediction history storage
- Input validation, flash-based error handling, loading animation, and clean responsive UI

## Project Structure

```text
agriculture-advisor/
|-- app.py
|-- agriculture_advisor.db
|-- data/
|   |-- sample_crop_data.csv
|-- model/
|   |-- crop_model.pkl
|   |-- disease_model.h5
|   |-- metadata/
|       |-- crop_metrics.json
|       |-- disease_labels.json
|-- scripts/
|   |-- bootstrap_demo_models.py
|   |-- train_crop_model.py
|   |-- train_disease_model.py
|-- static/
|   |-- css/style.css
|   |-- js/app.js
|   |-- uploads/
|-- templates/
|   |-- base.html
|   |-- chatbot.html
|   |-- crop.html
|   |-- disease.html
|   |-- history.html
|   |-- index.html
|   |-- result.html
|   |-- weather.html
|-- utils/
|   |-- preprocess.py
|   |-- predict.py
|-- requirements.txt
|-- README.md
```

