from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

users = []

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    users.append(data)
    return jsonify({"message": "تم التسجيل"})

@app.route('/login', methods=['POST'])
def login():
    data = request.json

    for u in users:
        if u["email"] == data["email"] and u["password"] == data["password"]:
            return jsonify({"message": "نجح الدخول"})

    return jsonify({"message": "خطأ في البيانات"}), 401

app.run()