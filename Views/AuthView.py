from pathlib import Path
from random import shuffle
from tkinter import Tk, Label, PhotoImage, BOTH
from tkinter import ttk
from Controllers.UserController import UserController

class AuthView(Tk):
    def __init__(self):
        super().__init__()
        self.title('Авторизация')
        self.geometry('800x800')
        self.correct_order = [1, 2, 3, 4]
        self.puzzle_order = []
        self.puzzle_cells = []
        self.puzzle_images = {}
        self.captcha_passed = False
        self.selected_piece = None
        self._build()
        self.refresh_captcha()

    def _build(self):
        self.frame_fields = ttk.Frame(self)
        self.frame_fields.pack(fill=BOTH, expand=True, padx=10, pady=10)
        ttk.Label(self.frame_fields, text='Логин').pack(anchor='center', pady=(15, 5))
        self.login_entry = ttk.Entry(self.frame_fields, width=30)
        self.login_entry.pack(anchor='center')
        ttk.Label(self.frame_fields, text='Пароль').pack(anchor='center')
        self.password_entry = ttk.Entry(self.frame_fields, width=30, show='*')
        self.password_entry.pack(anchor='center')
        ttk.Label(self.frame_fields, text='Соберите пазл').pack(anchor='center', pady=15)
        self.captcha_frame = ttk.Frame(self.frame_fields)
        self.captcha_frame.pack(anchor='center', pady=5)
        self._load_puzzle_images()
        self._build_puzzle_cells()
        self.captcha_status = ttk.Label(self.frame_fields, text='')
        self.captcha_status.pack(anchor='center', pady=5)
        ttk.Button(self.frame_fields, text='Обновить капчу', command=self.refresh_captcha).pack(anchor='center', pady=5)
        ttk.Button(self.frame_fields, text='Войти', command=self.login).pack(anchor='center', pady=10)
        self.login_message = ttk.Label(self.frame_fields, text='')
        self.login_message.pack(anchor='center', pady=10)

    def _load_puzzle_images(self):
        assets_dir = Path(__file__).resolve().parents[1] / 'assets' / 'captcha'
        for image_id in self.correct_order:
            self.puzzle_images[image_id] = PhotoImage(file=str(assets_dir / f'{image_id}.png')).subsample(4, 4)

    def _build_puzzle_cells(self):
        for position in range(4):
            cell = Label(self.captcha_frame, borderwidth=2, relief='ridge', cursor='hand2', bg='white')
            cell.grid(row=position // 2, column=position % 2, padx=8, pady=8)
            cell.bind('<Button-1>', lambda event, index=position: self.select_piece(index))
            self.puzzle_cells.append(cell)

    def refresh_captcha(self):
        self.captcha_passed = False
        self.selected_piece = None
        self.puzzle_order = self.correct_order.copy()
        while self.puzzle_order == self.correct_order:
            shuffle(self.puzzle_order)
        self.captcha_status['text'] = 'Кликни на две части'
        self._draw_puzzle()

    def _draw_puzzle(self):
        for position, image_id in enumerate(self.puzzle_order):
            self.puzzle_cells[position].configure(image=self.puzzle_images[image_id], relief='ridge', bg='white')

    def select_piece(self, position):
        if self.captcha_passed:
            return
        if self.selected_piece is None:
            self.selected_piece = position
            self.puzzle_cells[position].configure(relief='solid', bg='#d7ecff')
            self.captcha_status['text'] = 'Теперь вторую'
            return
        first, second = self.selected_piece, position
        self.puzzle_order[first], self.puzzle_order[second] = self.puzzle_order[second], self.puzzle_order[first]
        self.selected_piece = None
        self._draw_puzzle()
        if self.puzzle_order == self.correct_order:
            self.captcha_passed = True
            self.captcha_status['text'] = 'Капча пройдена'

    def login(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get()
        if not login or not password:
            self.login_message['text'] = 'Заполните поля'
            return
        if not self.captcha_passed:
            result = UserController.fail_auth_attempt(login, 'сначала пройди капчу')
            self.login_message['text'] = result['message']
            self.refresh_captcha()
            return
        result = UserController.auth(login, password)
        self.login_message['text'] = result['message']
        if result['success']:
            from Views.AdminView import AdminView
            from Views.Module7View import Module7View
            (AdminView() if result['user'].role == 'admin' else Module7View())
            self.destroy()

if __name__ == '__main__':
    AuthView().mainloop()
