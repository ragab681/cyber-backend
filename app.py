from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import os
import bcrypt

app = Flask(__name__)
CORS(app)

# الاتصال بالداتابيز
DATABASE_URL = os.environ.get("DATABASE_URL")
conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

# إنشاء جدول المستخدمين
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name TEXT,
    phone TEXT,
    email TEXT UNIQUE,
    password TEXT,
    is_admin BOOLEAN DEFAULT FALSE,
    is_blocked BOOLEAN DEFAULT FALSE
)
""")
conn.commit()

# ==============================
# تسجيل حساب
# ==============================
@app.route('/register', methods=['POST'])
def register():
    data = request.json

    name = data.get("name")
    phone = data.get("phone")
    email = data.get("email")
    password = data.get("password")

    if not name or not phone or not email or not password:
        return jsonify({"message": "بيانات ناقصة"}), 400

    # تشفير الباسورد
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    try:
        cur.execute(
            "INSERT INTO users (name, phone, email, password) VALUES (%s,%s,%s,%s)",
            (name, phone, email, hashed.decode('utf-8'))
        )
        conn.commit()
        return jsonify({"message": "تم إنشاء الحساب بنجاح 🔥"})
    except:
        return jsonify({"message": "الإيميل مستخدم بالفعل ❌"}), 400


# ==============================
# تسجيل دخول
# ==============================
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    cur.execute(
        "SELECT password, is_blocked FROM users WHERE email=%s",
        (email,)
    )

    user = cur.fetchone()

    if not user:
        return jsonify({"message": "بيانات غلط ❌"}), 401

    stored_password = user[0]
    is_blocked = user[1]

    # فك التشفير
    if not bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):
        return jsonify({"message": "بيانات غلط ❌"}), 401

    if is_blocked:
        return jsonify({"message": "تم حظرك ❌"}), 403

    return jsonify({"message": "تم تسجيل الدخول 👌"})


# ==============================
# جلب المستخدمين (Admin)
# ==============================
@app.route('/users', methods=['GET'])
def get_users():
    cur.execute("SELECT id, name, email, is_blocked FROM users")
    users = cur.fetchall()

    result = []
    for u in users:
        result.append({
            "id": u[0],
            "name": u[1],
            "email": u[2],
            "blocked": u[3]
        })

    return jsonify(result)


# ==============================
# حظر مستخدم
# ==============================
@app.route('/block', methods=['POST'])
def block_user():
    data = request.json
    user_id = data.get("id")

    cur.execute(
        "UPDATE users SET is_blocked=TRUE WHERE id=%s",
        (user_id,)
    )
    conn.commit()

    return jsonify({"message": "تم حظر المستخدم 🚫"})


# ==============================
# فك الحظر
# ==============================
@app.route('/unblock', methods=['POST'])
def unblock_user():
    data = request.json
    user_id = data.get("id")

    cur.execute(
        "UPDATE users SET is_blocked=FALSE WHERE id=%s",
        (user_id,)
    )
    conn.commit()

    return jsonify({"message": "تم فك الحظر ✅"})


# ==============================
# تشغيل السيرفر
# ==============================
if __name__ == "__main__":
    app.run()
