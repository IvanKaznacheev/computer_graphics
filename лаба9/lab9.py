import math
import tkinter as tk
from tkinter import messagebox


LEFT, RIGHT, TOP, BOTTOM = 1, 2, 4, 8


def point_code(x, y, window):
    left, top, right, bottom = window
    code = 0
    if x < left:
        code |= LEFT
    if x > right:
        code |= RIGHT
    if y < top:
        code |= TOP
    if y > bottom:
        code |= BOTTOM
    return code


def cohen_sutherland(segment, window):
    x1, y1, x2, y2 = segment
    left, top, right, bottom = window
    while True:
        a = point_code(x1, y1, window)
        b = point_code(x2, y2, window)
        if not (a | b):
            return x1, y1, x2, y2
        if a & b:
            return None

        outside = a or b
        if outside & (TOP | BOTTOM):
            y = top if outside & TOP else bottom
            x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
        else:
            x = left if outside & LEFT else right
            y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
        if a:
            x1, y1 = x, y
        else:
            x2, y2 = x, y


def midpoint_clip(segment, window, tolerance=0.01):
    def split(x1, y1, x2, y2):
        a = point_code(x1, y1, window)
        b = point_code(x2, y2, window)
        if not (a | b):
            return (x1, y1), (x2, y2)
        if a & b:
            return None
        if max(abs(x2 - x1), abs(y2 - y1)) <= tolerance:
            # Уточняем остаток пересечением с границей. Это сохраняет
            # даже касание угла, которое могло не попасть в среднюю точку.
            clipped = cohen_sutherland((x1, y1, x2, y2), window)
            if clipped:
                return clipped[:2], clipped[2:]
            return None
        x, y = (x1 + x2) / 2, (y1 + y2) / 2
        first = split(x1, y1, x, y)
        second = split(x, y, x2, y2)
        if first and second:
            return first[0], second[1]
        return first or second

    visible = split(*segment)
    if visible:
        return visible[0] + visible[1]
    return None


def numbers(text):
    values = tuple(map(float, text.split()))
    if len(values) != 4 or any(not math.isfinite(x) or abs(x) > 1e6 for x in values):
        raise ValueError("Введите четыре числа через пробел (по модулю до 1 000 000).")
    return values


def main():
    root = tk.Tk()
    root.title("Лабораторная № 9. Отсечение отрезков")
    toolbar = tk.Frame(root)
    toolbar.pack(pady=8, padx=8)
    tk.Label(toolbar, text="Окно: X, Y, ширина, высота").pack(side="left", padx=5)
    field = tk.Entry(toolbar, width=24)
    field.insert(0, "100 80 240 180")
    field.pack(side="left", padx=5)
    area = tk.Frame(root)
    area.pack(fill="both", expand=True, padx=8, pady=8)
    controls = tk.Frame(area)
    controls.pack(side="left", fill="y", padx=(0, 8))
    tk.Label(controls, text="Один отрезок на строку\nx1 y1 x2 y2").pack()
    lines = tk.Text(controls, width=26, height=14)
    lines.pack()
    lines.insert("1.0", "30 40 400 290\n20 150 420 150\n160 90 300 230\n50 300 410 55\n50 40 390 40\n245 20 245 310")
    drawings = tk.Frame(area)
    drawings.pack(side="left", fill="both", expand=True)
    methods = (("Сазерленд — Коэн", cohen_sutherland), ("Разбиение средней точкой", midpoint_clip))
    canvases = []
    for column, (title, _) in enumerate(methods):
        tk.Label(drawings, text=title).grid(row=0, column=column)
        canvas = tk.Canvas(drawings, bg="white", width=300, height=330)
        canvas.grid(row=1, column=column, sticky="nsew", padx=3)
        drawings.columnconfigure(column, weight=1)
        canvases.append(canvas)
    drawings.rowconfigure(1, weight=1)
    data = None

    def draw(_event=None):
        if data is None:
            return
        window, segments = data
        left, top, right, bottom = window
        xs = [left, right] + [x for x1, _, x2, _ in segments for x in (x1, x2)]
        ys = [top, bottom] + [y for _, y1, _, y2 in segments for y in (y1, y2)]
        for canvas, (_, method) in zip(canvases, methods):
            canvas.delete("all")
            scale = min(max(1, canvas.winfo_width() - 34) / (max(xs) - min(xs)),
                        max(1, canvas.winfo_height() - 34) / (max(ys) - min(ys)))

            def screen(x, y):
                return (canvas.winfo_width() / 2 + (x - (min(xs) + max(xs)) / 2) * scale,
                        canvas.winfo_height() / 2 + (y - (min(ys) + max(ys)) / 2) * scale)

            canvas.create_rectangle(*screen(left, top), *screen(right, bottom), fill="#edf6ff")
            for x1, y1, x2, y2 in segments:
                canvas.create_line(*screen(x1, y1), *screen(x2, y2), fill="#a2aab5", dash=(4, 3))
            for segment in segments:
                visible = method(segment, window)
                if visible:
                    x1, y1, x2, y2 = visible
                    x, y = screen(x1, y1)
                    end = screen(x2, y2)
                    if math.dist((x, y), end) < 1:
                        canvas.create_oval(x-2, y-2, x+2, y+2, fill="#1769b3", outline="")
                    else:
                        canvas.create_line(x, y, *end, fill="#1769b3", width=3)

    def update():
        nonlocal data
        try:
            x, y, width, height = numbers(field.get())
            if width <= 0 or height <= 0 or x + width <= x or y + height <= y:
                raise ValueError("Ширина и высота окна должны быть положительными.")
            segments = []
            for number, line in enumerate(lines.get("1.0", "end").splitlines(), 1):
                if line.strip():
                    try:
                        segments.append(numbers(line))
                    except ValueError as error:
                        raise ValueError(f"Строка {number}. {error}") from error
        except ValueError as error:
            messagebox.showerror("Ошибка ввода", str(error))
            return
        data = (x, y, x + width, y + height), segments
        draw()

    tk.Button(toolbar, text="Отсечь", command=update).pack(side="left", padx=5)
    tk.Label(controls, text="Серый пунктир — исходные\nСиний — видимые части").pack(pady=8)
    for canvas in canvases:
        canvas.bind("<Configure>", draw)
    root.after_idle(update)
    root.mainloop()


if __name__ == "__main__":
    main()
