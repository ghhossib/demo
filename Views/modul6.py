import re
from tkinter import Tk, X, ttk
from requests import get
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

class ModApi(Tk):
    def __init__(self):
        super().__init__()
        self.title("Валидация данных")
        self.geometry("500x250")
        self.test_case_file = "ТестКейс.docx"
        self.api_url = 'http://prb.sylas.ru/TransferSimulator/fullName'
        self.fullname = ''

        # Фрейм получения данных
        f1 = ttk.Frame(self)
        f1.pack(anchor="center", fill=X, padx=10, pady=10)
        self.data_button = ttk.Button(f1, text='Получить данные', command=self.get_fullname)
        self.data_button.grid(row=0, column=0, ipadx=50, ipady=6, padx=4, pady=4)
        self.data_fullname = ttk.Label(f1, text='')
        self.data_fullname.grid(row=0, column=1, ipadx=6, ipady=6, padx=4, pady=4)

        # Фрейм валидации
        f2 = ttk.Frame(self)
        f2.pack(anchor="center", fill=X, padx=10, pady=10)
        self.validate_button = ttk.Button(f2, text='Отправить результат теста', command=self.validate)
        self.validate_button.grid(row=0, column=0, ipadx=50, ipady=6, padx=4, pady=4)
        self.validate_label = ttk.Label(f2, text='')
        self.validate_label.grid(row=0, column=1, ipadx=6, ipady=6, padx=4, pady=4)

    def get_fullname(self):
        response = get(self.api_url)
        self.fullname = response.json()['value']
        self.data_fullname['text'] = self.fullname

    def validate(self):
        pattern = r'^[а-яА-ЯёЁ]+\s[а-яА-ЯёЁ]+\s[а-яА-ЯёЁ]+$'
        if re.fullmatch(pattern, self.fullname):
            self.validate_label['text'] = 'Валидация прошла успешно'
            self.save_result(self.fullname, "Успешно")
        else:
            self.validate_label['text'] = 'ФИО содержит запрещённые символы'
            cleaned = re.sub(r'[^а-яА-ЯёЁ\s-]', '', self.fullname)
            self.save_result(cleaned, "Не успешно")

    def save_result(self, fullname, result):
        try:
            doc = Document(self.test_case_file)
            row = doc.tables[0].add_row().cells
            row[0].text = str(len(doc.tables[0].rows) - 1)
            row[1].text = fullname
            row[2].text = result
            for cell in row:
                for p in cell.paragraphs:
                    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
                    if p.runs:
                        p.runs[0].font.size = Pt(11)
            doc.save(self.test_case_file)
        except:
            print("Ошибка сохранения")

if __name__ == "__main__":
    ModApi().mainloop()