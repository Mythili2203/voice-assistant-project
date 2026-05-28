from flask import Flask, render_template, request, jsonify
import webbrowser
import urllib.parse
import re 
import datetime
import os
import speedtest
import requests
import pyjokes
import randfacts
import psutil
import random
import PyPDF2
import pandas as pd
from docx import Document

app = Flask(__name__)
# ✅ OpenWeather API Key
API_KEY = "91ec03b47e3f4aca2de7d14445660c3a"

# ✅ Ollama URL (Local AI)
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

NEWS_API_KEY = "HN4Ebqu3vyaMKuGq91Kp92CJrBg3uPby"

# ====================== Home ====================
@app.route("/")
def home():
    return render_template("index.html")

# ================ AI & Commands =================
@app.route("/command", methods=["POST"])
def command():
    data = request.json
    user_command = data["command"].lower().strip()

    # ================= GOOGLE =================
    if "open google" in user_command:
        webbrowser.open("https://www.google.com")
        return jsonify({"response": "Opening Google"})
    
    #===================BATTERY=================

    elif "system info" in user_command or "computer status" in user_command:

       cpu = psutil.cpu_percent()
       ram = psutil.virtual_memory().percent
       battery = psutil.sensors_battery()

       battery_text = f"{battery.percent}%" if battery else "Battery not detected"

       return jsonify({
        "response": f"CPU usage is {cpu} percent. RAM usage is {ram} percent. Battery is {battery_text}"
    })

    # ================= YOUTUBE =================
    elif "open youtube" in user_command:
        webbrowser.open("https://www.youtube.com")
        return jsonify({"response": "Opening YouTube"})

    # ================= GMAIL =================
    elif "open gmail" in user_command:
        webbrowser.open("https://mail.google.com")
        return jsonify({"response": "Opening Gmail"})

    # ================= TIME =================
    elif "time" in user_command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        return jsonify({"response": f"Current time is {current_time}"})
    
    #======================== NEWS =======================
    elif "recent news" in user_command or "tamilnadu news" in user_command:
      url = f"https://newsapi.org/v2/everything?q=Tamil Nadu&apiKey={NEWS_API_KEY}&pageSize=5"
      response = requests.get(url)
      news = response.json()

      if news.get("status") != "ok":
          return jsonify({"response": "News service error"})

      headlines = []
      for article in news["articles"][:5]:
              headlines.append(article["title"])

      return jsonify({"response": "\n".join(headlines)})

    # ================= DATE =================
    elif "date" in user_command:
        today = datetime.date.today().strftime("%B %d, %Y")
        return jsonify({"response": f"Today is {today}"})
    #=================JOKES =========================
    elif "joke" in user_command:

     joke = pyjokes.get_joke()

     return jsonify({
        "response": joke
    })
    #============== FACT ================
    elif "fact" in user_command:
       fact = randfacts.get_fact()
       return jsonify({
        "response": fact
    })

    # ================= WEATHER =================
    elif "weather" in user_command:
      city = user_command.lower()
      city = city.replace("tell me", "")
      city = city.replace("what is", "")
      city = city.replace("weather in", "")
      city = city.replace("weather", "")
      city = city.strip()
      if city == "":
         city = "Chennai"

      try:
          url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

          response = requests.get(url)
          data = response.json()

          if data.get("cod") != 200:
              return jsonify({"response": f"City not found. Try like: weather in Chennai"})

          temp = data["main"]["temp"]
          desc = data["weather"][0]["description"]

          return jsonify({
            "response": f"Temperature in {city.title()} is {temp}°C with {desc}"
        })

      except Exception as e:
             return jsonify({"response": "Weather service error"})

    # ================= WHATSAPP =================
    elif "whatsapp" in user_command or "whats" in user_command:

      numbers = re.findall(r'\d+', user_command)

      if not numbers:
        return jsonify({"response": "Please say number clearly"})

      number = "".join(numbers)

      if len(number) == 10:
        number = "91" + number

      message = user_command

      for word in ["whatsapp", "whats", "app", "open"]:
        message = message.replace(word, "")

      for num in numbers:
        message = message.replace(num, "")

      message = message.strip()

      if message == "":
        message = "Hello"

      encoded = urllib.parse.quote(message)

      url = f"https://api.whatsapp.com/send?phone={number}&text={encoded}"

      return jsonify({
        "response": "Opening WhatsApp",
        "url": url   # 🔥 MUST ADD
    })
    # ================= WIKIPEDIA =================
    elif "wikipedia" in user_command:
        topic = user_command.replace("wikipedia", "").strip()
        if topic == "":
            return jsonify({"response": "Please say a topic to search"})
        url = f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}"
        webbrowser.open(url)
        return jsonify({"response": f"Opening Wikipedia page for {topic}"})

    # ================= MOTIVATION =================
    elif "motivate me" in user_command:
        quotes = [
            "Believe in yourself and all that you are.",
            "Success starts with self discipline.",
            "Push yourself because no one else will do it for you.",
            "You are stronger than you think.",
            "Never give up. Great things take time."
        ]
        return jsonify({"response": random.choice(quotes)})
    
    #===============CAMERA===========================
    elif "open camera" in user_command:
      os.system("start microsoft.windows.camera:")
      return jsonify({"response": "Opening camera"})

   #================CALCULATOR=======================
    elif "calculate" in user_command:
      expression = user_command.replace("calculate", "")
      try:
        result = eval(expression)
        return jsonify({"response": f"Answer is {result}"})
      except:
        return jsonify({"response": "Sorry, I can't calculate that"})
    
    #================BATTERY==========================
   

    elif "battery" in user_command:
       battery = psutil.sensors_battery()
       return jsonify({"response": f"Battery is at {battery.percent} percent"})
    
    #===========SHUTDOWN-------------
    elif "shutdown computer" in user_command:
       os.system("shutdown /s /t 1")
       return jsonify({"response": "Shutting down the computer"})
    
    #===========speed test===============
    elif "internet speed" in user_command:

      st = speedtest.Speedtest()
      download = round(st.download() / 1_000_000, 2)
      upload = round(st.upload() / 1_000_000, 2)

      return jsonify({
        "response": f"Download speed is {download} Mbps and upload speed is {upload} Mbps"
    })
    
    #=================ADVICE=====================
    elif "advice" in user_command:

       advices = [
        "Focus on one task at a time.",
        "Consistency beats motivation.",
        "Learn something new every day.",
        "Take breaks to stay productive.",
        "Invest in your skills."
       ]

       return jsonify({"response": random.choice(advices)})
    #==============INSTA/CHATGPT=========
    elif "open instagram" in user_command:
     webbrowser.open("https://www.instagram.com")
     return jsonify({"response": "Opening Instagram"})
    elif "open chatgpt" in user_command:
     webbrowser.open("https://www.chatgpt.com")
     return jsonify({"response": "Opening Chatgpt"})
    
    #=============music===================
    elif "play music" in user_command:
      music_folder = r"C:\Users\ELCOT\OneDrive\Music"
      songs = os.listdir(music_folder)
      os.startfile(os.path.join(music_folder, random.choice(songs)))
      return jsonify({"response": "Playing music"})

    # ========== INTERVIEW QUESTION =================
    elif "interview question" in user_command:
        questions = [
            "Tell me about yourself.",
            "What are your strengths?",
            "Why should we hire you?",
            "What are your career goals?",
            "Explain your final year project."
        ]
        return jsonify({"response": random.choice(questions)})
    
    
    # ============ AI BRAIN (OLLAMA) ====================
    else:
        try:
            payload = {
                "model": "tinylla",  # Lightweight model for low RAM
                "prompt": user_command,
                "stream": False
            }
            response = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=120
            )
            if response.status_code != 200:
                return jsonify({"response": f"Ollama error: {response.status_code}"})
            result = response.json()
            ai_reply = result.get("response", "").strip()
            if not ai_reply:
                return jsonify({"response": "AI returned empty response"})
            return jsonify({"response": ai_reply})
        except Exception as e:
            return jsonify({"response": f"AI service error: {str(e)}"})
   
