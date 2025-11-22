import os
import base64
from datetime import datetime
import csv
from flask import Flask, render_template, request, redirect, url_for
import requests
import qrcode
from PIL import Image

# -----------------------------
# Auto-generate folders
# -----------------------------
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
FOLDERS = ["templates", "static", "faces"]
for folder in FOLDERS:
    path = os.path.join(PROJECT_DIR, folder)
    if not os.path.exists(path):
        os.makedirs(path)

# CSV log
CSV_FILE = os.path.join(PROJECT_DIR, "returned_books.csv")
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "timestamp",
                "student_id",
                "name",
                "course",
                "book_title",
                "image_filename",
            ]
        )

# -----------------------------
# EmailJS Config
# -----------------------------
EMAILJS_USER_ID = "0BHNOA1Y21hm4BYpL"
EMAILJS_SERVICE_ID = "service_33whmlc"
EMAILJS_TEMPLATE_STUDENT = "template_8kfwtdf"
EMAILJS_TEMPLATE_ADMIN = "template_qw01zab"
ADMIN_EMAIL = "admin@library.com"


def send_email(to_email: str, template_id: str, params: dict):
    url = "https://api.emailjs.com/api/v1.0/email/send"
    payload = {
        "service_id": EMAILJS_SERVICE_ID,
        "template_id": template_id,
        "user_id": EMAILJS_USER_ID,
        "template_params": params,
    }
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, json=payload, headers=headers)
    return response.status_code, response.text


# -----------------------------
# Flask App
# -----------------------------
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB max upload


@app.route("/", methods=["GET", "POST"])
def return_book():
    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        name = request.form.get("name", "").strip()
        course = request.form.get("course", "").strip()
        book_title = request.form.get("book_title", "").strip()
        email = request.form.get("email", "").strip()
        photo_base64 = request.form.get("photo_base64")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save face image if available
        filename = ""
        if (
            photo_base64
            and isinstance(photo_base64, str)
            and photo_base64.startswith("data:image")
        ):
            img_data = photo_base64.split(",")[1]
            img_bytes = base64.b64decode(img_data)
            filename = f"{student_id}_{timestamp}.png"
            filepath = os.path.join(PROJECT_DIR, "faces", filename)
            with open(filepath, "wb") as f:
                f.write(img_bytes)

        # CSV log
        with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, student_id, name, course, book_title, filename])

        # Generate QR code
        qr_data = f"Student:{name}\nID:{student_id}\nCourse:{course}\nBook:{book_title}\nReturn:{timestamp}"
        qr_img = qrcode.make(qr_data)
        qr_filename = os.path.join(
            PROJECT_DIR, "faces", f"qr_{student_id}_{timestamp}.png"
        )
        qr_img.save(open(qr_filename, "wb"))

        # Send emails
        student_params = {
            "student_name": name,
            "book_title": book_title,
            "return_date": timestamp,
        }
        admin_params = {
            "student_name": name,
            "student_id": student_id,
            "course": course,
            "book_title": book_title,
            "student_email": email,
            "image_filename": filename,
            "return_date": timestamp,
        }
        send_email(email, EMAILJS_TEMPLATE_STUDENT, student_params)
        send_email(ADMIN_EMAIL, EMAILJS_TEMPLATE_ADMIN, admin_params)

        return redirect(url_for("ticket", student_id=student_id, ts=timestamp))

    return render_template("return_form.html")


@app.route("/ticket")
def ticket():
    student_id = request.args.get("student_id")
    ts = request.args.get("ts")
    qr_filename = f"faces/qr_{student_id}_{ts}.png"
    return render_template(
        "ticket.html", student_id=student_id, ts=ts, qr_filename=qr_filename
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
