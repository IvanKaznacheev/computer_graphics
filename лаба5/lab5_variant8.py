from tkinter import Tk, Label, Button, Frame
from tkinter.filedialog import askopenfilename, asksaveasfilename
from tkinter.messagebox import showerror

from PIL import Image, ImageTk


image1 = None
image2 = None
result1 = None
result2 = None
photos = [None, None, None, None]


def show_image(image, label, number):
    """Показывает увеличенную копию изображения в области 400 x 260."""
    scale = min(400 / image.width, 260 / image.height)
    width = max(1, round(image.width * scale))
    height = max(1, round(image.height * scale))
    resized = image.resize((width, height), Image.Resampling.LANCZOS)

    # Белый фон задаёт точный размер области просмотра даже для маленьких фото.
    preview = Image.new("RGB", (400, 260), "white")
    preview.paste(resized, ((400 - width) // 2, (260 - height) // 2))
    photos[number] = ImageTk.PhotoImage(preview)
    label.config(image=photos[number], text="")


def open_first():
    global image1, result1

    filename = askopenfilename(filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp")])
    if filename:
        image1 = Image.open(filename).convert("RGB")
        result1 = None
        show_image(image1, picture1, 0)
        picture2.config(image="", text="Результат обработки")


def white_balance():
    global result1

    if image1 is None:
        showerror("Ошибка", "Сначала откройте первое изображение.")
        return

    # Находим яркий цветной блик. Чисто-белые точки пропускаем:
    # для них коэффициенты всегда равны 1 и картинка не изменится.
    pixels = list(image1.getdata())
    colored_pixels = [
        pixel
        for pixel in pixels
        if max(pixel) - min(pixel) > 15 and max(pixel) < 250
    ]
    bright = max(colored_pixels or pixels, key=lambda pixel: sum(pixel))
    target = min(bright)

    # Канал с минимальным значением не меняется,
    # остальные уменьшаются до его уровня.
    factors = [target / value if value else 1 for value in bright]
    result1 = Image.new("RGB", image1.size)

    for y in range(image1.height):
        for x in range(image1.width):
            red, green, blue = image1.getpixel((x, y))
            result1.putpixel(
                (x, y),
                (
                    round(red * factors[0]),
                    round(green * factors[1]),
                    round(blue * factors[2]),
                ),
            )

    show_image(result1, picture2, 1)


def open_second():
    global image2, result2

    filename = askopenfilename(filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp")])
    if filename:
        image2 = Image.open(filename).convert("RGB")
        result2 = None
        show_image(image2, picture3, 2)
        picture4.config(image="", text="Результат наложения")


def lighten():
    global result2

    if image1 is None or image2 is None:
        showerror("Ошибка", "Откройте два изображения.")
        return

    width = min(image1.width, image2.width)
    height = min(image1.height, image2.height)
    result2 = Image.new("RGB", (width, height))

    # Осветление: в каждом канале выбирается более светлое значение.
    for y in range(height):
        for x in range(width):
            r1, g1, b1 = image1.getpixel((x, y))
            r2, g2, b2 = image2.getpixel((x, y))
            result2.putpixel((x, y), (max(r1, r2), max(g1, g2), max(b1, b2)))

    show_image(result2, picture4, 3)


def save_result(image):
    if image is None:
        showerror("Ошибка", "Сначала создайте результат.")
        return

    filename = asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")],
    )
    if filename:
        image.save(filename)


window = Tk()
window.title("Лабораторная работа № 5. Вариант 8")

buttons = Frame(window)
buttons.pack(pady=8)
Button(buttons, text="Открыть 1", command=open_first).grid(row=0, column=0, padx=4)
Button(buttons, text="Баланс белого", command=white_balance).grid(row=0, column=1, padx=4)
Button(buttons, text="Сохранить обработку", command=lambda: save_result(result1)).grid(row=0, column=2, padx=4)
Button(buttons, text="Открыть 2", command=open_second).grid(row=0, column=3, padx=4)
Button(buttons, text="Осветление", command=lighten).grid(row=0, column=4, padx=4)
Button(buttons, text="Сохранить наложение", command=lambda: save_result(result2)).grid(row=0, column=5, padx=4)

images_frame = Frame(window)
images_frame.pack(padx=8, pady=8)

Label(images_frame, text="Исходное изображение 1").grid(row=0, column=0)
Label(images_frame, text="Баланс белого по блику").grid(row=0, column=1)
Label(images_frame, text="Исходное изображение 2").grid(row=2, column=0, pady=(10, 0))
Label(images_frame, text="Наложение: Осветление").grid(row=2, column=1, pady=(10, 0))

picture1 = Label(images_frame, text="Откройте первое изображение", width=52, height=17, relief="solid")
picture2 = Label(images_frame, text="Результат обработки", width=52, height=17, relief="solid")
picture3 = Label(images_frame, text="Откройте второе изображение", width=52, height=17, relief="solid")
picture4 = Label(images_frame, text="Результат наложения", width=52, height=17, relief="solid")

picture1.grid(row=1, column=0, padx=5, pady=3)
picture2.grid(row=1, column=1, padx=5, pady=3)
picture3.grid(row=3, column=0, padx=5, pady=3)
picture4.grid(row=3, column=1, padx=5, pady=3)

window.mainloop()
