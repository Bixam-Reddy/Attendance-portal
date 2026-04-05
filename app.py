from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
from datetime import datetime

app = Flask(__name__)

EMP_FILE = "employees.xlsx"
ATT_FILE = "attendance.xlsx"

attendance = {}

# Load Employees
def load_employees():
    try:
        return pd.read_excel(EMP_FILE)
    except:
        return pd.DataFrame()

@app.route('/')
def home():
    return render_template("index.html")

# Admin Login
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    if data['username'] == "Username123" and data['password'] == "Username@123":
        return jsonify({"status": "success"})
    return jsonify({"status": "fail"})

# Upload Excel
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    file.save(EMP_FILE)
    return jsonify({"status": "uploaded"})

# Mark Attendance
@app.route('/mark', methods=['POST'])
def mark():
    emp_id = request.json['id']
    df = load_employees()

    if emp_id not in df['ID'].astype(str).values:
        return jsonify({"msg": "Employee Not Found"})

    if emp_id not in attendance:
        attendance[emp_id] = {
            "name": df[df['ID']==int(emp_id)]['Name'].values[0],
            "punchIn": datetime.now(),
            "punchOuts": []
        }
        return jsonify({"msg": "Punch In Done"})

    else:
        attendance[emp_id]["punchOuts"].append(datetime.now())
        return jsonify({"msg": "Punch Out Updated"})

# Download Excel
@app.route('/download')
def download():
    data = []

    for emp_id, a in attendance.items():
        last_out = a['punchOuts'][-1] if a['punchOuts'] else None

        hours = ""
        status = "Pending"

        if last_out:
            diff = (last_out - a['punchIn']).total_seconds() / 3600
            hours = round(diff,2)
            status = "Present" if diff >= 6 else "Absent"

        data.append({
            "ID": emp_id,
            "Name": a['name'],
            "PunchIn": a['punchIn'],
            "LastPunchOut": last_out,
            "Hours": hours,
            "Status": status
        })

    df = pd.DataFrame(data)
    df.to_excel(ATT_FILE, index=False)

    return send_file(ATT_FILE, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)