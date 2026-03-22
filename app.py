from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import mysql.connector
import random
import sys
import traceback

app = Flask(__name__)
user_data = {}

def get_db():
    try:
        conn = mysql.connector.connect(
            host="127.0.0.1",
            port=3306,
            user="root",
            password="",
            database="college_chatbot",
            connection_timeout=10
        )
        return conn
    except Exception as e:
        print("DB ERROR:", e)
        traceback.print_exc()
        return None

@app.route("/whatsapp", methods=['GET', 'POST'])
def whatsapp_bot():
    try:
        print("REQUEST RECEIVED")
        incoming_msg = request.values.get('Body', '').strip().lower()
        sender = request.values.get('From', '')
        print("MSG:", incoming_msg)
        print("FROM:", sender)

        resp = MessagingResponse()
        msg = resp.message()

        if sender not in user_data:
            user_data[sender] = {"step": "ask_reg"}
            msg.body("👋 Welcome to College Bot!\nEnter your Register Number:")
            return str(resp)

        step = user_data[sender]["step"]
        print("STEP:", step)

        if step == "ask_reg":
            print("Connecting to DB...")
            db = get_db()
            if db is None:
                msg.body("❌ Database error.")
                return str(resp)
            print("DB Connected!")
            cursor = db.cursor(dictionary=True)
            print("Running query for:", incoming_msg)
            cursor.execute("SELECT * FROM students WHERE reg_no=%s", (incoming_msg,))
            student = cursor.fetchone()
            cursor.close()
            db.close()
            print("Query done. Result:", student)
            if student:
                user_data[sender]["reg_no"] = incoming_msg
                user_data[sender]["step"] = "menu"
                msg.body("✅ Login Successful!\nSend:\nattendance\nresult\nexam\ntimetable")
            else:
                msg.body("❌ Invalid Register Number. Try again.")
            return str(resp)

        if step == "menu":
            db = get_db()
            if db is None:
                msg.body("❌ Database error.")
                return str(resp)
            cursor = db.cursor(dictionary=True)
            reg_no = user_data[sender]["reg_no"]
            cursor.execute("SELECT * FROM students WHERE reg_no=%s", (reg_no,))
            student = cursor.fetchone()
            cursor.close()
            db.close()
            if not student:
                msg.body("❌ Student not found.")
                return str(resp)
            if "attendance" in incoming_msg:
                msg.body(f"📊 Attendance: {student['attendance']}%")
            elif "result" in incoming_msg:
                msg.body(f"📄 Result: {student['result']} | GPA: {student['gpa']}")
            elif "exam" in incoming_msg:
                msg.body(f"🏫 Exam Hall: {student['exam_hall']}")
            elif "timetable" in incoming_msg:
                msg.body(f"📅 Timetable:\n{student['timetable']}")
            elif "hi" in incoming_msg or "hello" in incoming_msg:
                msg.body("👋 Hello!\nSend: attendance / result / exam / timetable")
            else:
                msg.body("❓ Invalid option.")
            return str(resp)

    except Exception as e:
        print("FATAL ERROR:", e)
        traceback.print_exc()
        resp = MessagingResponse()
        resp.message().body("❌ Error occurred. Try again.")
        return str(resp)

    return str(resp)

if __name__ == "__main__":
    print("🚀 Starting...")
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=False
    )