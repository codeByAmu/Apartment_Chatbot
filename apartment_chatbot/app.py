from flask import Flask, render_template, request, redirect, url_for, session
from flask_socketio import SocketIO, send
from db import complaints_col, chat_col
from datetime import datetime
from bson import ObjectId

app = Flask(__name__)
app.config["SECRET_KEY"] = "apartment_secret"
socketio = SocketIO(app, cors_allowed_origins="*")



@app.route("/")
def home():
    return render_template("home.html")

@app.route("/index")
def index():
    return render_template("chat.html")

@app.route("/admin")
def admin_dashboard():
    complaints = list(complaints_col.find().sort("created_at", -1))
    return render_template("admin_dashboard.html", complaints=complaints)



@socketio.on("message")
def handle_message(msg):
    response = chatbot_logic(msg)

    chat_col.insert_one({
        "user_message": msg,
        "bot_reply": response,
        "time": datetime.now()
    })

    send(response)



def chatbot_logic(msg):
    msg = msg.lower().strip()

    
    if "step" not in session:
        session["step"] = None

    
    if msg == "complaint":
        session["step"] = "ask_name"
        return "📝 Please enter your **name** to register the complaint."

    
    if session.get("step") == "ask_name":
        session["user_name"] = msg.title()
        session["step"] = "ask_flat"
        return "🏠 Please enter your **flat number** (Example: A-101)."

   
    if session.get("step") == "ask_flat":
        session["flat_no"] = msg.upper()
        session["step"] = "ask_complaint"
        return "🛠 Please describe your **complaint**."

    
    if session.get("step") == "ask_complaint":
        complaints_col.insert_one({
            "user_name": session["user_name"],
            "flat_no": session["flat_no"],
            "complaint": msg,
            "status": "Open",
            "created_at": datetime.now()
        })

        session.clear()
        return "✅ Complaint registered successfully. Our team will update the status soon."

    
    if msg == "complaint status":
        session["step"] = "ask_status_name"
        return "🔍 Please enter the **name used while creating the complaint**."
    
        
    if session.get("step") == "ask_status_name":
        name = msg.title()

        complaint = complaints_col.find_one(
        {"user_name": name},
        sort=[("created_at", -1)]
        )

        session.clear()

        if complaint:
            return (
            f"📌 Complaint Status\n"
            f"Name: {complaint['user_name']}\n"
            f"Flat: {complaint['flat_no']}\n"
            f"Complaint: {complaint['complaint']}\n"
            f"Status: {complaint['status']}"
            )
        else:
            return f"❌ No complaints found for **{name}**."

        


    
    responses = {
        "hi": "👋 Welcome to Apartment Helpdesk. How can I help you?",
        "maintenance": "💰 Monthly maintenance is ₹2500. Due date: 5th of every month.",
        "water": "🚰 Water supply timing: 5 AM – 8 AM.",
        "parking": "🚗 Parking is allowed only in your assigned slot.",
        "security": "🛡 Security service is available 24/7.",
        "bye": "👋 Thank you! Have a great day."
        
        
    }

    for key in responses:
        if key in msg:
            return responses[key]

    return (
        "🤖 I can help with:\n"
        "- Maintenance\n"
        "- Complaint\n"
        "- Complaint status\n"
        "- Water timing\n"
        "- Parking & security"
    )



@app.route("/update_status/<id>", methods=["POST"])
def update_status(id):
    new_status = request.form["status"]  
    complaints_col.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"status": new_status}}
    )
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    socketio.run(app, debug=True)
