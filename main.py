import threading
from socket import *
from customtkinter import *
from tkinter import filedialog, colorchooser
from PIL import Image, ImageTk

# Початкова тема
set_appearance_mode("dark")
set_default_color_theme("blue")


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('500x400')
        self.title('Чат')

        self.label = None
        self.entry_username = None
        self.save_button = None
        self.theme_button = None
        self.bg_button = None
        self.color_button = None

        self.current_theme = "dark"
        self.username = 'Artem'

        # --- Фон ---
        self.bg_image = None
        self.bg_label = None
        self.default_bg_color = self.cget("fg_color")

        # --- Сітка ---
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        # --- Меню ---
        self.menu_frame = CTkFrame(self, width=30)
        self.menu_frame.grid(row=0, column=0, rowspan=2, sticky='nsw')
        self.menu_frame.pack_propagate(False)

        self.is_show_menu = False
        self.speed_animate_menu = -5

        self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
        self.btn.place(x=0, y=0)

        # --- Основна частина ---
        self.chat_field = CTkTextbox(self, font=('Arial', 14), state='disable', corner_radius=0)
        self.chat_field.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)

        self.entry_frame = CTkFrame(self, fg_color="transparent")
        self.entry_frame.grid(row=1, column=1, sticky='sew', padx=5, pady=(0, 5))
        self.entry_frame.grid_columnconfigure(0, weight=1)
        self.entry_frame.grid_columnconfigure(1, weight=0)

        self.send_button = CTkButton(self.entry_frame, text='Надіслати', width=80, height=40,
                                     command=self.send_message)
        self.send_button.grid(row=0, column=1, sticky='e')

        self.message_entry = CTkEntry(self.entry_frame, placeholder_text='Введіть повідомлення:', height=40)
        self.message_entry.grid(row=0, column=0, sticky='ew', padx=(0, 5))
        self.message_entry.bind("<Return>", self.send_message_event)

        # --- Підключення до сервера ---
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('localhost', 8080))
            hello = f"SYSTEM@{self.username}@приєднався(лась) до чату!\n"
            self.sock.send(hello.encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"[SYSTEM] Не вдалося підключитися до сервера: {e}")
            self.sock = None

    # ================= MENU ===================
    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.speed_animate_menu *= -1
            self.btn.configure(text='▶️')
            self.show_menu()
        else:
            self.is_show_menu = True
            self.speed_animate_menu *= -1
            self.btn.configure(text='◀️')
            self.show_menu()
            self.create_menu_widgets()

    def create_menu_widgets(self):
        for widget in self.menu_frame.winfo_children():
            widget.destroy()

        self.label = CTkLabel(self.menu_frame, text="Ваше ім'я:")
        self.label.pack(pady=(40, 5))

        self.entry_username = CTkEntry(self.menu_frame)
        self.entry_username.pack(pady=5, padx=10)
        self.entry_username.insert(0, self.username)

        self.save_button = CTkButton(self.menu_frame, text="Зберегти ім’я", command=self.change_username)
        self.save_button.pack(pady=10)

        self.theme_button = CTkButton(self.menu_frame, text="Змінити тему", command=self.toggle_theme)
        self.theme_button.pack(pady=10)

        self.bg_button = CTkButton(self.menu_frame, text="Фон-картинка", command=self.change_background)
        self.bg_button.pack(pady=10)

        self.color_button = CTkButton(self.menu_frame, text="Фон-колір (RGB)", command=self.change_bg_color)
        self.color_button.pack(pady=10)

    def show_menu(self):
        new_width = self.menu_frame.winfo_width() + self.speed_animate_menu
        self.menu_frame.configure(width=new_width)

        if self.is_show_menu and new_width < 200:
            self.after(10, self.show_menu)
        elif not self.is_show_menu and new_width > 30:
            self.after(10, self.show_menu)
        elif not self.is_show_menu and new_width <= 30:
            self.menu_frame.configure(width=30)
            for widget in self.menu_frame.winfo_children():
                widget.destroy()
        elif self.is_show_menu and new_width >= 200:
            self.menu_frame.configure(width=200)

    # ================= USERNAME ===================
    def change_username(self):
        new_name = self.entry_username.get().strip()
        if new_name and new_name != self.username:
            old_name = self.username
            self.username = new_name
            self.add_message(f"[SYSTEM] Ви змінили ім’я на: {self.username}")
            msg = f"SYSTEM@{old_name}@змінив(ла) ім’я на: {self.username}\n"
            self.send_data_to_server(msg)

    # ================= THEME ===================
    def toggle_theme(self):
        if self.current_theme == "dark":
            set_appearance_mode("light")
            self.current_theme = "light"
            self.theme_button.configure(text="Темна тема")
        else:
            set_appearance_mode("dark")
            self.current_theme = "dark"
            self.theme_button.configure(text="Світла тема")

    # ================= BACKGROUND ===================
    def change_background(self):
        file_path = filedialog.askopenfilename(
            title="Виберіть зображення для фону",
            filetypes=[("Зображення", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if file_path:
            try:
                img = Image.open(file_path)
                img = img.resize((self.winfo_width(), self.winfo_height()), Image.LANCZOS)
                self.bg_image = ImageTk.PhotoImage(img)

                if self.bg_label:
                    self.bg_label.destroy()

                self.bg_label = CTkLabel(self, text="", image=self.bg_image)
                self.bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)

                self.menu_frame.lift()
                self.chat_field.lift()
                self.entry_frame.lift()
                self.btn.lift()

                self.add_message("[SYSTEM] Фон змінено (зображення).")
            except Exception as e:
                self.add_message(f"[SYSTEM] Помилка при завантаженні зображення: {e}")

    def change_bg_color(self):
        color = colorchooser.askcolor(title="Оберіть колір фону")
        if color and color[1]:
            hex_color = color[1]
            self.configure(fg_color=hex_color)
            self.chat_field.configure(fg_color="transparent")
            self.add_message(f"[SYSTEM] Фон змінено на колір {hex_color}.")

    # ================= CHAT ===================
    def send_message_event(self, event):
        self.send_message()

    def add_message(self, text):
        def _add():
            self.chat_field.configure(state='normal')
            self.chat_field.insert(END, text + '\n')
            self.chat_field.configure(state='disable')
            self.chat_field.yview(END)
        self.after(0, _add)

    def send_message(self):
        message = self.message_entry.get().strip()
        if message:
            self.add_message(f"{self.username}: {message}")
            data = f"TEXT@{self.username}@{message}\n"
            self.send_data_to_server(data)
            self.message_entry.delete(0, END)

    def send_data_to_server(self, data):
        try:
            if self.sock:
                self.sock.sendall(data.encode('utf-8'))
        except Exception as e:
            self.add_message(f"[SYSTEM] Помилка надсилання: {e}")

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    self.add_message("[SYSTEM] Сервер закрив з'єднання.")
                    break
                buffer += chunk.decode('utf-8')
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except Exception as e:
                self.add_message(f"[SYSTEM] Втрачено з'єднання: {e}")
                break
        self.sock.close()

    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 2)
        msg_type = parts[0]
        if msg_type == "TEXT" and len(parts) >= 3:
            author, message = parts[1], parts[2]
            if author != self.username:
                self.add_message(f"{author}: {message}")
        elif msg_type == "SYSTEM" and len(parts) >= 3:
            author, message = parts[1], parts[2]
            if author != self.username:
                self.add_message(f"[SYSTEM] {author} {message}")
        else:
            self.add_message(line)


# ================= RUN ===================
if __name__ == "__main__":
    win = MainWindow()
    win.mainloop()
