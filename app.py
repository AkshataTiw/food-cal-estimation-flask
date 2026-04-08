from flask import Flask, render_template, request, send_from_directory, send_file
import os
import pandas as pd
import json
from core.test_model import predict_food

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    total = None
    image_name = None
    chart_data = None

    if request.method == "POST":
        file = request.files["image"]

        if file:
            image_name = file.filename
            path = os.path.join(app.config["UPLOAD_FOLDER"], image_name)
            file.save(path)

            results, total = predict_food(path)
            chart_data = [(r[1], r[3]) for r in results if r[3] > 0]

    return render_template("index.html",
                           results=results,
                           total=total,
                           image_name=image_name,
                           chart_data=chart_data)


@app.route("/download", methods=["POST"])
def download():
    data = json.loads(request.form["data"])
    df = pd.DataFrame(data, columns=["S.No", "Food", "Weight", "Calories"])
    path = "results.csv"
    df.to_csv(path, index=False)
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)