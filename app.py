import os
import uuid

import pandas as pd
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from modules.profiler import profile_dataset
from modules.cleaner import clean_dataset
from modules.analyst import analyze_dataset


app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"csv", "xlsx"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def load_dataset(path):
    extension = path.rsplit(".", 1)[1].lower()

    if extension == "csv":
        return pd.read_csv(path)

    return pd.read_excel(path)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def upload_dataset():

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({"error": "Select a file"}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only CSV and XLSX files are supported"
        }), 400

    filename = secure_filename(file.filename)

    if not filename:
        return jsonify({"error": "Invalid filename"}), 400

    file_id = uuid.uuid4().hex
    saved_name = file_id + "_" + filename

    path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        saved_name
    )

    file.save(path)

    try:
        df = load_dataset(path)

        if df.empty:
            os.remove(path)
            return jsonify({"error": "Dataset is empty"}), 400

        if len(df.columns) > 100:
            os.remove(path)
            return jsonify({
                "error": "Too many columns in dataset"
            }), 400

        profile = profile_dataset(df)

        return jsonify({
            "message": "Dataset uploaded successfully",
            "file_id": file_id,
            "profile": profile,
            "preview": df.head(10).fillna("").to_dict(
                orient="records"
            )
        })

    except Exception:
        if os.path.exists(path):
            os.remove(path)

        return jsonify({
            "error": "Could not read this dataset"
        }), 400


@app.route("/api/clean/<file_id>", methods=["POST"])
def clean_file(file_id):

    try:
        filename = next(
            name for name in os.listdir(UPLOAD_FOLDER)
            if name.startswith(file_id + "_")
        )

        path = os.path.join(UPLOAD_FOLDER, filename)

        df = load_dataset(path)
        cleaned_df = clean_dataset(df)

        return jsonify({
            "message": "Data cleaning completed",
            "before_rows": len(df),
            "after_rows": len(cleaned_df),
            "removed_duplicates": int(
                df.duplicated().sum()
            ),
            "cleaned_preview": cleaned_df.head(10)
            .fillna("").to_dict(orient="records")
        })

    except StopIteration:
        return jsonify({"error": "Dataset not found"}), 404

    except Exception:
        return jsonify({
            "error": "Data cleaning failed"
        }), 400


@app.route("/api/analyze/<file_id>")
def analyze_file(file_id):

    try:
        filename = next(
            name for name in os.listdir(UPLOAD_FOLDER)
            if name.startswith(file_id + "_")
        )

        path = os.path.join(UPLOAD_FOLDER, filename)
        df = load_dataset(path)

        insights = analyze_dataset(df)

        return jsonify({
            "message": "Analysis completed",
            "insights": insights
        })

    except StopIteration:
        return jsonify({"error": "Dataset not found"}), 404

    except Exception:
        return jsonify({
            "error": "Analysis failed"
        }), 400


if __name__ == "__main__":
    app.run(debug=True)