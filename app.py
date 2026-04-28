from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import os

app = Flask(__name__)
CORS(app)

# الاتصال بالداتابيز
DATABASE_URL = os.environ.get("DATABASE_URL")

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

# إنشاء جدول لو مش موجود
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name TEXT,
    phone TEXT,
    email TEXT UNIQUE,
    password TEXT
)
""")
conn.commit()

# تسجيل حساب
@app.route('/register', methods=['POST'])
def register():
    data = request.json

    try:
        cur.execute(
            "INSERT INTO users (name, phone, email, password) VALUES (%s,%s,%s,%s)",
            (data["name"], data["phone"], data["email"], data["password"])
        )
        conn.commit()
        return jsonify({"message": "تم التسجيل بنجاح 🔥"})
    except:
        return jsonify({"message": "الإيميل مستخدم بالفعل ❌"}), 400


# تسجيل دخول
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    cur.execute(
        "SELECT * FROM users WHERE email=%s AND password=%s",
        (data["email"], data["password"])
    )

    user = cur.fetchone()

    if user:
        return jsonify({"message": "تم تسجيل الدخول 👌"})
    else:
        return jsonify({"message": "بيانات غلط ❌"}), 401


if __name__ == "__main__":
    app.run()
