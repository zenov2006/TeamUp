from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Application, Base, Project
from .schemas import ApplicationInput


def require[T: Base](db: Session, model: type[T], key: int) -> T:
    record = db.get(model, key)
    if record is None:
        message = "Проект не найден" if model is Project else "Заявка не найдена"
        raise HTTPException(404, message)
    return record


def save[T: Base](db: Session, record: T) -> T:
    db.add(record)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        # Ограничение БД защищает и от двух одновременных запросов.
        if error.orig.diag.constraint_name == "one_application_per_student":
            raise HTTPException(409, "Вы уже подали заявку в этот проект") from error
        if error.orig.sqlstate == "23503":
            raise HTTPException(404, "Проект не найден") from error
        raise
    return record


def submit(db: Session, data: ApplicationInput) -> Application:
    require(db, Project, data.project_id)
    return save(db, Application(**data.model_dump()))

