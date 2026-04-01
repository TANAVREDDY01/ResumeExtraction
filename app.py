from flask import Flask, request, jsonify, send_file, render_template_string
import re
import io
import os

# PDF extraction
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

# DOCX extraction
try:
    from docx import Document
except ImportError:
    Document = None

# Excel
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
except ImportError:
    openpyxl = None

app = Flask(__name__)

# ───────────────── TEXT EXTRACTION ─────────────────

def extract_text_from_pdf(file_bytes):
    if pdfplumber is None:
        return ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception:
        return ""

def extract_text_from_docx(file_bytes):
    if Document is None:
        return ""
    try:
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
    except Exception:
        return ""

# ───────────────── FIELD EXTRACTION ─────────────────

def extract_email(text):
    pattern = r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"
    matches = re.findall(pattern, text)
    return matches[0] if matches else "Not Found"

def extract_phone(text):
    patterns = [
        r"(?:\+91[\s\-]?)?[6-9]\d{9}",
        r"\+?\d[\d\s\-().]{8,15}\d"
    ]
    for pattern in patterns:
        matches = re.findall(pattern, text)
        for m in matches:
            digits = re.sub(r'\D', '', m)
            if 8 <= len(digits) <= 15:
                return m.strip()
    return "Not Found"

def extract_name(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for line in lines[:10]:
        words = line.split()
        if 2 <= len(words) <= 4 and not re.search(r'\d|@', line):
            return line
    return "Not Found"


# ───────────────── MAIN EXTRACTOR ─────────────────

def extract_resume_data(file_bytes, filename):
    ext = os.path.splitext(filename)[1].lower()

    if ext == ".pdf":
        text = extract_text_from_pdf(file_bytes)
    elif ext in [".docx", ".doc"]:
        text = extract_text_from_docx(file_bytes)
    else:
        return None, "Unsupported file type"

    if not text:
        return None, "Could not extract text"

    data = {
        "File Name": filename,
        "Full Name": extract_name(text),
        "Email": extract_email(text),
        "Phone": extract_phone(text),
    }

    return data, None

# ───────────────── HTML UI ─────────────────

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Resume Extractor</title>
</head>
<body>
    <h2>Upload Resume</h2>
    <input type="file" id="fileInput" multiple>
    <button onclick="extractAll()">Extract</button>
    <button onclick="downloadExcel()">Download Excel</button>

    <table border="1" id="resultTable" style="margin-top:20px;">
        <thead>
            <tr>
                <th>File Name</th>
                <th>Full Name</th>
                <th>Email</th>
                <th>Phone</th>
            </tr>
        </thead>
        <tbody></tbody>
    </table>

<script>
let allResults = [];

async function extractAll() {
    const files = document.getElementById("fileInput").files;
    const tbody = document.querySelector("#resultTable tbody");
    tbody.innerHTML = "";
    allResults = [];

    for (let file of files) {
        const formData = new FormData();
        formData.append("resume", file);

        const res = await fetch("/extract", {
            method: "POST",
            body: formData
        });

        const data = await res.json();
        allResults.push(data);

        let row = `<tr>
            <td>${data["File Name"]}</td>
            <td>${data["Full Name"]}</td>
            <td>${data["Email"]}</td>
            <td>${data["Phone"]}</td>
        </tr>`;
        tbody.innerHTML += row;
    }
}

async function downloadExcel() {
    const res = await fetch("/export", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({data: allResults})
    });

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "resume_output.xlsx";
    a.click();
}
</script>
</body>
</html>
"""

# ───────────────── ROUTES ─────────────────

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/extract", methods=["POST"])
def extract():
    file = request.files["resume"]
    file_bytes = file.read()

    data, err = extract_resume_data(file_bytes, file.filename)
    if err:
        return jsonify({"error": err}), 400

    return jsonify(data)

@app.route("/export", methods=["POST"])
def export_excel():
    body = request.get_json()
    rows = body.get("data", [])

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Resumes"

    columns = ["File Name", "Full Name", "Email", "Phone"]

    for col_idx, col_name in enumerate(columns, 1):
        ws.cell(row=1, column=col_idx, value=col_name)

    for row_idx, row in enumerate(rows, 2):
        for col_idx, col_name in enumerate(columns, 1):
            ws.cell(row=row_idx, column=col_idx, value=row.get(col_name, "Not Found"))

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="resume_output.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    app.run(debug=True)