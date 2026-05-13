import tkinter as tk
from tkinter import scrolledtext
import math, time, threading, os
import speech_recognition as sr
import webbrowser, datetime, wikipedia, pywhatkit
from openai import OpenAI
from gtts import gTTS
from playsound import playsound

# ================= CONFIG =================
API_KEY = "add your API key"   # 🔴 PUT NEW KEY
BASE_URL = "https://openrouter.ai/api/v1"

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
ASSISTANT_NAME = "JARVIS"

# ================= WINDOW =================
root = tk.Tk()
root.title("JARVIS GLASS UI")
root.a0ttributes("-fullscreen", True)
root.configure(bg="#0a0f1f")

WIDTH = root.winfo_screenwidth()
HEIGHT = root.winfo_screenheight()

canvas = tk.Canvas(root, bg="#0a0f1f", highlightthickness=0)
canvas.pack(fill="both", expand=True)

center_x, center_y = WIDTH//2, HEIGHT//2 - 50
angle = 0

# ================= GLASS PANEL =================
def glass_panel(x1, y1, x2, y2):
    canvas.create_rectangle(
        x1, y1, x2, y2,
        fill="#1a1f3c",
        outline="#00ffff",
        width=1,
        stipple="gray25"
    )

# ================= RADAR =================
def draw_radar():
    global angle
    canvas.delete("radar")

    for r in range(60, 220, 40):
        canvas.create_oval(center_x-r, center_y-r,
                           center_x+r, center_y+r,
                           outline="#00ffff",
                           width=2,
                           tags="radar")

    for i in range(0, 360, 25):
        a = math.radians(i + angle)
        x = center_x + 200 * math.cos(a)
        y = center_y + 200 * math.sin(a)

        canvas.create_line(center_x, center_y, x, y,
                           fill="#00ffff",
                           width=1,
                           tags="radar")

    canvas.create_text(center_x, center_y,
                       text="JARVIS",
                       fill="cyan",
                       font=("Arial", 18, "bold"),
                       tags="radar")

    angle += 1.5
    root.after(40, draw_radar)

# ================= PANELS =================
def draw_panels():
    glass_panel(40, 120, 260, HEIGHT-120)
    canvas.create_text(150, 140, text="SYSTEM",
                       fill="cyan", font=("Arial", 12))

    glass_panel(WIDTH-260, 120, WIDTH-40, HEIGHT-120)
    canvas.create_text(WIDTH-150, 140, text="AI DATA",
                       fill="cyan", font=("Arial", 12))

# ================= OUTPUT =================
output_box = scrolledtext.ScrolledText(
    root,
    wrap=tk.WORD,
    font=("Consolas", 11),
    bg="#0a0f1f",
    fg="#00ffcc",
    insertbackground="white",
    bd=0
)

output_box.place(x=300, y=HEIGHT-260, width=WIDTH-600, height=200)

def update_output(text):
    output_box.insert(tk.END, text + "\n")
    output_box.see(tk.END)

# ================= SPEAK =================
def speak(text):
    def run():
        try:
            clean = str(text).replace("\n", " ")
            update_output(f"{ASSISTANT_NAME}: {clean}")

            tts = gTTS(text=clean[:300], lang='en')
            tts.save("voice.mp3")
            playsound("voice.mp3")
            os.remove("voice.mp3")

        except Exception as e:
            print("Speech Error:", e)

    threading.Thread(target=run).start()

# ================= VOICE =================
def take_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        update_output("🎤 Listening...")
        audio = r.listen(source)

    try:
        cmd = r.recognize_google(audio).lower()
        update_output(f"You: {cmd}")
        return cmd
    except:
        speak("Say that again")
        return ""

# ================= AI =================
def ask_ai(question):
    try:
        response = client.chat.completions.create(
            model="openai/gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are Jarvis AI"},
                {"role": "user", "content": question}
            ],
            max_tokens=200
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        print("AI ERROR:", e)
        return "AI not connected"

# ================= COMMAND =================
def open_apps(command):
    if "youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "google" in command:
        speak("Opening Google")
        webbrowser.open("https://google.com")

def process_command(cmd):
    if not cmd:
        return

    if "time" in cmd:
        speak(datetime.datetime.now().strftime('%I:%M %p'))

    elif "open" in cmd:
        open_apps(cmd)

    elif "play" in cmd:
        pywhatkit.playonyt(cmd.replace("play", ""))

    elif "search" in cmd:
        webbrowser.open(f"https://www.google.com/search?q={cmd}")

    elif "who is" in cmd or "what is" in cmd:
        try:
            info = wikipedia.summary(cmd, 2)
            speak(info)
        except:
            speak(ask_ai(cmd))

    else:
        speak("Thinking...")
        speak(ask_ai(cmd))

# ================= BUTTON =================
def start():
    def run():
        cmd = take_command()
        process_command(cmd)

    threading.Thread(target=run).start()

btn = tk.Button(root,
                text="ACTIVATE",
                command=start,
                bg="#00ffff",
                fg="black",
                font=("Arial", 14, "bold"),
                bd=0)

btn.place(x=WIDTH//2 - 60, y=HEIGHT-50)

# ================= EXIT =================
def exit_fullscreen(event):
    root.destroy()

root.bind("<Escape>", exit_fullscreen)

# ================= START =================
draw_panels()
draw_radar()

update_output("JARVIS GLASS SYSTEM READY")
speak("Jarvis glass interface activated")

root.mainloop()