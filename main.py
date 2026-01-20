import cv2
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from datetime import datetime
import sqlite3
import os

def create_database():
    conn = sqlite3.connect("image_sketch.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_name TEXT,
        output_file TEXT,
        processed_on TEXT
    )
    """)

    conn.commit()
    conn.close()

create_database()


def convert_to_sketch(image_path):
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    inverted = cv2.bitwise_not(gray)
    blur = cv2.GaussianBlur(inverted, (21, 21), 0)
    inverted_blur = cv2.bitwise_not(blur)
    sketch = cv2.divide(gray, inverted_blur, scale=256.0)
    return sketch

def save_to_database(input_file, output_file):
    conn = sqlite3.connect("image_sketch.db")
    cursor = conn.cursor()

    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO images (file_name, output_file, processed_on)
    VALUES (?, ?, ?)
    """, (input_file, output_file, time))

    conn.commit()
    conn.close()

image_path = ""

def select_image():
    global image_path
    image_path = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.jpg *.png *.jpeg")]
    )

    if image_path:
        show_image(image_path, original_label)

def show_image(path, label):
    img = Image.open(path)
    img = img.resize((250, 250))
    img = ImageTk.PhotoImage(img)
    label.config(image=img)
    label.image = img

def convert_image():
    if image_path == "":
        messagebox.showerror("Error", "Please select an image")
        return

    sketch = convert_to_sketch(image_path)

    filename = os.path.basename(image_path)
    output_path = os.path.join("sketches", "sketch_" + filename)

    cv2.imwrite(output_path, sketch)

    show_image(output_path, sketch_label)
    save_to_database(filename, "sketch_" + filename)

    messagebox.showinfo("Success", "Image converted successfully")


root = tk.Tk()
root.title("Image to Sketch Converter")
root.geometry("650x450")


btn_select = tk.Button(root, text="Select Image", command=select_image)
btn_select.pack(pady=10)

btn_convert = tk.Button(root, text="Convert to Sketch", command=convert_image)
btn_convert.pack(pady=10)

frame = tk.Frame(root)
frame.pack()

original_label = tk.Label(frame, text="Original Image")
original_label.grid(row=0, column=0, padx=10)

sketch_label = tk.Label(frame, text="Sketch Image")
sketch_label.grid(row=0, column=1, padx=10)

root.mainloop()
