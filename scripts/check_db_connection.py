from src.database.session import engine
from sqlalchemy import text
try:
    connection=engine.connect()
    result= connection.execute(text('SELECT current_database(), current_user;')).fetchone()
    print(result)
    connection.close()
except Exception as e:
    print(e)
