from tkinter import BOTH, BooleanVar, StringVar, Tk
from tkinter import ttk
from Controllers.UserController import UserController

class EditUser(Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title(f'Изменение пользователя {self.user.login}')
        self.geometry('800x800')
        self.roles = ['Пользователь', 'Администратор']
        self.roles_var = StringVar(value='Администратор' if user.role == 'admin' else 'Пользователь')
        self.blocked_var = BooleanVar(value=user.blocked)
        self._build()

    def _build(self):
        frame = ttk.Frame(self)
        frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        ttk.Label(frame, text='Логин').pack(anchor='center')
        self.login_entry = ttk.Entry(frame, width=30)
        self.login_entry.pack(anchor='center')
        self.login_entry.insert(0, self.user.login)

        ttk.Label(frame, text='Новый пароль').pack(anchor='center')
        self.password_entry = ttk.Entry(frame, width=30, show='*')
        self.password_entry.pack(anchor='center')

        ttk.Label(frame, text='Роль').pack(anchor='center', pady=6)
        self.combobox = ttk.Combobox(frame, textvariable=self.roles_var, values=self.roles, state='readonly')
        self.combobox.pack(anchor='center', pady=6)

        ttk.Label(frame, text=f'Неудачных входов: {self.user.failed_attempts}').pack(anchor='center', pady=5)
        ttk.Checkbutton(frame, text='Заблокирован', variable=self.blocked_var).pack(anchor='center', pady=5)

        ttk.Button(frame, text='Сохранить', command=self.save).pack(anchor='center', pady=10)
        ttk.Button(frame, text='Вернуться', command=self.back).pack(anchor='center', pady=10)

        self.login_message = ttk.Label(frame, text='')
        self.login_message.pack(anchor='center', pady=10)

    def save(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get()
        role = 'user' if self.roles_var.get() == 'Пользователь' else 'admin'
        blocked = self.blocked_var.get()

        if not login:
            self.login_message['text'] = 'Заполните логин'
            return

        fields = {'login': login, 'role': role, 'blocked': blocked}
        if password:
            fields['password'] = password

        result = UserController.update(self.user.id, **fields)
        self.login_message['text'] = result['message']
        if result['success']:
            self.back()

    def back(self):
        from Views.AdminView import AdminView
        AdminView()
        self.destroy()

if __name__ == '__main__':
    result = UserController.get()
    user = list(result['users'])[0]
    EditUser(user).mainloop()
