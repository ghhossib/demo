from peewee import BooleanField, CharField, IntegerField

from Connect.Connect import db, Model


class User(Model):
    login = CharField(unique=True)
    password = CharField()
    role = CharField(
        choices=[('admin', 'Администратор'), ('user', 'Пользователь')],
        default='user',
    )
    blocked = BooleanField(default=False)
    failed_attempts = IntegerField(default=0)

    class Meta:
        database = db

if __name__ == "__main__":
    print(db.connect())