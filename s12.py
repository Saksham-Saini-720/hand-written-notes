import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageFont, ImageTk
import os
import random
from fpdf import FPDF

# Function to toggle dark mode
def toggle_mode():
    global dark_mode
    dark_mode = not dark_mode
    if dark_mode:
        root.configure(bg="#2c3e50")
        frame.configure(bg="#34495e")
        text_label.configure(background="#34495e", foreground="white")
        text_entry.configure(bg="#1c2833", fg="white")
        preview_label.configure(bg="#1c2833")
    else:
        root.configure(bg="#f4d03f")
        frame.configure(bg="#f4d03f")
        text_label.configure(background="#f4d03f", foreground="black")
        text_entry.configure(bg="#f9e79f", fg="#6c3483")
        preview_label.configure(bg="#f9e79f")

# Function to select a font file
def select_font():
    font_file = filedialog.askopenfilename(filetypes=[("Font Files", "*.ttf;*.otf")])
    if font_file:
        font_path_var.set(font_file)

# Function to update the preview image
def update_preview(img):
    img.thumbnail((300, 300))
    img_tk = ImageTk.PhotoImage(img)
    preview_label.config(image=img_tk)
    preview_label.image = img_tk

# Function to generate handwritten-style image
def generate_handwritten():
    global generated_image
    text = text_entry.get("1.0", tk.END).strip()
    font_path = font_path_var.get()
    bg_color = bg_color_var.get() or "white"
    text_color = text_color_var.get()
    img_width, img_height = int(width_var.get()), int(height_var.get())
    alignment = alignment_var.get()
    line_spacing = int(line_spacing_var.get())
    font_size = int(font_size_var.get())
    handwriting_effect = handwriting_var.get()

    if not text:
        messagebox.showerror("Error", "Please enter some text!")
        return

    if not os.path.exists(font_path):
        messagebox.showerror("Error", "Font file not found! Please select a valid font.")
        return

    img = Image.new("RGB", (img_width, img_height), bg_color)
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(font_path, font_size)
    except OSError:
        messagebox.showerror("Error", "Cannot open font resource!")
        return

    y = 50
    for line in text.split("\n"):
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width, text_height = bbox[2] - bbox[0], bbox[3] - bbox[1]

        if alignment == "Center":
            x = (img_width - text_width) // 2
        elif alignment == "Right":
            x = img_width - text_width - 50
        else:
            x = 50

        if handwriting_effect:
            x += random.randint(-5, 5)
            y += random.randint(-3, 3)

        draw.text((x, y), line, fill=text_color, font=font)
        y += text_height + line_spacing

    generated_image = img
    update_preview(img)
    messagebox.showinfo("Success", "Handwritten note generated successfully!")

# Functions to save in different formats
def save_image(format):
    global generated_image
    if generated_image is None:
        messagebox.showerror("Error", "No handwritten note generated yet!")
        return

    file_path = filedialog.asksaveasfilename(defaultextension=f".{format.lower()}", filetypes=[(f"{format.upper()} Files", f"*.{format.lower()}")])
    if not file_path:
        return

    if format == "PDF":
        temp_img_path = "temp_handwritten.png"
        generated_image.save(temp_img_path)

        pdf = FPDF()
        pdf.add_page()
        pdf.image(temp_img_path, x=10, y=10, w=150)
        pdf.output(file_path)
        os.remove(temp_img_path)
    else:
        generated_image.save(file_path)

    messagebox.showinfo("Success", f"Handwritten note saved as {file_path}")

# UI Setup
root = tk.Tk()
root.title("Handwritten Note Generator")
root.geometry("900x900")
root.configure(bg="#f4d03f")

dark_mode = False  # Track dark mode state
frame = tk.Frame(root, padx=20, pady=20, bg="#f4d03f")
frame.pack()

# Define variables
font_path_var = tk.StringVar(value="Arial.ttf")
bg_color_var = tk.StringVar(value="white")
text_color_var = tk.StringVar(value="black")
width_var = tk.StringVar(value="800")
height_var = tk.StringVar(value="600")
alignment_var = tk.StringVar(value="Left")
line_spacing_var = tk.StringVar(value="10")
font_size_var = tk.StringVar(value="40")
handwriting_var = tk.BooleanVar(value=False)

generated_image = None  # Store the generated image

# Text input field
text_label = ttk.Label(frame, text="Enter your text:", background="#f4d03f", font=("Arial", 12, "bold"))
text_label.grid(row=0, column=0, sticky="w")
text_entry = tk.Text(frame, height=5, width=50, bg="#f9e79f", fg="#6c3483", font=("Arial", 10))
text_entry.grid(row=1, column=0, columnspan=2)

# Font selection
ttk.Label(frame, text="Font:").grid(row=2, column=0)
ttk.Button(frame, text="Select Font", command=select_font).grid(row=2, column=1)

# Alignment selection
ttk.Label(frame, text="Text Alignment:").grid(row=3, column=0)
ttk.Combobox(frame, textvariable=alignment_var, values=["Left", "Center", "Right"], state="readonly").grid(row=3, column=1)

# Line spacing input
ttk.Label(frame, text="Line Spacing:").grid(row=4, column=0)
ttk.Entry(frame, textvariable=line_spacing_var, width=5).grid(row=4, column=1)

# Font size input
ttk.Label(frame, text="Font Size:").grid(row=5, column=0)
ttk.Entry(frame, textvariable=font_size_var, width=5).grid(row=5, column=1)

# Image width input
ttk.Label(frame, text="Image Width:").grid(row=6, column=0)
ttk.Entry(frame, textvariable=width_var, width=5).grid(row=6, column=1)

# Image height input
ttk.Label(frame, text="Image Height:").grid(row=7, column=0)
ttk.Entry(frame, textvariable=height_var, width=5).grid(row=7, column=1)

# Generate button
generate_button = ttk.Button(frame, text="Generate", command=generate_handwritten, style="TButton")
generate_button.grid(row=8, column=0, columnspan=2)

# Save buttons
save_png_button = ttk.Button(frame, text="Save as PNG", command=lambda: save_image("PNG"), style="TButton")
save_png_button.grid(row=9, column=0)

save_jpg_button = ttk.Button(frame, text="Save as JPG", command=lambda: save_image("JPG"), style="TButton")
save_jpg_button.grid(row=9, column=1)

save_pdf_button = ttk.Button(frame, text="Save as PDF", command=lambda: save_image("PDF"), style="TButton")
save_pdf_button.grid(row=10, column=0, columnspan=2)

# Toggle dark mode button
dark_mode_button = ttk.Button(frame, text="Toggle Dark Mode", command=toggle_mode)
dark_mode_button.grid(row=11, column=0, columnspan=2)

# Preview label
preview_label = tk.Label(frame, width=40, height=10, bg="#f9e79f", relief="sunken", bd=3)
preview_label.grid(row=12, column=0, columnspan=2)

root.mainloop()
