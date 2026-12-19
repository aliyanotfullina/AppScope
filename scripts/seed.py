
from app.database import SessionLocal
from app.models import Category, Developer, Application


def seed_database():
    db = SessionLocal()

    try:
        categories_data = [
            ("Социальные сети", "Приложения для общения и знакомств"),
            ("Игры", "Мобильные игры и развлечения"),
            ("Образование", "Обучение и саморазвитие"),
            ("Финансы", "Управление личными финансами"),
            ("Здоровье и фитнес", "Спорт, здоровье и полезные привычки")
        ]

        for name, description in categories_data:
            category = db.query(Category).filter_by(name=name).first()

            if not category:
                db.add(Category(name=name, description=description))

        db.commit()

        developers_data = [
            ("Santa Klaus", "Finland", "https://example.com/santa"),
            ("Dedyska Moroz", "Russia", "https://example.com/dedmoroz"),
            ("Bread Pid", "Poland", "https://example.com/bread"),
            ("Madkid", "Russia", "https://example.com/madkid")
        ]

        for name, country, website in developers_data:
            developer = db.query(Developer).filter_by(name=name).first()

            if not developer:
                db.add(
                    Developer(
                        name=name,
                        country=country,
                        website=website
                    )
                )

        db.commit()

        applications_data = [
            {
                "name": "SnowThat",
                "description": "Снежный мессенджер для общения и отправки снежинок",
                "category": "Социальные сети",
                "developer": "Santa Klaus",
                "price": 0,
                "rating": 4.8,
                "downloads": 2500000,
                "platform": "Android"
            },
            {
                "name": "SantaGram",
                "description": "Социальная сеть для новогодних сплетен",
                "category": "Социальные сети",
                "developer": "Santa Klaus",
                "price": 0,
                "rating": 4.5,
                "downloads": 1800000,
                "platform": "iOS"
            },
            {
                "name": "GossipBox",
                "description": "Приложение для обсуждения новостей и событий",
                "category": "Социальные сети",
                "developer": "Madkid",
                "price": 1.99,
                "rating": 4.1,
                "downloads": 750000,
                "platform": "Android"
            },
            {
                "name": "ChillChat",
                "description": "Мессенджер для спокойного общения",
                "category": "Социальные сети",
                "developer": "Bread Pid",
                "price": 0,
                "rating": 4.3,
                "downloads": 950000,
                "platform": "Android"
            },

            {
                "name": "Ginger Rush",
                "description": "Спаси пряники от голодных эльфов",
                "category": "Игры",
                "developer": "Dedyska Moroz",
                "price": 0,
                "rating": 4.7,
                "downloads": 3200000,
                "platform": "Android"
            },
            {
                "name": "ElfQuest",
                "description": "Приключения эльфа в волшебном мире",
                "category": "Игры",
                "developer": "Santa Klaus",
                "price": 3.99,
                "rating": 4.6,
                "downloads": 1200000,
                "platform": "iOS"
            },
            {
                "name": "TaxEvader Simulator",
                "description": "Шуточный симулятор финансовых приключений",
                "category": "Игры",
                "developer": "Bread Pid",
                "price": 0,
                "rating": 4.2,
                "downloads": 870000,
                "platform": "Android"
            },
            {
                "name": "Potato Battle",
                "description": "Забавные сражения картофельных армий",
                "category": "Игры",
                "developer": "Madkid",
                "price": 0,
                "rating": 4.9,
                "downloads": 4100000,
                "platform": "Android"
            },

            {
                "name": "Brainrot Academy",
                "description": "Изучай новые темы через мемы и тесты",
                "category": "Образование",
                "developer": "Madkid",
                "price": 0,
                "rating": 4.8,
                "downloads": 2100000,
                "platform": "Android"
            },
            {
                "name": "LearnUp",
                "description": "Платформа для изучения иностранных языков",
                "category": "Образование",
                "developer": "Bread Pid",
                "price": 4.99,
                "rating": 4.7,
                "downloads": 1500000,
                "platform": "iOS"
            },
            {
                "name": "CheatSheet",
                "description": "Удобные заметки и материалы для учёбы",
                "category": "Образование",
                "developer": "Dedyska Moroz",
                "price": 0,
                "rating": 4.4,
                "downloads": 980000,
                "platform": "Android"
            },
            {
                "name": "Sleepy Student",
                "description": "Планировщик занятий и учебных задач",
                "category": "Образование",
                "developer": "Santa Klaus",
                "price": 1.49,
                "rating": 4.3,
                "downloads": 670000,
                "platform": "iOS"
            },

            {
                "name": "BrokeNoMore",
                "description": "Контроль расходов и поиск пропавшей стипендии",
                "category": "Финансы",
                "developer": "Bread Pid",
                "price": 0,
                "rating": 4.9,
                "downloads": 2800000,
                "platform": "Android"
            },
            {
                "name": "Student Wallet",
                "description": "Планирование студенческого бюджета",
                "category": "Финансы",
                "developer": "Madkid",
                "price": 0,
                "rating": 4.6,
                "downloads": 1700000,
                "platform": "Android"
            },
            {
                "name": "BreadBank",
                "description": "Виртуальная копилка для накоплений",
                "category": "Финансы",
                "developer": "Bread Pid",
                "price": 2.49,
                "rating": 4.5,
                "downloads": 890000,
                "platform": "iOS"
            },
            {
                "name": "WhereMoney",
                "description": "Учёт расходов и анализ покупок",
                "category": "Финансы",
                "developer": "Dedyska Moroz",
                "price": 0,
                "rating": 4.2,
                "downloads": 1100000,
                "platform": "Android"
            },

            {
                "name": "PotatoFit",
                "description": "Тренировки и активность для начинающих",
                "category": "Здоровье и фитнес",
                "developer": "Madkid",
                "price": 0,
                "rating": 4.7,
                "downloads": 1900000,
                "platform": "Android"
            },
            {
                "name": "SleepIsForWeak",
                "description": "Приложение для отслеживания сна",
                "category": "Здоровье и фитнес",
                "developer": "Dedyska Moroz",
                "price": 1.99,
                "rating": 4.4,
                "downloads": 830000,
                "platform": "iOS"
            },
            {
                "name": "WaterPlease",
                "description": "Напоминания о питьевом режиме",
                "category": "Здоровье и фитнес",
                "developer": "Santa Klaus",
                "price": 0,
                "rating": 4.6,
                "downloads": 2300000,
                "platform": "Android"
            },
            {
                "name": "GymRat",
                "description": "Дневник тренировок и спортивных результатов",
                "category": "Здоровье и фитнес",
                "developer": "Bread Pid",
                "price": 3.49,
                "rating": 4.8,
                "downloads": 1400000,
                "platform": "iOS"
            }
        ]

        for data in applications_data:
            existing = db.query(Application).filter_by(
                name=data["name"]
            ).first()

            if existing:
                continue

            category = db.query(Category).filter_by(
                name=data["category"]
            ).first()

            developer = db.query(Developer).filter_by(
                name=data["developer"]
            ).first()

            application = Application(
                name=data["name"],
                description=data["description"],
                category_id=category.id,
                developer_id=developer.id,
                price=data["price"],
                rating=data["rating"],
                downloads=data["downloads"],
                platform=data["platform"]
            )

            db.add(application)

        db.commit()

        print("Тестовые данные успешно добавлены!")

    except Exception as error:
        db.rollback()
        print("Ошибка заполнения базы:", error)

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
