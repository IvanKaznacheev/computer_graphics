from math import hypot
from tkinter import Tk, Label, Entry, Button, Frame
from tkinter.filedialog import asksaveasfilename
from tkinter.messagebox import showerror

from PIL import Image, ImageDraw, ImageTk


WIDTH = 360
HEIGHT = 280


def dda(image, x1, y1, x2, y2, color):
    """Алгоритм ЦДА."""
    steps = int(max(abs(x2 - x1), abs(y2 - y1)))
    if steps == 0:
        image.putpixel((round(x1), round(y1)), color)
        return

    dx = (x2 - x1) / steps
    dy = (y2 - y1) / steps
    x, y = x1, y1
    for _ in range(steps + 1):
        image.putpixel((round(x), round(y)), color)
        x += dx
        y += dy


def bresenham_float(image, x1, y1, x2, y2, color):
    """Вещественный алгоритм Брезенхема."""
    dx = x2 - x1
    dy = y2 - y1
    sx = 1 if dx >= 0 else -1
    sy = 1 if dy >= 0 else -1
    dx = abs(dx)
    dy = abs(dy)

    steep = dy > dx
    if steep:
        dx, dy = dy, dx

    error = dy / dx - 0.5 if dx else 0
    x, y = x1, y1

    for _ in range(int(dx) + 1):
        image.putpixel((round(x), round(y)), color)
        if error >= 0:
            if steep:
                x += sx
            else:
                y += sy
            error -= 1
        if steep:
            y += sy
        else:
            x += sx
        error += dy / dx if dx else 0


def bresenham_int(image, x1, y1, x2, y2, color):
    """Целочисленный алгоритм Брезенхема."""
    x1, y1, x2, y2 = map(round, (x1, y1, x2, y2))
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    error = dx - dy

    while True:
        image.putpixel((x1, y1), color)
        if x1 == x2 and y1 == y2:
            break
        error2 = 2 * error
        if error2 > -dy:
            error -= dy
            x1 += sx
        if error2 < dx:
            error += dx
            y1 += sy


def trapezoid_points(ax, ay, bx, by, cx, cy, middle):
    """Возвращает вершины A, B, C, D трапеции.

    A и B - нижнее основание, C - левая вершина верхнего основания.
    D вычисляется по длине средней линии.
    """
    base = hypot(bx - ax, by - ay)
    if base == 0:
        raise ValueError("Точки A и B не должны совпадать.")

    top_base = 2 * middle - base
    if top_base <= 0:
        raise ValueError("Средняя линия должна быть больше половины нижнего основания.")

    ux = (bx - ax) / base
    uy = (by - ay) / base
    dx = cx + ux * top_base
    dy = cy + uy * top_base
    return [(ax, ay), (bx, by), (dx, dy), (cx, cy)]


def draw_trapezoid(method, points):
    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    color = (20, 80, 200)
    draw = ImageDraw.Draw(image)

    for start, end in zip(points, points[1:] + points[:1]):
        x1, y1 = start
        x2, y2 = end
        if method == "ЦДА":
            dda(image, x1, y1, x2, y2, color)
        elif method == "Брезенхем (вещественный)":
            bresenham_float(image, x1, y1, x2, y2, color)
        elif method == "Брезенхем (целочисленный)":
            bresenham_int(image, x1, y1, x2, y2, color)
        else:
            draw.line((x1, y1, x2, y2), fill=color, width=1)

    for x, y in points:
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(220, 40, 40))

    return image


def build():
    try:
        values = [float(entry.get()) for entry in entries]
        points = trapezoid_points(*values)
    except ValueError as error:
        showerror("Ошибка", str(error))
        return

    images.clear()
    for method, picture_label in pictures.items():
        image = draw_trapezoid(method, points)
        image_for_window = ImageTk.PhotoImage(image)
        picture_label.config(image=image_for_window)
        images[method] = (image, image_for_window)


def save():
    if not images:
        showerror("Ошибка", "Сначала постройте трапецию.")
        return

    result = Image.new("RGB", (WIDTH * 2, HEIGHT * 2), "white")
    for number, method in enumerate(pictures):
        x = (number % 2) * WIDTH
        y = (number // 2) * HEIGHT
        result.paste(images[method][0], (x, y))

    filename = asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")],
    )
    if filename:
        result.save(filename)


window = Tk()
window.title("Лабораторная работа № 3. Вариант 8")

input_frame = Frame(window)
input_frame.pack(pady=8)

labels = ["Ax", "Ay", "Bx", "By", "Cx", "Cy", "Средняя линия"]
defaults = [70, 220, 290, 220, 120, 70, 150]
entries = []

for column, (text, value) in enumerate(zip(labels, defaults)):
    Label(input_frame, text=text).grid(row=0, column=column, padx=3)
    entry = Entry(input_frame, width=9)
    entry.insert(0, value)
    entry.grid(row=1, column=column, padx=3)
    entries.append(entry)

Button(input_frame, text="Построить", command=build).grid(row=0, column=7, rowspan=2, padx=10)
Button(input_frame, text="Сохранить", command=save).grid(row=0, column=8, rowspan=2, padx=3)

Label(window, text="A и B - нижнее основание, C - левая вершина верхнего основания.").pack()

canvas_frame = Frame(window)
canvas_frame.pack(padx=8, pady=8)

methods = [
    "ЦДА",
    "Брезенхем (вещественный)",
    "Брезенхем (целочисленный)",
    "Встроенный метод",
]
pictures = {}
images = {}

for number, method in enumerate(methods):
    frame = Frame(canvas_frame, bd=1, relief="solid")
    frame.grid(row=number // 2, column=number % 2, padx=5, pady=5)
    Label(frame, text=method).pack()
    picture = Label(frame)
    picture.pack()
    pictures[method] = picture

build()
window.mainloop()