# ====== FOLDER UPLOAD + READ + AI EXPLAIN ====#
@app.route("/upload-folder", methods=["POST"])
def upload_folder():

    if "files" not in request.files:
        return jsonify({"response": "No files uploaded"})

    files = request.files.getlist("files")
    combined_text = ""

    for file in files:
        filename = file.filename
        ext = os.path.splitext(filename)[1].lower()

        try:
            # TEXT FILES
            if ext in [".txt", ".md", ".py"]:
                content = file.read().decode("utf-8", errors="ignore")

            # PDF
            elif ext == ".pdf":
                pdf = PyPDF2.PdfReader(file)
                content = ""
                for page in pdf.pages[:3]:
                    text = page.extract_text()
                    if text:
                        content += text

            # WORD
            elif ext == ".docx":
                doc = Document(file)
                content = "\n".join([p.text for p in doc.paragraphs[:20]])

            # CSV
            elif ext == ".csv":
                df = pd.read_csv(file)
                content = df.head(20).to_string()

            # EXCEL
            elif ext in [".xlsx", ".xls"]:
                df = pd.read_excel(file)
                content = df.head(20).to_string()

            else:
                continue

            combined_text += f"\nFile: {filename}\n{content[:1000]}\n"

        except Exception as e:
            combined_text += f"\nCould not read {filename}\n"

    if combined_text.strip() == "":
        return jsonify({"response": "No supported files found."})

    # 🔥 SEND TO OLLAMA AI
    try:
        payload = {
            "model": "tinyllama",
            "prompt": f"Explain the following file content in simple English:\n{combined_text}",
            "stream": False
        }

        response = requests.post("http://127.0.0.1:11434/api/generate", json=payload)
        result = response.json()

        ai_reply = result.get("response", "AI could not analyze.")

        return jsonify({"response": ai_reply})

    except Exception as e:
        return jsonify({"response": f"AI analysis error: {str(e)}"})
    

#================  Run App   ==========================#
if __name__ == "__main__":
    print("Assistant Running...")
    app.run(debug=True)