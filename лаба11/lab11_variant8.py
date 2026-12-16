from itertools import combinations
from math import cos, dist, isclose, radians, sin, sqrt
from pathlib import Path
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Модуль сохранения из лабораторной № 15 находится в соседней папке.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "лаба15"))
from obj_export import save_obj


def icosahedron():
    phi = (1 + sqrt(5)) / 2
    vertices = []
    for a in (-1, 1):
        for b in (-phi, phi):
            vertices.extend(((0, a, b), (a, b, 0), (b, 0, a)))

    # При таких координатах длина каждого ребра равна 2.
    edges = {
        (a, b)
        for a, b in combinations(range(len(vertices)), 2)
        if isclose(dist(vertices[a], vertices[b]), 2)
    }
    faces = []
    for a, b, c in combinations(range(len(vertices)), 3):
        if (a, b) in edges and (a, c) in edges and (b, c) in edges:
            x, y, z = vertices[a]
            ux, uy, uz = (vertices[b][i] - vertices[a][i] for i in range(3))
            vx, vy, vz = (vertices[c][i] - vertices[a][i] for i in range(3))
            # Скалярное произведение показывает, направлена ли нормаль наружу.
            outward = x*(uy*vz - uz*vy) + y*(uz*vx - ux*vz) + z*(ux*vy - uy*vx)
            faces.append((a, b, c) if outward > 0 else (a, c, b))
    return vertices, sorted(edges), faces


def rotate(vertex, angle_x, angle_y):
    x, y, z = vertex
    ax, ay = radians(angle_x), radians(angle_y)
    y, z = y * cos(ax) - z * sin(ax), y * sin(ax) + z * cos(ax)
    x, z = x * cos(ay) + z * sin(ay), -x * sin(ay) + z * cos(ay)
    return x, y, z


def project(vertex, perspective):
    x, y, z = vertex
    if perspective:
        distance = 6
        factor = distance / (distance - z)
        return x * factor, y * factor
    return x, y


def main():
    vertices, edges, faces = icosahedron()
    root = tk.Tk()
    root.title("Лабораторная № 11. Вариант 8 — икосаэдр")
    root.minsize(540, 420)
    controls = tk.Frame(root)
    controls.pack(fill="x", padx=8, pady=6)
    canvas = tk.Canvas(root, bg="white", width=700, height=470)
    canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    tk.Label(controls, text="Проекция").grid(row=0, column=0)
    projection = ttk.Combobox(controls, state="readonly",
                              values=("Ортогональная", "Центральная"), width=18)
    projection.current(0)
    projection.grid(row=0, column=1, padx=6)
    angle_x = tk.DoubleVar(value=20)
    angle_y = tk.DoubleVar(value=32)

    def redraw(_event=None):
        canvas.delete("all")
        center_x, center_y = canvas.winfo_width() / 2, canvas.winfo_height() / 2
        scale = min(center_x, center_y) / 2.8
        points = []
        for vertex in vertices:
            turned = rotate(vertex, angle_x.get(), angle_y.get())
            x, y = project(turned, projection.current() == 1)
            points.append((center_x + scale * x, center_y - scale * y))
        for a, b in edges:
            canvas.create_line(*points[a], *points[b], width=2, fill="#235c91")
        for x, y in points:
            canvas.create_oval(x-3, y-3, x+3, y+3, fill="#b52d36", outline="")

    def export():
        path = filedialog.asksaveasfilename(defaultextension=".obj",
                                            filetypes=[("Wavefront OBJ", "*.obj")])
        if path:
            try:
                save_obj(path, vertices, faces=faces, name="Icosahedron")
            except (OSError, ValueError) as error:
                messagebox.showerror("Ошибка экспорта", str(error))
                return
            messagebox.showinfo("Лабораторная № 15", "Модель сохранена в OBJ.")

    tk.Button(controls, text="Сохранить OBJ", command=export).grid(row=0, column=2, padx=6)
    tk.Label(controls, text="12 вершин, 30 рёбер, 20 граней").grid(row=0, column=3, padx=6)
    for row, label, variable in ((1, "Поворот X", angle_x), (2, "Поворот Y", angle_y)):
        tk.Label(controls, text=label).grid(row=row, column=0)
        tk.Scale(controls, from_=-180, to=180, orient="horizontal", variable=variable,
                 command=redraw).grid(row=row, column=1, columnspan=3, sticky="ew")
    controls.columnconfigure(3, weight=1)
    projection.bind("<<ComboboxSelected>>", redraw)
    canvas.bind("<Configure>", redraw)
    root.mainloop()


if __name__ == "__main__":
    main()
