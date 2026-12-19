from app.database import engine

try:
    with engine.connect() as connection:
        print("Подключение успешно!")

except Exception as error:
    print("Ошибка:", error)