import os
from pathlib import Path
import subprocess
import sys


def install_pillow():
    """Устанавливает Pillow в обычный Python, если программа запущена из MSYS2."""
    python_list = [sys.executable]
    local_app_data = os.environ.get("LOCALAPPDATA")

    if local_app_data:
        python_folder = Path(local_app_data) / "Programs" / "Python"
        for python_file in python_folder.glob("Python*/python.exe"):
            if str(python_file) != sys.executable:
                python_list.append(str(python_file))

    for python in python_list:
        try:
            subprocess.check_call(
                [python, "-m", "ensurepip", "--upgrade"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            subprocess.check_call([python, "-m", "pip", "install", "Pillow"])
            return python
        except subprocess.CalledProcessError:
            pass

    return None


try:
    from PIL import Image, ImageTk
except ModuleNotFoundError:
    print("Библиотека Pillow не найдена. Устанавливаю...")
    python = install_pillow()

    if python is None:
        print("Не удалось установить Pillow. Проверьте подключение к интернету.")
        sys.exit()

    if python != sys.executable:
        os.execv(python, [python] + sys.argv)

    from PIL import Image, ImageTk


from tkinter import Tk, Button, Frame, Label
from tkinter.filedialog import askopenfilename, asksaveasfilename


image = None
photo = None


def show_image():
    global photo

    # Уменьшаем только копию, чтобы исходное изображение не портилось.
    preview = image.copy()
    preview.thumbnail((800, 500))
    photo = ImageTk.PhotoImage(preview)
    picture.config(image=photo)


def open_image():
    global image

    filename = askopenfilename(
        filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp")]
    )
    if filename:
        image = Image.open(filename).convert("RGB")
        show_image()


def process_image():
    if image is None:
        return

    width, height = image.size

    # Вариант 8
    image.putpixel((0, 0), (0, 127, 255))                    # верхний левый угол
    image.putpixel((width - 1, 0), (127, 0, 255))            # верхний правый угол
    image.putpixel((width // 2, height // 2), (127, 255, 0)) # центр

    show_image()


def save_image():
    if image is None:
        return

    filename = asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("BMP", "*.bmp")],
    )
    if filename:
        image.save(filename)


window = Tk()
window.title("Лабораторная работа № 1. Вариант 8")
window.geometry("850x600")

buttons = Frame(window)
buttons.pack()
Button(buttons, text="Открыть", command=open_image).pack(side="left", padx=10, pady=10)
Button(buttons, text="Обработать", command=process_image).pack(side="left", padx=10, pady=10)
Button(buttons, text="Сохранить", command=save_image).pack(side="left", padx=10, pady=10)

picture = Label(window)
picture.pack(pady=20)

window.mainloop()
