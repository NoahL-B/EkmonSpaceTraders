import pyodbc
import os

UNAME = "EKMON"

database_ip = "192.168.1.1"
database_port = "5432"
database_name = "SpaceTraders"
database_username = "example_db_username"
database_password = "example_db_password"



if database_username == "example_db_username" or database_password == "example_db_password":
    print("DATABASE SECRETS HAVE NOT BEEN CONFIGURED. Please change variables as appropriate in __SECRETS.py")
    raise NameError()
driver = "DRIVER={PostgreSQL Unicode(x64)};SERVER=" + database_ip + ";PORT=" + database_port + ";DATABASE=" + database_name + ";UID=" + database_username + ";PWD=" + database_password + ";"

conn = pyodbc.connect(driver)
conn.autocommit = True
cursor = conn.cursor()
cmd = "SELECT TOKEN FROM ID WHERE ((UNAME = '{0}'));".format(UNAME)  # noqa
cursor.execute(cmd)

try:
    TOKEN = next(cursor)[0]
except StopIteration as e:
    TOKEN = ""

cursor.close()

if __name__ == '__main__':
    print(UNAME)
    print(TOKEN)
