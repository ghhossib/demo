
from peewee import *

db = MySQLDatabase(
    '123ddd',
    user='bro',
    password='',
    host='localhost',
    port=3306)

if __name__ ==  "__main__":
    print(db.connect())