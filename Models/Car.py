from peewee import CharField, IntegerField

from Connect.Connect import db, Model


class Car(Model):
    name = CharField()
    brand = CharField()
    year = IntegerField()

    class Meta:
        database = db


if __name__ == '__main__':
    db.connect()
    db.create_tables([Car])
