from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import os
import re
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "lab_attendance_secret"

# ===== CONFIG =====
LAB_NAME = "lab1"   # change per lab PC
ATT_DIR = "attendance"
os.makedirs(ATT_DIR, exist_ok=True)

# ===== SESSION LOGIC =====
def current_session():
    hour = datetime.now().hour
    start = (hour // 2) * 2
    end = start + 2
    return f"{start:02d}-{end:02d}"

def session_csv():
    today = date.today()
    return os.path.join(
        ATT_DIR,
        f"{LAB_NAME}_{today}_{current_session()}.csv"
    )

# ===== CSV HELPERS =====
def read_attendance():
    if not os.path.exists(session_csv()):
        return []
    with open(session_csv(), "r", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)
        return list(reader)

def roll_key(roll):
    return [int(x) if x.isdigit() else x for x in re.findall(r'\d+|\D+', roll)]

def sort_attendance_by_roll():
    rows = read_attendance()
    if not rows:
        return

    rows.sort(key=lambda r: roll_key(r[1]))

    with open(session_csv(), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["Name", "Registration No", "System No", "IP Address", "Date", "Session"]
        )
        writer.writerows(rows)

# ===== ROUTES =====
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"].strip()
        reg_no = request.form["reg_no"].strip()
        system_no = request.form["system_no"].strip()
        ip_addr = request.remote_addr

        rows = read_attendance()

        # ❌ Block duplicate roll numbers
        for r in rows:
            if r[1] == reg_no:
                flash("Attendance already marked for this roll number.")
                return redirect(url_for("index"))

        # 🔁 Overwrite rule: one IP = one entry
        rows = [r for r in rows if r[3] != ip_addr]

        rows.append([
            name,
            reg_no,
            system_no,
            ip_addr,
            date.today(),
            current_session()
        ])

        with open(session_csv(), "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["Name", "Registration No", "System No", "IP Address", "Date", "Session"]
            )
            writer.writerows(rows)

        flash("Attendance marked successfully!")
        return redirect(url_for("index"))

    return render_template(
        "index.html",
        session=current_session(),
        lab=LAB_NAME
    )

@app.route("/finalize")
def finalize():
    sort_attendance_by_roll()
    flash("Attendance finalized and sorted by roll number.")
    return redirect(url_for("index"))

# ===== RUN =====
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
