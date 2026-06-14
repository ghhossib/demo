import sys
from pathlib import Path
from tkinter import BOTH, END, Tk, Toplevel, messagebox
from tkinter import ttk

sys.path.append(str(Path(__file__).resolve().parents[1]))

from Controllers.CarController import CarController as Controller


TITLE = 'Модуль 7'
RESULT_KEY = 'cars'
FIELDS = [
    ('name', 'Название'),
    ('brand', 'Марка'),
    ('year', 'Год'),
]


class Module7View(Tk):
    def __init__(self):
        super().__init__()
        self.title(TITLE)
        self.geometry('900x600')
        ttk.Button(self, text='Добавить', command=self.open_form).pack(pady=10)
        self.message = ttk.Label(self, text='')
        self.message.pack()
        self.table = ttk.Frame(self)
        self.table.pack(expand=True, padx=10, pady=10)
        self.load_table()

    def load_table(self):
        for widget in self.table.winfo_children():
            widget.destroy()

        headers = ['ID'] + [title for name, title in FIELDS] + ['Действия']
        for column, title in enumerate(headers):
            ttk.Label(self.table, text=title).grid(row=0, column=column, padx=5, pady=5)

        result = Controller.get()
        if not result['success']:
            self.message['text'] = 'Не удалось загрузить записи'
            return

        for row, item in enumerate(result[RESULT_KEY], start=1):
            values = [item.id] + [getattr(item, name) for name, title in FIELDS]
            for column, value in enumerate(values):
                ttk.Label(self.table, text=value).grid(row=row, column=column, padx=5, pady=5)

            buttons = ttk.Frame(self.table)
            buttons.grid(row=row, column=len(headers) - 1, padx=5, pady=5)
            ttk.Button(buttons, text='Редактировать', command=lambda obj=item: self.open_form(obj)).pack(side='left')
            ttk.Button(buttons, text='Удалить', command=lambda obj=item: self.delete_item(obj)).pack(side='left')

    def open_form(self, item=None):
        window = Toplevel(self)
        window.title('Запись')
        entries = {}

        for row, (name, title) in enumerate(FIELDS):
            ttk.Label(window, text=title).grid(row=row, column=0, padx=10, pady=5)
            entry = ttk.Entry(window, width=30)
            entry.grid(row=row, column=1, padx=10, pady=5)
            if item is not None:
                entry.insert(0, getattr(item, name))
            entries[name] = entry

        error = ttk.Label(window, text='')
        error.grid(row=len(FIELDS) + 1, column=0, columnspan=2)

        def save():
            data = {name: entry.get().strip() for name, entry in entries.items()}
            if not all(data.values()):
                error['text'] = 'Заполните все поля'
                return

            if item is None:
                result = Controller.reg(**data)
            else:
                result = Controller.update(item.id, **data)

            if not result['success']:
                error['text'] = 'Не удалось сохранить запись'
                return

            self.message['text'] = result['message']
            window.destroy()
            self.load_table()

        ttk.Button(window, text='Сохранить', command=save).grid(row=len(FIELDS), column=0, columnspan=2, pady=10)

    def delete_item(self, item):
        if not messagebox.askyesno('Подтверждение', 'Вы действительно хотите удалить запись?'):
            return

        result = Controller.delete(item.id)
        self.message['text'] = result['message'] if result['success'] else 'Не удалось удалить запись'
        self.load_table()


if __name__ == '__main__':
    Module7View().mainloop()
