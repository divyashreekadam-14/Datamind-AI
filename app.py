import os
import uuid
import traceback
import pandas as pd

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from modules.profiler import profile_dataset
from modules.cleaner import clean_dataset
from modules.analyst import analyze_dataset

from modules.visualizer import (
    generate_charts,
    get_dashboard_data,
    create_chart
)

from modules.filter_engine import apply_filter


# ----------------------------------
# FLASK CONFIGURATION
# ----------------------------------

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"csv", "xlsx"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ----------------------------------
# HELPER FUNCTIONS
# ----------------------------------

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

    if extension == "xlsx":
        return pd.read_excel(path)

    raise ValueError("Unsupported file format")


def get_dataset_path(file_id):

    filename = next(
        (
            name for name in os.listdir(UPLOAD_FOLDER)
            if name.startswith(file_id + "_")
        ),
        None
    )

    if filename is None:
        raise FileNotFoundError("Dataset not found")

    return os.path.join(UPLOAD_FOLDER, filename)


# ----------------------------------
# HOME PAGE
# ----------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ----------------------------------
# PHASE 1: DATASET UPLOAD
# ----------------------------------

@app.route("/api/upload", methods=["POST"])
def upload_dataset():

    if "file" not in request.files:
        return jsonify({
            "error": "No file uploaded"
        }), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({
            "error": "Select a file"
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Only CSV and XLSX files are supported"
        }), 400

    filename = secure_filename(file.filename)

    if not filename:
        return jsonify({
            "error": "Invalid filename"
        }), 400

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

            return jsonify({
                "error": "Dataset is empty"
            }), 400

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
            "preview": df.head(10)
            .fillna("")
            .to_dict(orient="records")
        })

    except Exception:

        if os.path.exists(path):
            os.remove(path)

        return jsonify({
            "error": "Could not read this dataset"
        }), 400


# ----------------------------------
# PHASE 1: DATA CLEANING
# ----------------------------------

@app.route("/api/clean/<file_id>", methods=["POST"])
def clean_file(file_id):

    try:

        path = get_dataset_path(file_id)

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
            .fillna("")
            .to_dict(orient="records")
        })

    except FileNotFoundError:

        return jsonify({
            "error": "Dataset not found"
        }), 404

    except Exception:

        return jsonify({
            "error": "Data cleaning failed"
        }), 400


# ----------------------------------
# PHASE 1: AUTOMATED DATA ANALYSIS
# ----------------------------------

@app.route("/api/analyze/<file_id>")
def analyze_file(file_id):

    try:

        path = get_dataset_path(file_id)

        df = load_dataset(path)

        insights = analyze_dataset(df)

        return jsonify({
            "message": "Analysis completed",
            "insights": insights
        })

    except FileNotFoundError:

        return jsonify({
            "error": "Dataset not found"
        }), 404

    except Exception:

        return jsonify({
            "error": "Analysis failed"
        }), 400


# ----------------------------------
# PHASE 1: EXISTING CHART GENERATION
# ----------------------------------

@app.route("/api/charts/<file_id>")
def charts(file_id):

    try:

        path = get_dataset_path(file_id)

        df = load_dataset(path)

        charts_data = generate_charts(df)

        return jsonify({
            "message": "Charts generated successfully",
            "charts": charts_data
        })

    except FileNotFoundError:

        return jsonify({
            "error": "Dataset not found"
        }), 404

    except Exception:

        return jsonify({
            "error": "Chart generation failed"
        }), 400


# ----------------------------------
# PHASE 2: VISUALIZATION DASHBOARD
# ----------------------------------

@app.route("/dashboard/<file_id>")
def dashboard(file_id):

    try:

        get_dataset_path(file_id)

        return render_template(
            "dashboard.html",
            file_id=file_id
        )

    except FileNotFoundError:

        return "Dataset not found", 404


# ----------------------------------
# PHASE 2: INTERACTIVE CHART API
# ----------------------------------

@app.route("/api/visualize/<file_id>", methods=["POST"])
def visualize(file_id):

    try:

        path = get_dataset_path(file_id)

        df = load_dataset(path)

        data = request.get_json() or {}

        chart_type = data.get(
            "chart_type",
            "histogram"
        )

        x = data.get("x")
        y = data.get("y")

        filter_column = data.get(
            "filter_column"
        )

        filter_value = data.get(
            "filter_value"
        )

        # Apply selected dataset filter

        df = apply_filter(
            df,
            filter_column,
            filter_value
        )

        if df.empty:

            return jsonify({
                "error": "No data available for this filter"
            }), 400

        # Generate interactive chart

        chart_json = create_chart(
            df,
            chart_type,
            x,
            y
        )

        # Generate dashboard metrics

        dashboard_data = get_dashboard_data(df)

        return jsonify({

            "stats": {
                "rows": dashboard_data["rows"],
                "columns": dashboard_data["columns"],
                "missing_values": dashboard_data["missing_values"]
            },

            "chart": chart_json,

            "recommendations":
                dashboard_data["recommendations"],

            "column_names":
                dashboard_data["column_names"],

            "numeric_columns":
                dashboard_data["numeric_columns"],

            "categorical_columns":
                dashboard_data["categorical_columns"]

        })

    except FileNotFoundError:

        return jsonify({
            "error": "Dataset not found"
        }), 404

    except Exception as e:
        import traceback
        traceback.print_exc()

        return jsonify({
            "error": str(e),
            "error_type": type(e).__name__
        }), 400 

# ----------------------------------
# PHASE 2: FILTER DROPDOWN VALUES
# ----------------------------------

@app.route("/api/filter-values/<file_id>")
def filter_values(file_id):

    try:

        path = get_dataset_path(file_id)

        df = load_dataset(path)

        column = request.args.get("column")

        if column not in df.columns:

            return jsonify({
                "values": []
            })

        values = (
            df[column]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        return jsonify({
            "values": values[:200]
        })

    except FileNotFoundError:

        return jsonify({
            "error": "Dataset not found"
        }), 404

    except Exception:

        return jsonify({
            "error": "Could not load filter values"
        }), 400


# ----------------------------------
# RUN APPLICATION
# ----------------------------------

if __name__ == "__main__":

    app.run(debug=True)