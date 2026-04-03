from flask import Flask, render_template, request, send_file
import pandas as pd
import os
import uuid

# ✅ FIRST define app
app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Home page
@app.route('/')
def home():
    return render_template('index.html')

# Upload and show dropdown
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    df = pd.read_excel(filepath)

    competitions = df['Competition'].dropna().unique()

    return render_template('filter.html',
                           competitions=competitions,
                           filename=file.filename)

# ✅ THIS must come AFTER app is defined
@app.route('/process', methods=['POST'])
def process():
    selected_competition = request.form['competition']
    filename = request.form['filename']

    filepath = os.path.join(UPLOAD_FOLDER, filename)
    df = pd.read_excel(filepath)

    # Filter
    df = df[df['Competition'] == selected_competition]

    # Convert date
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df['Date'] = df['Date'].dt.strftime('%d.%m.%Y')


    unique_name = f"output_{uuid.uuid4().hex}.xlsx"
    output_path = os.path.join(UPLOAD_FOLDER, unique_name)
    df.to_excel(output_path, index=False)

    return send_file(output_path, as_attachment=True)

# Run app
if __name__ == "__main__":
    app.run()