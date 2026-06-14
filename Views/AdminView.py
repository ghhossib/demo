from tkinter import BOTH, END, StringVar, Tk, messagebox
from tkinter import ttk

from Controllers.UserController import UserController


class AdminView(Tk):
    def __init__(self):
        super().__init__()
        self.title('Админ-панель')
        self.geometry('800x800')
        self.resizable(True, True)

        self.roles = ['Пользователь', 'Администратор']
        self.roles_var = StringVar(value=self.roles[0])

        self._build()
        self.table()

    def _build(self):
        self.new_user_frame = ttk.Frame(self)
        self.new_user_frame.pack(fill=BOTH, expand=False, padx=10, pady=10)

        ttk.Label(self.new_user_frame, text='Добавить нового пользователя').pack(anchor='center', pady=10)

        ttk.Label(self.new_user_frame, text='Введите логин').pack(anchor='center')
        self.login_entry = ttk.Entry(self.new_user_frame, width=30)
        self.login_entry.pack(anchor='center')

        ttk.Label(self.new_user_frame, text='Введите пароль').pack(anchor='center')
        self.password_entry = ttk.Entry(self.new_user_frame, width=30, show='*')
        self.password_entry.pack(anchor='center')

        ttk.Label(self.new_user_frame, text='Роль').pack(anchor='center', padx=6, pady=6)
        self.combobox = ttk.Combobox(
            self.new_user_frame,
            textvariable=self.roles_var,
            values=self.roles,
            state='readonly',
        )
        self.combobox.pack(anchor='center', padx=6, pady=6)

        ttk.Button(self.new_user_frame, text='Зарегистрировать', command=self.create_user).pack(anchor='center', pady=5)
        ttk.Button(self.new_user_frame, text='Удалить выбранного', command=self.delete_user).pack(anchor='center', pady=5)
        ttk.Button(self.new_user_frame, text='Выйти', command=self.logout).pack(anchor='center', pady=5)

        self.login_message = ttk.Label(self.new_user_frame, text='')
        self.login_message.pack(anchor='center', pady=10)

        self.users_frame = ttk.Frame(self)
        self.users_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        self.columns = ('login', 'role', 'blocked', 'failed_attempts')
        self.tree = ttk.Treeview(self.users_frame, columns=self.columns, show='headings')
        self.tree.pack(fill=BOTH, expand=True)
        self.tree.bind('<Double-1>', self.item_selected)

    def table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.tree.heading('login', text='Логин')
        self.tree.heading('role', text='Роль')
        self.tree.heading('blocked', text='Заблокирован')
        self.tree.heading('failed_attempts', text='Ошибки входа')

        result = UserController.get()
        if not result['success']:
            self.login_message['text'] = 'Не удалось загрузить пользователей'
            return

        for user in result['users']:
            role = 'Пользователь' if user.role == 'user' else 'Администратор'
            blocked = 'Да' if user.blocked else 'Нет'
            row = (user.login, role, blocked, user.failed_attempts)
            self.tree.insert('', END, iid=user.id, values=row)

    def get_selected_id(self):
        selection = self.tree.selection()
        if not selection:
            self.login_message['text'] = 'Выберите пользователя'
            return None
        return int(selection[0])

    def item_selected(self, event=None):
        user_id = self.get_selected_id()
        if user_id is None:
            return

        login = self.tree.item(user_id)['values'][0]
        result = UserController.get_by_login(login)
        if result['success'] and result['user'] is not None:
            from Views.EditUser import EditUser

            EditUser(result['user'])
            self.destroy()

    def create_user(self):
        login = self.login_entry.get().strip()
        password = self.password_entry.get()
        role = 'user' if self.roles_var.get() == 'Пользователь' else 'admin'

        if not login or not password:
            self.login_message['text'] = 'Заполните все поля'
            return

        result = UserController.reg(login, password, role)
        self.login_message['text'] = result['message']

        if result['success']:
            self.login_entry.delete(0, END)
            self.password_entry.delete(0, END)
            self.roles_var.set(self.roles[0])
            self.table()

    def delete_user(self):
        user_id = self.get_selected_id()
        if user_id is None:
            return

        answer = messagebox.askyesno('Подтверждение', 'Вы действительно хотите удалить пользователя?')
        if not answer:
            return

        result = UserController.delete(user_id)
        self.login_message['text'] = result['message']
        if result['success']:
            self.table()

    def logout(self):
        from Views.AuthView import AuthView

        AuthView()
        self.destroy()


if __name__ == '__main__':
    window = AdminView()
    window.mainloop()
