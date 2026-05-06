import os
import sqlite3
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import requests
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from utils.predict import (
    ALLOWED_IMAGE_EXTENSIONS,
    advise_from_weather,
    build_fertilizer_advice,
    chatbot_reply,
    crop_accuracy_text,
    disease_accuracy_text,
    fetch_weather_payload,
    predict_crop,
    predict_disease,
    validate_crop_inputs,
)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
DATABASE_PATH = BASE_DIR / "agriculture_advisor.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "agri-advisor-secret-key")
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feature TEXT NOT NULL,
            user_input TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


def save_history(feature, user_input, result):
    connection = get_db_connection()
    connection.execute(
        """
        INSERT INTO prediction_history (feature, user_input, result, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (feature, user_input, result, datetime.now().isoformat(timespec="seconds")),
    )
    connection.commit()
    connection.close()


def is_allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS


@app.route("/")
def index():
    return render_template(
        "index.html",
        crop_accuracy=crop_accuracy_text(),
        disease_accuracy=disease_accuracy_text(),
    )


@app.route("/crop", methods=["GET"])
def crop():
    return render_template("crop.html")


@app.route("/predict_crop", methods=["POST"])
def predict_crop_route():
    form_data = {
        "nitrogen": request.form.get("nitrogen", "").strip(),
        "phosphorus": request.form.get("phosphorus", "").strip(),
        "potassium": request.form.get("potassium", "").strip(),
        "temperature": request.form.get("temperature", "").strip(),
        "humidity": request.form.get("humidity", "").strip(),
        "ph": request.form.get("ph", "").strip(),
        "rainfall": request.form.get("rainfall", "").strip(),
        "soil_type": request.form.get("soil_type", "").strip(),
    }

    validation_error = validate_crop_inputs(form_data)
    if validation_error:
        flash(validation_error, "error")
        return redirect(url_for("crop"))

    prediction = predict_crop(form_data)
    fertilizer = build_fertilizer_advice(prediction["crop"], form_data)
    save_history("crop", str(form_data), f"{prediction['crop']} | {fertilizer['fertilizer']}")

    return render_template(
        "result.html",
        result_type="Crop Recommendation",
        result=prediction,
        fertilizer=fertilizer,
        details=form_data,
    )


@app.route("/disease", methods=["GET"])
def disease():
    return render_template("disease.html")


@app.route("/predict_disease", methods=["POST"])
def predict_disease_route():
    if "leaf_image" not in request.files:
        flash("Please upload a plant leaf image.", "error")
        return redirect(url_for("disease"))

    uploaded_file = request.files["leaf_image"]
    if uploaded_file.filename == "":
        flash("Please choose an image file before submitting.", "error")
        return redirect(url_for("disease"))

    if not is_allowed_file(uploaded_file.filename):
        flash("Unsupported file format. Upload png, jpg, jpeg, or webp.", "error")
        return redirect(url_for("disease"))

    original_name = secure_filename(uploaded_file.filename)
    extension = original_name.rsplit(".", 1)[1].lower()
    generated_name = f"{uuid4().hex}.{extension}"
    destination = UPLOAD_DIR / generated_name
    uploaded_file.save(destination)

    prediction = predict_disease(destination)
    save_history("disease", original_name, prediction["disease"])

    return render_template(
        "result.html",
        result_type="Disease Detection",
        result=prediction,
        uploaded_image=url_for("static", filename=f"uploads/{generated_name}"),
    )


@app.route("/weather", methods=["GET", "POST"])
def weather():
    weather_data = None
    advice = None
    city = ""

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if not city:
            flash("Please enter a city name.", "error")
            return redirect(url_for("weather"))

        api_key = os.environ.get("OPENWEATHER_API_KEY", "").strip()
        try:
            payload = fetch_weather_payload(city, api_key)
            weather_data = payload
            advice = advise_from_weather(payload)
            save_history("weather", city, advice)
        except requests.RequestException:
            flash("Unable to reach the weather service right now. Please try again shortly.", "error")
        except ValueError as error:
            flash(str(error), "error")

    return render_template("weather.html", weather=weather_data, advice=advice, city=city)


@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():
    answer = None
    query = ""
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        if not query:
            flash("Please type a question for the chatbot.", "error")
            return redirect(url_for("chatbot"))
        answer = chatbot_reply(query)

    return render_template("chatbot.html", answer=answer, query=query)


@app.route("/history")
def history():
    connection = get_db_connection()
    rows = connection.execute(
        "SELECT feature, user_input, result, created_at FROM prediction_history ORDER BY id DESC LIMIT 20"
    ).fetchall()
    connection.close()
    return render_template("history.html", rows=rows)


UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
init_db()


if __name__ == "__main__":
    app.run(debug=True)
