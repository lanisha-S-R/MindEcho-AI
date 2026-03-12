from flask import Flask, request, jsonify, render_template_string, session, redirect
from textblob import TextBlob
import smtplib
from email.mime.text import MIMEText
import random

app = Flask(__name__)
app.secret_key = "mindecho"

# ---------------- EMAIL CONFIG ----------------
SENDER_EMAIL = "lani13022008@gmail.com"
APP_PASSWORD = "teqx dtzn qbfo btzy"

# store emotion values
emotion_history = []

# ---------------- AI RESPONSES ----------------
support_responses = [
"I'm really sorry you're feeling this way. I'm here to listen.",
"Thank you for sharing that with me. Would you like to tell me more?",
"You don't have to go through this alone. I'm here with you.",
"Your feelings are valid. What happened today?",
"I'm glad you reached out. Talking can help sometimes."
]

happy_responses = [
"That's great to hear! I'm happy for you.",
"I'm glad you're feeling good today!",
"That sounds wonderful! Tell me more."
]

stress_responses = [
"Stress can feel overwhelming. Try taking a deep breath.",
"What is causing the most pressure right now?",
"You deserve some rest. I'm here to listen."
]

suicide_responses = [
"I'm really concerned about you. You deserve support and care.",
"You are not alone. Please consider talking to someone you trust.",
"Your life matters. Reaching out to someone close could really help."
]

# ---------------- AI CHAT ----------------
def ai_reply(text):

    text = text.lower()

    if "hello" in text or "hi" in text:
        return "Hello 👋 I'm MindEcho. How are you feeling today?"

    if "how are you" in text:
        return "I'm here to listen. How are you feeling today?"

    if "what are you doing" in text:
        return "I'm here talking with you and trying to support you."

    if "who are you" in text:
        return "I'm MindEcho, an AI designed to support mental wellbeing."

    if "sad" in text or "depressed" in text:
        return random.choice(support_responses)

    if "happy" in text or "good" in text:
        return random.choice(happy_responses)

    if "stress" in text or "anxious" in text:
        return random.choice(stress_responses)

    if "suicide" in text or "kill myself" in text or "want to die" in text:
        return random.choice(suicide_responses)

    return random.choice(support_responses)

# ---------------- RISK DETECTION ----------------
def calculate_risk(text):

    text = text.lower()

    if "suicide" in text or "kill myself" in text or "want to die" in text:
        return 95

    polarity = TextBlob(text).sentiment.polarity

    if polarity > 0:
        return 20
    elif polarity > -0.3:
        return 40
    elif polarity > -0.6:
        return 70
    else:
        return 85

# ---------------- EMAIL ALERT ----------------
def send_email(receiver, risk):

    msg = MIMEText(f"""
MindEcho Emergency Alert

High emotional risk detected.

Risk Score: {risk}

Please check the user immediately.
""")

    msg["Subject"] = "MindEcho Emergency Alert"
    msg["From"] = SENDER_EMAIL
    msg["To"] = receiver

    server = smtplib.SMTP_SSL("smtp.gmail.com",465)
    server.login(SENDER_EMAIL,APP_PASSWORD)
    server.send_message(msg)
    server.quit()

# ---------------- LOGIN PAGE ----------------
login_page = """

<html>
<head>

<title>MindEcho Login</title>

<style>

body{
background:#0f172a;
font-family:Arial;
display:flex;
justify-content:center;
align-items:center;
height:100vh;
color:white;
}

.box{
background:#1e293b;
padding:40px;
border-radius:10px;
width:300px;
text-align:center;
}

input{
width:100%;
padding:10px;
margin-top:10px;
border:none;
border-radius:5px;
}

button{
margin-top:15px;
padding:10px;
width:100%;
background:#38bdf8;
border:none;
border-radius:5px;
cursor:pointer;
}

</style>

</head>

<body>

<div class="box">

<h2>🧠 MindEcho Login</h2>

<form method="POST">

<input name="email" placeholder="Emergency Email" required>

<button type="submit">Start</button>

</form>

</div>

</body>

</html>

"""

