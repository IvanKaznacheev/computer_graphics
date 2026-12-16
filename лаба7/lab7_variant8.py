import tkinter as tk
from tkinter import filedialog, messagebox

from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageTk


GAUSS = (1, 2, 1, 2, 4, 2, 1, 2, 1)
LOG = (
    -1, -2, -3, -2, -1,
    -2,  0,  4,  0, -2,
    -3,  4, 16,  4, -3,
    -2,  0,  4,  0, -2,
    -1, -2, -3, -2, -1,
)


def pad_edges(channel, radius):
    width, height = channel.size
    extended = Image.new("L", (width + 2 * radius, height + 2 * radius))
    extended.paste(channel, (radius, radius))
    extended.paste(channel.crop((0, 0, 1, height)).resize((radius, height)), (0, radius))
    extended.paste(channel.crop((width - 1, 0, width, height)).resize((radius, height)),
                   (radius + width, radius))
    full_width = extended.width
    for row, y in ((radius, 0), (radius + height - 1, radius + height)):
        strip = extended.crop((0, row, full_width, row + 1))
        extended.paste(strip.resize((full_width, radius)), (0, y))
    return extended


def filter_channel(channel, high_pass):
    radius = 2 if high_pass else 1
    extended = pad_edges(channel, radius)
    if high_pass:
        # Две свёртки дают положительный и отрицательный отклики.
        # Из них берём модуль, чтобы показать границы обоих направлений.
        positive = extended.filter(ImageFilter.Kernel((5, 5), LOG, scale=4))
        negative = extended.filter(ImageFilter.Kernel((5, 5), [-x for x in LOG], scale=4))
        result = ImageChops.lighter(positive, negative)
    else:
        result = extended.filter(ImageFilter.Kernel((3, 3), GAUSS, scale=16))
    return result.crop((radius, radius, radius + channel.width, radius + channel.height))


def process(image, high_pass=False):
    hue, saturation, value = image.convert("HSV").split()
    middle = image.width // 2
    left = (0, 0, middle, image.height)
    right = (middle, 0, image.width, image.height)
    # Считаем свёртку по всему каналу и берём нужную половину.
    # Тогда у центральной линии тоже используются настоящие соседи.
    if middle:
        value.paste(filter_channel(value, high_pass).crop(left), left[:2])
    saturation.paste(filter_channel(saturation, high_pass).crop(right), right[:2])
    return Image.merge("HSV", (hue, saturation, value)).convert("RGB")


def main():
    window = tk.Tk()
    window.title("Лабораторная № 7. Вариант 8")
    original = None
    result = None
    previews = []
    toolbar = tk.Frame(window)
    toolbar.pack(pady=8)
    tk.Label(window, text="Слева фильтруется яркость V, справа — насыщенность S").pack()
    panels = tk.Frame(window)
    panels.pack(padx=8, pady=8)
    canvases = []
    for column, title in enumerate(("Исходное изображение", "Результат")):
        tk.Label(panels, text=title).grid(row=0, column=column)
        canvas = tk.Canvas(panels, width=420, height=340, bg="white")
        canvas.grid(row=1, column=column, padx=4)
        canvases.append(canvas)

    def show_images():
        previews.clear()
        for canvas, image in zip(canvases, (original, result)):
            canvas.delete("all")
            if image is not None:
                preview = ImageTk.PhotoImage(ImageOps.contain(image, (420, 340)))
                previews.append(preview)
                canvas.create_image(210, 170, image=preview)

    def open_image():
        nonlocal original, result
        path = filedialog.askopenfilename(filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            try:
                with Image.open(path) as image:
                    original = ImageOps.exif_transpose(image).convert("RGB")
            except OSError as error:
                messagebox.showerror("Ошибка открытия", str(error))
                return
            result = None
            show_images()

    def apply_filter(high_pass):
        nonlocal result
        if original is None:
            messagebox.showinfo("Фильтрация", "Сначала откройте изображение.")
            return
        result = process(original, high_pass)
        show_images()

    def save_image():
        if result is None:
            messagebox.showinfo("Сохранение", "Сначала примените фильтр.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if path:
            try:
                result.save(path)
            except OSError as error:
                messagebox.showerror("Ошибка сохранения", str(error))

    for title, action in (
        ("Открыть", open_image), ("ФНЧ: Гаусс", lambda: apply_filter(False)),
        ("ФВЧ: лапласиан гауссиана", lambda: apply_filter(True)), ("Сохранить PNG", save_image),
    ):
        tk.Button(toolbar, text=title, command=action).pack(side="left", padx=4)
    window.mainloop()


if __name__ == "__main__":
    main()
