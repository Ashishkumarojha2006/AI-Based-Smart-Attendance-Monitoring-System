import csv
from unicodedata import category

from flask import Flask, render_template, request, Response
import joblib
import pandas as pd
import csv
df = pd.read_csv("data/attendance_cleaned.csv")

school_codes = sorted(df["School DBN"].dropna().astype(str).unique())

from database.db import create_connection, save_prediction, get_all_predictions, get_prediction_distribution, get_dashboard_stats, create_tables

app = Flask(__name__)

create_tables()

model = joblib.load("models/attendance_classifier.pkl")
school_encoder = joblib.load("models/school_encoder.pkl")
target_encoder = joblib.load("models/target_encoder.pkl")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/teacher-login")
def teacher_login():
    return render_template("teacher_login.html")


@app.route("/student-login")
def student_login():
    return render_template("student_login.html")


@app.route("/dashboard")
def dashboard():
    stats = get_dashboard_stats()
    distribution = get_prediction_distribution()

    return render_template(
    "dashboard.html",
    stats=stats,
    distribution=distribution
    )


@app.route("/predict", methods=["GET", "POST"])
def predict():

    if request.method == "POST":

        school = request.form["school"]
        enrolled = int(request.form["enrolled"])
        released = int(request.form["released"])
        year = int(request.form["year"])
        month = int(request.form["month"])
        day = int(request.form["day"])

        school = school_encoder.transform([school])[0]

        input_data = [[
            school,
            enrolled,
            released,
            year,
            month,
            day
        ]]

        prediction = model.predict(input_data)[0]

        category = target_encoder.inverse_transform([prediction])[0]

        confidence = max(model.predict_proba(input_data)[0]) * 100

        if category == "High":
            recommendation = "Excellent attendance. Keep maintaining the same performance."
        elif category == "Medium":
            recommendation = "Attendance is satisfactory. Continue monitoring regularly."
        else:
            recommendation = "Attendance is low. Immediate attention is recommended."

        confidence = round(confidence, 2)

        save_prediction(
            request.form["school"],
            enrolled,
            released,
            year,
            month,
            day,
            category,
            confidence
        )

        return render_template(
            "result.html",
            school=request.form["school"],
            prediction=category,
            confidence=round(confidence, 2),
            recommendation=recommendation
        )

    return render_template(
        "predict.html",
        school_codes=school_codes
    )

@app.route("/history")
def history():

    records = get_all_predictions()

    return render_template(
        "history.html",
        records=records
    )

@app.route("/export_csv")
def export_csv():

    rows = get_all_predictions()

    def generate():
        yield "School,Enrolled,Released,Prediction\n"

        for row in rows:
            yield f"{row[0]},{row[1]},{row[2]},{row[3]}\n"

    return Response(
        generate(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=attendance_predictions.csv"
        }
    )

if __name__ == "__main__":
    app.run(debug=True)