# ---------------- DASHBOARD ----------------
dashboard_page = """

<html>

<head>

<title>MindEcho</title>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>

body{
margin:0;
font-family:Arial;
background:#0f172a;
color:white;
display:flex;
}

.sidebar{
width:250px;
background:#020617;
height:100vh;
padding:20px;
}

.history-item{
padding:10px;
background:#1e293b;
margin-bottom:10px;
border-radius:6px;
}

.main{
flex:1;
padding:20px;
}

#chatbox{
height:350px;
background:#020617;
padding:15px;
overflow-y:auto;
border-radius:10px;
}

.msg{
margin:10px 0;
padding:12px;
border-radius:10px;
max-width:70%;
}

.user{
background:#38bdf8;
margin-left:auto;
}

.bot{
background:#334155;
}

.input-area{
display:flex;
margin-top:10px;
}

input{
flex:1;
padding:10px;
border:none;
border-radius:6px;
}

button{
padding:10px;
margin-left:10px;
background:#38bdf8;
border:none;
border-radius:6px;
cursor:pointer;
}

.riskbar{
height:20px;
background:#334155;
border-radius:10px;
margin-top:10px;
overflow:hidden;
}

.riskfill{
height:100%;
background:red;
width:0%;
}

.typing{
font-style:italic;
opacity:0.7;
}

</style>

</head>

<body>

<div class="sidebar">

<h3>Chat History</h3>

<div id="history"></div>

</div>

<div class="main">

<h2>🧠 MindEcho Mental Health Monitor</h2>

<div id="chatbox"></div>

<div class="input-area">

<input id="msg" placeholder="Type message">

<button onclick="send()">Send</button>

</div>

<div class="riskbar">
<div class="riskfill" id="riskfill"></div>
</div>

<h3>Emotion Trend</h3>
<canvas id="emotionChart"></canvas>

</div>

<script>

let ctx = document.getElementById("emotionChart").getContext("2d")

let emotionChart = new Chart(ctx, {
type: "line",
data: {
labels: [],
datasets: [{
label: "Emotion Level",
data: [],
borderColor: "cyan",
fill: false
}]
},
options:{
scales:{
y:{
min:-1,
max:1
}
}
}
})

async function send(){

let text = document.getElementById("msg").value

if(text==="") return

let chat = document.getElementById("chatbox")
let history = document.getElementById("history")

chat.innerHTML += `<div class='msg user'>${text}</div>`
history.innerHTML += `<div class='history-item'>${text}</div>`

document.getElementById("msg").value=""

chat.innerHTML += `<div class='msg bot typing' id='typing'>MindEcho is typing...</div>`

let res = await fetch("/chat",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({message:text})
})

let data = await res.json()

document.getElementById("typing").remove()

chat.innerHTML += `<div class='msg bot'>${data.reply}</div>`

document.getElementById("riskfill").style.width = data.risk + "%"

emotionChart.data.labels.push("Msg " + emotionChart.data.labels.length)
emotionChart.data.datasets[0].data = data.emotion
emotionChart.update()

chat.scrollTop = chat.scrollHeight

}

</script>

</body>

</html>

"""

# ---------------- ROUTES ----------------
@app.route("/", methods=["GET","POST"])
def login():

    if request.method == "POST":
        session["receiver"] = request.form["email"]
        return redirect("/dashboard")

    return render_template_string(login_page)

@app.route("/dashboard")
def dashboard():
    return render_template_string(dashboard_page)

@app.route("/chat", methods=["POST"])
def chat():

    text = request.json["message"]

    sentiment = TextBlob(text).sentiment.polarity
    emotion_history.append(sentiment)

    risk = calculate_risk(text)

    if risk > 80:
        send_email(session["receiver"], risk)

    reply = ai_reply(text)

    return jsonify({
        "reply": reply,
        "risk": risk,
        "emotion": emotion_history
    })

if __name__ == "__main__":
    app.run(debug=True)