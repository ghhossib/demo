from Models.Car import Car


class CarController:
    @staticmethod
    def get():
        try:
            return {'success': True, 'message': 'вывод машин', 'cars': Car.select()}
        except Exception as e:
            return {'success': False, 'message': e, 'cars': None}

    @staticmethod
    def reg(name, brand, year):
        try:
            car = Car.create(name=name, brand=brand, year=year)
            return {'success': True, 'message': 'машина добавлена', 'car': car}
        except Exception as e:
            return {'success': False, 'message': e, 'car': None}

    @staticmethod
    def update(id, **fields):
        try:
            Car.update(fields).where(Car.id == id).execute()
            return {'success': True, 'message': 'машина обновлена', 'car': Car.get_by_id(id)}
        except Exception as e:
            return {'success': False, 'message': e, 'car': None}

    @staticmethod
    def delete(id):
        try:
            return {'success': True, 'message': 'машина удалена', 'car': Car.delete_by_id(id)}
        except Exception as e:
            return {'success': False, 'message': e, 'car': None}
