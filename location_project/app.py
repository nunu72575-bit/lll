from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
from datetime import datetime
import os

app = Flask(__name__)

# ============== إعداد الاتصال بقاعدة البيانات ==============
# غيّر الرابط هون لو رح تستخدم MongoDB Atlas (السحابي)
# مثال: mongodb+srv://username:password@cluster.mongodb.net/
MONGO_URI ="mongodb+srv://abdullahalsinjilawi:abd23ull8ah2010@cluster0.1j0zkri.mongodb.net/?appName=Cluster0"

client = MongoClient(MONGO_URI)
db = client["location_project"]
locations_collection = db["locations"]


# ============== صفحة المستخدم (العداد + الموقع) ==============
@app.route("/")
def index():
    return render_template("index.html")


# ============== صفحة الأدمن (جدول + خريطة) ==============
@app.route("/admin")
def admin():
    return render_template("admin.html")


# ============== API: حفظ موقع جديد ==============
@app.route("/api/locations", methods=["POST"])
def save_location():
    data = request.get_json()

    lat = data.get("latitude")
    lng = data.get("longitude")

    if lat is None or lng is None:
        return jsonify({"error": "بيانات ناقصة"}), 400

    location_doc = {
        "latitude": lat,
        "longitude": lng,
        "accuracy": data.get("accuracy"),
        "timestamp": datetime.utcnow(),
        "user_agent": request.headers.get("User-Agent", "unknown")
    }

    result = locations_collection.insert_one(location_doc)

    return jsonify({
        "success": True,
        "id": str(result.inserted_id)
    }), 201


# ============== API: جلب كل المواقع (لصفحة الأدمن) ==============
@app.route("/api/locations", methods=["GET"])
def get_locations():
    locations = list(locations_collection.find().sort("timestamp", -1))

    # تحويل ObjectId و datetime لصيغة JSON قابلة للعرض
    for loc in locations:
        loc["_id"] = str(loc["_id"])
        loc["timestamp"] = loc["timestamp"].strftime("%Y-%m-%d %H:%M:%S")

    return jsonify(locations)


if __name__ == "__main__":
    # host="0.0.0.0" عشان يشتغل صح لما ننشره أونلاين
    app.run(host="0.0.0.0", port=5000, debug=True)