
import csv
import io
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Form, Depends, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.middleware.sessions import SessionMiddleware

from app.database import SessionLocal
from app.models import Application, User, Category, Developer
from app.security import hash_password, verify_password


load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY не задан в файле .env")


app = FastAPI(title="AppScope")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail
        }
    )


app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    max_age=60 * 60 * 24 * 7
)


app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="app/templates")


def require_admin(request: Request):
    if request.session.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Доступ запрещён. Требуются права администратора."
        )


@app.get("/")
def home(request: Request):
    db = SessionLocal()

    try:
        applications = db.query(Application).all()

        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"applications": applications}
        )

    finally:
        db.close()


@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


@app.post("/register")
def register(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):
    username = username.strip()
    email = email.strip()

    if not username:
        raise HTTPException(400, "Введите имя пользователя")

    if "@" not in email:
        raise HTTPException(400, "Введите корректный email")

    if len(password) < 6:
        raise HTTPException(
            400,
            "Пароль должен содержать минимум 6 символов"
        )

    db = SessionLocal()

    try:
        user = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role="user"
        )

        db.add(user)
        db.commit()

        return RedirectResponse(
            url="/login",
            status_code=303
        )

    except IntegrityError:
        db.rollback()
        return {
            "error": "Пользователь с таким именем или email уже существует"
        }

    finally:
        db.close()


@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


@app.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == email.strip()
        ).first()

        if not user or not verify_password(
            password,
            user.password_hash
        ):
            raise HTTPException(
                status_code=400,
                detail="Неверный email или пароль"
            )

        request.session["user_id"] = user.id
        request.session["role"] = user.role

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()


@app.get("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse(
        url="/",
        status_code=303
    )


@app.get("/admin", dependencies=[Depends(require_admin)])
def admin_page():
    return {
        "message": "Доступ разрешён. Вы вошли как администратор!"
    }


@app.get("/admin/applications/add")
def add_application_page(
    request: Request,
    admin=Depends(require_admin)
):
    db = SessionLocal()

    try:
        categories = db.query(Category).all()
        developers = db.query(Developer).all()

        return templates.TemplateResponse(
            request=request,
            name="add_application.html",
            context={
                "categories": categories,
                "developers": developers
            }
        )

    finally:
        db.close()


@app.post("/admin/applications/add")
def add_application(
    name: str = Form(...),
    description: str = Form(""),
    category_id: int = Form(...),
    developer_id: int = Form(...),
    price: float = Form(0),
    rating: float = Form(0),
    downloads: int = Form(0),
    platform: str = Form("Android"),
    admin=Depends(require_admin)
):
    db = SessionLocal()

    try:
        name = name.strip()
        description = description.strip()
        platform = platform.strip()

        if not name:
            raise HTTPException(400, "Введите название")

        if not platform:
            raise HTTPException(400, "Укажите платформу")

        if len(name) > 200:
            raise HTTPException(400, "Название слишком длинное")

        if len(description) > 5000:
            raise HTTPException(400, "Описание слишком длинное")

        category = db.query(Category).filter(
            Category.id == category_id
        ).first()

        developer = db.query(Developer).filter(
            Developer.id == developer_id
        ).first()

        if not category or not developer:
            raise HTTPException(
                400,
                "Выберите существующую категорию и разработчика"
            )

        if price < 0 or not 0 <= rating <= 5 or downloads < 0:
            raise HTTPException(400, "Проверьте числовые значения")

        application = Application(
            name=name,
            description=description,
            category_id=category_id,
            developer_id=developer_id,
            price=price,
            rating=rating,
            downloads=downloads,
            platform=platform
        )

        db.add(application)
        db.commit()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()


@app.get("/applications/{application_id}")
def application_detail(
    application_id: int,
    request: Request
):
    db = SessionLocal()

    try:
        application = db.query(Application).filter(
            Application.id == application_id
        ).first()

        if not application:
            raise HTTPException(
                status_code=404,
                detail="Приложение не найдено"
            )

        category = db.query(Category).filter(
            Category.id == application.category_id
        ).first()

        developer = db.query(Developer).filter(
            Developer.id == application.developer_id
        ).first()

        return templates.TemplateResponse(
            request=request,
            name="application_detail.html",
            context={
                "application": application,
                "category": category,
                "developer": developer
            }
        )

    finally:
        db.close()


@app.get("/admin/applications/{application_id}/edit")
def edit_application_page(
    application_id: int,
    request: Request,
    admin=Depends(require_admin)
):
    db = SessionLocal()

    try:
        application = db.query(Application).filter(
            Application.id == application_id
        ).first()

        if not application:
            raise HTTPException(
                status_code=404,
                detail="Приложение не найдено"
            )

        categories = db.query(Category).all()
        developers = db.query(Developer).all()

        return templates.TemplateResponse(
            request=request,
            name="edit_application.html",
            context={
                "application": application,
                "categories": categories,
                "developers": developers
            }
        )

    finally:
        db.close()


