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

## Installation

Recommended Python version: `3.11` for the smoothest TensorFlow compatibility.

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create demo models so the app can run immediately:

```bash
python scripts/bootstrap_demo_models.py
```

4. Add your OpenWeatherMap API key:

```bash
set OPENWEATHER_API_KEY=your_api_key_here
```

On Linux or macOS:

```bash
export OPENWEATHER_API_KEY=your_api_key_here
```

## How to Run

```bash
python app.py
```

Then open `http://127.0.0.1:5000`.

## Training the Models

### Crop Model

Place the crop recommendation dataset CSV at `data/crop_recommendation.csv`, then run:

```bash
python scripts/train_crop_model.py
```

### Disease Model

Place the PlantVillage dataset in `data/PlantVillage/` with one folder per class, then run:

```bash
python scripts/train_disease_model.py
```

## Notes

- The included bootstrap script creates a demo Random Forest crop model and a placeholder CNN model so the application starts without errors.
- If TensorFlow is unavailable, the application still runs and falls back to heuristic disease prediction until a trained CNN can be installed.
- For accurate disease prediction, retrain `disease_model.h5` with the PlantVillage dataset.
- Prediction history is stored locally in SQLite.
