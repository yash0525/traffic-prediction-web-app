import os
from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime, timedelta
import pandas as pd
import joblib
import random
import requests
from flask import session, redirect, url_for


otp_store = {} 
FAST2SMS_API_KEY = 'FCGZcYusy4zWS8fdiHKJAp2qtajg1TklNLvexRM095nDUwQ3mP716zWUhrtfpnKvFGq0oJXyDVekRbcO' 

# Set base directory as the root folder containing backend and frontend folders
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "frontend/static"),
    static_url_path="/static"
)
app.secret_key = "sindhudurg_secret_2025" 

# Dictionary of roads for matching
roads = {
    "nh66": "NH66_Sawantwadi_Kudal_Malvan_Vengurla",
    "sh115": "SH115_Kudal_Vengurla",
    "sh121": "SH121_Kankavli_Banda_Malvan",
    "sh123": "SH123_Vaibhavwadi_Dodamarg",
    "sh144": "SH144_Kankavli_Deobag",
    "sh145": "SH145_Banda_Vaibhavwadi",
    "dr1": "DR1_Kudal_Sawantwadi",
    "dr2": "DR2_Malvan_Tarkarli",
    "dr3": "DR3_Vaibhavwadi_Banda",
    "dr4": "DR4_Kankavli_Devgad",
}

construction_roads = ["SH123_Vaibhavwadi_Dodamarg", "DR4_Kankavli_Devgad"]

travel_times = {
    ("kankavli", "malvan"): 45,
    ("kudal", "malvan"): 30,
    ("malvan", "tarkarli"): 20,
}

def find_road_code(user_message):
    user_message = user_message.lower()
    for key in roads:
        if key in user_message:
            return roads[key]
    return None

def predict_traffic(road, datetime_str, rainfall):
    try:
        model_path = os.path.join(BASE_DIR, "backend/models", f"traffic_model_{road}.pkl")
        if not os.path.exists(model_path):
            return {"error": f"Model not found for road: {road}"}

        model = joblib.load(model_path)
        df_future = pd.DataFrame({"ds": [pd.to_datetime(datetime_str)], "rainfall": [rainfall]})
        forecast = model.predict(df_future)
        vehicle_count = int(forecast['yhat'][0])

        congestion = "Low" if vehicle_count < 100 else "Medium" if vehicle_count < 200 else "High"
        return {
            "vehicle_count": vehicle_count,
            "congestion_level": congestion
        }
    except Exception as e:
        return {"error": str(e)}

@app.route("/")
def welcome():
    # Serve welcome.html from frontend folder
    return send_from_directory(os.path.join(BASE_DIR, "frontend"), "welcome.html")

@app.route("/predict")
def predict_page():
    if not session.get("logged_in"):
        return redirect(url_for("login_page"))
    return send_from_directory(os.path.join(BASE_DIR, "frontend"), "predict.html")


@app.route("/api/predict", methods=["GET"])
def predict():
    road = request.args.get("road")
    datetime_str = request.args.get("datetime")
    rainfall_str = request.args.get("rainfall", "0")

    if not road or not datetime_str:
        return jsonify({"error": "Missing 'road' or 'datetime'"}), 400

    try:
        rainfall = float(rainfall_str)
    except ValueError:
        return jsonify({"error": "Invalid rainfall value"}), 400

    # Model path inside backend/models folder
    model_path = os.path.join(BASE_DIR, "backend/models", f"traffic_model_{road}.pkl")
    if not os.path.exists(model_path):
        return jsonify({"error": f"Model not found for road: {road}"}), 404

    try:
        model = joblib.load(model_path)
        df_future = pd.DataFrame({"ds": [pd.to_datetime(datetime_str)], "rainfall": [rainfall]})
        forecast = model.predict(df_future)
        vehicle_count = int(forecast['yhat'][0])
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    congestion = "Low" if vehicle_count < 100 else "Medium" if vehicle_count < 200 else "High"

    return jsonify({
        "road": road,
        "datetime": datetime_str,
        "vehicle_count": vehicle_count,
        "congestion_level": congestion
    })

