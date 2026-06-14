from bcrypt import checkpw, gensalt, hashpw

from Models.User import User


class UserController:
    MAX_FAILED_ATTEMPTS = 3

    @staticmethod
    def get_by_login(login: str) -> dict:
        try:
            user = User.get_or_none(login=login)
            return {'success': True, 'message': 'пользователь найден', 'user': user}
        except Exception as e:
            return {'success': False, 'message': e, 'user': None}
    @staticmethod
    def reg(login: str, password: str, role: str = 'user') -> dict:
        try:
            if User.get_or_none(login=login):
                return {'success': False, 'message': 'такой логин уже есть', 'user': None}

            user = User.create(
                login=login,
                password=hashpw(password.encode('utf-8'), gensalt()).decode('utf-8'),
                role=role,
                failed_attempts=0,
            )
            return {'success': True, 'message': 'успешно', 'user': user}
        except Exception as e:
            return {'success': False, 'message': e, 'user': None}

    @staticmethod
    def auth(login: str, password: str) -> dict:
        try:
            user = User.get_or_none(login=login)
            if user is None:
                return {'success': False, 'message': 'неверный логин или пароль', 'user': None}
            if user.blocked:
                return {'success': False, 'message': 'пользователь заблокирован', 'user': None}

            if not checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
                user.failed_attempts += 1
                if user.failed_attempts >= UserController.MAX_FAILED_ATTEMPTS:
                    user.failed_attempts = UserController.MAX_FAILED_ATTEMPTS
                    user.blocked = True
                    user.save()
                    return {'success': False, 'message': 'пользователь заблокирован', 'user': None}

                user.save()
                return {'success': False, 'message': 'неверный логин или пароль', 'user': None}

            user.failed_attempts = 0
            user.save()
            return {'success': True, 'message': 'успешно авторизован', 'user': user}
        except Exception as e:
            return {'success': False, 'message': e, 'user': None}
    @staticmethod
    def fail_auth_attempt(login: str, message: str) -> dict:
        try:
            user = User.get_or_none(login=login)
            if user is None:
                return {'success': False, 'message': message, 'user': None}
            if user.blocked:
                return {'success': False, 'message': 'пользователь заблокирован', 'user': None}

            user.failed_attempts += 1
            if user.failed_attempts >= UserController.MAX_FAILED_ATTEMPTS:
                user.failed_attempts = UserController.MAX_FAILED_ATTEMPTS
                user.blocked = True
                user.save()
                return {'success': False, 'message': 'пользователь заблокирован', 'user': None}

            user.save()
            return {'success': False, 'message': message, 'user': None}
        except Exception as e:
            return {'success': False, 'message': e, 'user': None}

    @staticmethod
    def get():
        try:
            return {'success': True, 'message': 'вывод пользователей', 'users': User.select()}
        except Exception as e:
            return {'success': False, 'message': e, 'users': None}

    @staticmethod
    def delete(id):
        try:
            return {'success': True, 'message': 'удален', 'user': User.delete_by_id(id)}
        except Exception as e:
            return {'success': False, 'message': e, 'user': None}

    @staticmethod
    def update(id: int, **fields: dict) -> dict:
        try:
            updates = {key: value for key, value in fields.items() if value is not None}

            if 'password' in updates and updates['password'] != '':
                updates['password'] = hashpw(updates['password'].encode('utf-8'), gensalt()).decode('utf-8')
            elif 'password' in updates:
                del updates['password']

            if updates.get('blocked') is False:
                updates['failed_attempts'] = 0

            if updates:
                User.update(updates).where(User.id == id).execute()

            return {'success': True, 'message': 'пользователь обновлен', 'user': User.get_by_id(id)}
        except Exception as e:
            return {'success': False, 'message': e, 'user': None}
if __name__ == "__main__":
    #print(UserController.get())
    #print(UserController.auth('123a','1231'))
    print(UserController.fail_auth_attempt('gay','ff'))