@app.post("/admin/applications/{application_id}/edit")
def edit_application(
    application_id: int,
    name: str = Form(...),
    description: str = Form(""),
    category_id: int = Form(...),
    developer_id: int = Form(...),
    price: float = Form(0),
    rating: float = Form(0),
    downloads: int = Form(0),
    platform: str = Form("Android"),
    admin=Depends(require_admin)
):
    db = SessionLocal()

    try:
        name = name.strip()
        description = description.strip()
        platform = platform.strip()

        application = db.query(Application).filter(
            Application.id == application_id
        ).first()

        if not application:
            raise HTTPException(404, "Приложение не найдено")

        if not name:
            raise HTTPException(400, "Введите название")

        if not platform:
            raise HTTPException(400, "Укажите платформу")

        if len(name) > 200:
            raise HTTPException(400, "Название слишком длинное")

        if len(description) > 5000:
            raise HTTPException(400, "Описание слишком длинное")

        category = db.query(Category).filter(
            Category.id == category_id
        ).first()

        developer = db.query(Developer).filter(
            Developer.id == developer_id
        ).first()

        if not category or not developer:
            raise HTTPException(
                400,
                "Неверная категория или разработчик"
            )

        if price < 0 or not 0 <= rating <= 5 or downloads < 0:
            raise HTTPException(400, "Проверьте числовые значения")

        application.name = name
        application.description = description
        application.category_id = category_id
        application.developer_id = developer_id
        application.price = price
        application.rating = rating
        application.downloads = downloads
        application.platform = platform

        db.commit()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()


@app.post("/admin/applications/{application_id}/delete")
def delete_application(
    application_id: int,
    admin=Depends(require_admin)
):
    db = SessionLocal()

    try:
        application = db.query(Application).filter(
            Application.id == application_id
        ).first()

        if not application:
            raise HTTPException(
                status_code=404,
                detail="Приложение не найдено"
            )

        db.delete(application)
        db.commit()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()


@app.get("/admin/upload")
def upload_page(
    request: Request,
    admin=Depends(require_admin)
):
    return templates.TemplateResponse(
        request=request,
        name="upload.html",
        context={}
    )


@app.post("/admin/upload")
def upload_csv(
    file: UploadFile = File(...),
    admin=Depends(require_admin)
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Загрузите CSV-файл")

    content = file.file.read()

    try:
        text = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))

        required_columns = {
            "name", "description", "category_id", "developer_id",
            "price", "rating", "downloads", "platform"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise HTTPException(400, "Неверные столбцы CSV-файла")

        db = SessionLocal()
        added = 0

        try:
            for row in reader:
                name = (row["name"] or "").strip()
                description = (row["description"] or "").strip()
                platform = (row["platform"] or "").strip()

                if not name:
                    raise HTTPException(
                        400,
                        "Название приложения не может быть пустым"
                    )

                if not platform:
                    raise HTTPException(400, "Укажите платформу")

                if len(name) > 200 or len(description) > 5000:
                    raise HTTPException(
                        400,
                        "Слишком длинное название или описание"
                    )

                category_id = int(row["category_id"])
                developer_id = int(row["developer_id"])
                price = float(row["price"])
                rating = float(row["rating"])
                downloads = int(row["downloads"])

                if price < 0 or not 0 <= rating <= 5 or downloads < 0:
                    raise HTTPException(
                        400,
                        "Некорректные числовые значения"
                    )

                category = db.query(Category).filter(
                    Category.id == category_id
                ).first()

                developer = db.query(Developer).filter(
                    Developer.id == developer_id
                ).first()

                if not category or not developer:
                    raise HTTPException(
                        400,
                        "Категория или разработчик не найдены"
                    )

                application = Application(
                    name=name,
                    description=description,
                    category_id=category_id,
                    developer_id=developer_id,
                    price=price,
                    rating=rating,
                    downloads=downloads,
                    platform=platform
                )

                db.add(application)
                added += 1

            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    except HTTPException:
        raise

    except (UnicodeDecodeError, ValueError, KeyError) as error:
        raise HTTPException(
            status_code=400,
            detail=f"Ошибка в CSV-файле: {error}"
        )


@app.get("/api/applications")
def search_applications(q: str = ""):
    db = SessionLocal()

    try:
        query = db.query(Application)

        if q.strip():
            query = query.filter(
                Application.name.ilike(f"%{q.strip()}%")
            )

        applications = query.all()

        return [
            {
                "id": item.id,
                "name": item.name,
                "description": item.description,
                "rating": item.rating,
                "price": float(item.price),
                "downloads": item.downloads,
                "platform": item.platform
            }
            for item in applications
        ]

    finally:
        db.close()