@app.route("/api/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").lower()

    greetings = ["hi", "hello", "hey", "good morning", "good evening"]
    farewells = ["bye", "goodbye", "see you", "take care"]

    if any(greet in user_message for greet in greetings):
        return jsonify({"reply": "Hello! How can I help you with Sindhudurg traffic today?"})

    if any(farewell in user_message for farewell in farewells):
        return jsonify({"reply": "Goodbye! Drive safe and have a nice day."})

    if any(word in user_message for word in ["tip", "advice", "safety"]):
        return jsonify({"reply": "Remember to avoid peak hours 8-10 AM and 5-7 PM. Always wear your seatbelt and drive safely!"})

    if any(word in user_message for word in ["road", "covered"]):
        road_list = ", ".join(roads.values())
        return jsonify({"reply": f"I cover these roads: {road_list}."})

    if "rainfall" in user_message:
        return jsonify({"reply": "Rainfall is measured in millimeters and impacts traffic congestion predictions."})

    if any(word in user_message for word in ["accuracy", "good"]):
        return jsonify({"reply": "Our traffic prediction model is trained on historical data and provides reasonably accurate forecasts."})

    if "help" in user_message:
        return jsonify({"reply": "You can ask me about traffic predictions, tips, or road coverage."})

    if any(word in user_message for word in ["thank", "thanks"]):
        return jsonify({"reply": "You’re welcome! Let me know if you need any other info."})

    if "traffic" in user_message and "now" in user_message:
        road_code = find_road_code(user_message)
        if road_code:
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            response = predict_traffic(road_code, now_str, 0)
            if "error" in response:
                return jsonify({"reply": f"Sorry, couldn't get traffic info: {response['error']}"})
            return jsonify({"reply": f"Current predicted traffic on {road_code} is {response['congestion_level']} congestion with approx. {response['vehicle_count']} vehicles."})
        else:
            return jsonify({"reply": "Please specify a valid road name to get current traffic info."})

    if "how long" in user_message or "time to reach" in user_message:
        for (src, dest), mins in travel_times.items():
            if src in user_message and dest in user_message:
                return jsonify({"reply": f"Average travel time from {src.capitalize()} to {dest.capitalize()} is approximately {mins} minutes."})
        return jsonify({"reply": "Please specify the start and end locations clearly."})

    if "best time" in user_message or "avoid traffic" in user_message:
        return jsonify({"reply": "Best times to travel are before 8 AM or after 7 PM to avoid peak traffic."})

    if "construction" in user_message or "road work" in user_message:
        roads_mentioned = [road for road in construction_roads if road.lower() in user_message]
        if roads_mentioned:
            return jsonify({"reply": f"Yes, there is construction work on these roads: {', '.join(roads_mentioned)}. Expect delays."})
        else:
            return jsonify({"reply": "Currently, no construction work reported on the roads you mentioned."})

    if "tomorrow" in user_message and "traffic" in user_message:
        road_code = find_road_code(user_message)
        if not road_code:
            road_code = list(roads.values())[0]
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d 08:00:00")
        response = predict_traffic(road_code, tomorrow, 0)
        if "error" in response:
            return jsonify({"reply": f"Sorry, couldn't get tomorrow's traffic info: {response['error']}"})
        return jsonify({"reply": f"Traffic prediction for tomorrow morning on {road_code} is {response['congestion_level']} congestion with approx. {response['vehicle_count']} vehicles."})

    return jsonify({"reply": "Sorry, I didn't understand that. Can you please rephrase?"})

@app.route("/chat")
def chat_page():
    return send_from_directory(os.path.join(BASE_DIR, "frontend"), "chatbot.html")

@app.route("/login")
def login_page():
    return send_from_directory(os.path.join(BASE_DIR, "frontend"), "login.html")
@app.route("/send-otp", methods=["POST"])
def send_otp():
    data = request.json
    phone = data.get("phone")

    if not phone or len(phone) != 10 or not phone.isdigit():
        return jsonify({"success": False, "message": "Invalid phone number"}), 400

    otp = str(random.randint(1000, 9999))
    otp_store[phone] = otp

    # Instead of sending via Fast2SMS, just print the OTP here for testing
    print(f"[MOCK OTP] OTP for {phone} is {otp}")

    # For demo, return success and optionally send OTP back (remove otp from response in real apps)
    return jsonify({"success": True, "otp": otp})

@app.route("/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    phone = data.get("phone")
    user_otp = data.get("otp")

    if phone in otp_store and otp_store[phone] == user_otp:
        otp_store.pop(phone)
        session["logged_in"] = True  # ✅ Set session
        return jsonify({"success": True})
    else:
        return jsonify({"success": False})


if __name__ == "__main__":
    app.run(debug=True)
