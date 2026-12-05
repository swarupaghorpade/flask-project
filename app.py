from flask import Flask, jsonify, render_template, request, redirect, url_for
import certifi
import json
import os

try:
    from pymongo import MongoClient
    from pymongo.errors import PyMongoError
except ImportError:
    MongoClient = None

    class PyMongoError(Exception):
        pass

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MONGO_URI = os.environ.get("MONGO_URI")

client = None
collection = None

if MONGO_URI and MongoClient is not None:
    client = MongoClient(
        MONGO_URI,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=15000
    )
    db = client["flask_database"]
    todo_collection = db["todo_items"]
    collection = db["students"]


@app.route("/api")
def api():
    try:
        data_path = os.path.join(BASE_DIR, "data.json")
        with open(data_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return jsonify(data)

    except (FileNotFoundError, json.JSONDecodeError) as e:
        return jsonify({"error": str(e)}), 500


@app.route("/todo")
def todo(): 
 return render_template('todo.html')
def home():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()

    if not name or not email or not course:
        return render_template(
            "index.html",
            error="Please fill in all fields."
        )

    try:
        if client is None or collection is None:
            raise RuntimeError("MongoDB connection is not configured.")

        client.admin.command("ping")

        collection.insert_one({
            "name": name,
            "email": email,
            "course": course
        })

        return redirect(url_for("success"))

    except (PyMongoError, RuntimeError) as e:
        return render_template(
            "index.html",
            error=f"Database Error: {str(e)}"
        )


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():

    itemName = request.form.get('itemName')
    itemDescription = request.form.get('itemDescription')

    if not itemName or not itemDescription:
        return jsonify({"error": "All fields are required"}), 400

    todo_collection.insert_one({
        "itemName": itemName,
        "itemDescription": itemDescription
    })

    return jsonify({
        "message": "To-Do item submitted successfully"
    }), 201

