import tkinter as tk
import json
import random
import re
import sqlite3
from pathlib import Path

folder = Path(__file__).parent

with open(folder / "words.json", encoding="utf-8") as file:
    words = json.load(file)

# База даних
db = sqlite3.connect(folder / "results.db")
db.execute("CREATE TABLE IF NOT EXISTS results (score INTEGER, accuracy REAL, wpm REAL)")
db.commit()

correct = 0
incorrect = 0
time_left = 30
current_word = ""
running = False
timer_id = None


def next_word():
    global current_word
    current_word = random.choice(words)
    word_label.config(text=current_word)


def update_stats():
    total = correct + incorrect
    accuracy = correct / total * 100 if total else 0
    elapsed = 30 - time_left
    wpm = correct * 60 / elapsed if elapsed else 0

    score_label.config(text=f"Score: {correct}")
    accuracy_label.config(text=f"Accuracy: {accuracy:.0f}%")
    speed_label.config(text=f"Typing speed: {wpm:.0f} WPM")


def update_best():
    best = db.execute("SELECT MAX(score) FROM results").fetchone()[0]
    best_label.config(text=f"Best score: {best or 0} words")


def finish_game():
    global running
    running = False
    entry.config(state="disabled")
    word_label.config(text="Time is up!")

    total = correct + incorrect
    accuracy = correct / total * 100 if total else 0
    wpm = correct * 2

    db.execute("INSERT INTO results VALUES (?, ?, ?)",
               (correct, accuracy, wpm))
    db.commit()
    update_best()


def countdown():
    global time_left, timer_id
    time_left -= 1
    time_label.config(text=f"Time: {time_left} s")
    update_stats()

    if time_left > 0:
        timer_id = root.after(1000, countdown)
    else:
        timer_id = None
        finish_game()


def start_game(event=None):
    global correct, incorrect, time_left, running, timer_id

    if timer_id is not None:
        root.after_cancel(timer_id)

    correct = incorrect = 0
    time_left = 30
    running = True

    time_label.config(text="Time: 30 s")
    entry.config(state="normal")
    entry.delete(0, tk.END)
    entry.focus_set()
    update_stats()
    next_word()
    timer_id = root.after(1000, countdown)


def check_word(event=None):
    global correct, incorrect

    if not running:
        return

    typed = entry.get().strip()

    if not typed:
        return

    if re.fullmatch(r"[a-zA-Z]+", typed) and typed == current_word:
        correct += 1
    else:
        incorrect += 1

    entry.delete(0, tk.END)
    update_stats()
    next_word()


# Інтерфейс
root = tk.Tk()
root.title("Typing Challenge")
root.geometry("600x550")
root.configure(bg="#F5F3FF")
root.resizable(False, False)
root.columnconfigure((0, 1, 2), weight=1)

tk.Label(root, text="Typing Challenge", font=("Arial", 28, "bold"),
         bg="#F5F3FF", fg="#4C1D95").grid(
    row=0, column=0, columnspan=3, pady=(25, 5))

tk.Label(root, text="Train your typing speed", font=("Arial", 12),
         bg="#F5F3FF", fg="#777777").grid(
    row=1, column=0, columnspan=3, pady=(0, 20))

time_label = tk.Label(root, text="Time: 30 s", font=("Arial", 14),
                      bg="white", fg="#6D28D9", pady=15)
time_label.grid(row=2, column=0, padx=10, sticky="ew")

score_label = tk.Label(root, text="Score: 0", font=("Arial", 14),
                       bg="white", fg="#6D28D9", pady=15)
score_label.grid(row=2, column=1, padx=10, sticky="ew")

accuracy_label = tk.Label(root, text="Accuracy: 0%", font=("Arial", 14),
                          bg="white", fg="#6D28D9", pady=15)
accuracy_label.grid(row=2, column=2, padx=10, sticky="ew")

word_label = tk.Label(root, text="Ready?", font=("Arial", 30, "bold"),
                      bg="#F5F3FF", fg="#312E81")
word_label.grid(row=3, column=0, columnspan=3, pady=(30, 15))

entry = tk.Entry(root, font=("Arial", 20), justify="center",
                 state="disabled")
entry.grid(row=4, column=0, columnspan=3, padx=70, ipady=8, sticky="ew")

tk.Label(root, text="Press Enter to submit", font=("Arial", 10),
         bg="#F5F3FF", fg="#777777").grid(
    row=5, column=0, columnspan=3, pady=10)

start_button = tk.Button(root, text="Start / Restart",
                         font=("Arial", 14, "bold"),
                         bg="#7C3AED", fg="white",
                         relief="flat", padx=40, pady=8,
                         command=start_game)
start_button.grid(row=6, column=0, columnspan=3, pady=15)

best_label = tk.Label(root, font=("Arial", 12),
                      bg="#F5F3FF", fg="#4C1D95")
best_label.grid(row=7, column=0, columnspan=3)

speed_label = tk.Label(root, text="Typing speed: 0 WPM",
                       font=("Arial", 12), bg="#F5F3FF", fg="#4C1D95")
speed_label.grid(row=8, column=0, columnspan=3, pady=8)

# Події
entry.bind("<Return>", check_word)
root.bind("<Escape>", start_game)

update_best()
root.mainloop()
db.close()