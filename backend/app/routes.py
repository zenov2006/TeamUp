from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_session
from .models import Application, Project
from .schemas import ApplicationInput, ApplicationView, ProjectInput, ProjectView, StatusChange
from .service import require, save, submit

router = APIRouter(prefix="/api")
Db = Annotated[Session, Depends(get_session)]


@router.get("/projects", response_model=list[ProjectView])
def projects(db: Db, tag: str | None = None):
    query = select(Project).order_by(Project.id.desc())
    if tag:
        query = query.where(Project.tags.contains([tag]))
    return db.scalars(query).all()


@router.post("/projects", response_model=ProjectView, status_code=201)
def create_project(data: ProjectInput, db: Db):
    return save(db, Project(**data.model_dump()))


@router.get("/projects/{project_id}", response_model=ProjectView)
def project(project_id: int, db: Db):
    return require(db, Project, project_id)


@router.put("/projects/{project_id}", response_model=ProjectView)
def replace_project(project_id: int, data: ProjectInput, db: Db):
    record = require(db, Project, project_id)
    for name, value in data.model_dump().items():
        setattr(record, name, value)
    return save(db, record)


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project_id: int, db: Db):
    db.delete(require(db, Project, project_id))
    db.commit()


@router.get("/applications", response_model=list[ApplicationView])
def applications(db: Db, project_id: int | None = None):
    query = select(Application).order_by(Application.id.desc())
    if project_id is not None:
        query = query.where(Application.project_id == project_id)
    return db.scalars(query).all()


@router.post("/applications", response_model=ApplicationView, status_code=201)
def create_application(data: ApplicationInput, db: Db):
    return submit(db, data)


@router.get("/applications/{application_id}", response_model=ApplicationView)
def application(application_id: int, db: Db):
    return require(db, Application, application_id)


@router.patch("/applications/{application_id}", response_model=ApplicationView)
def change_status(application_id: int, data: StatusChange, db: Db):
    record = require(db, Application, application_id)
    record.status = data.status
    return save(db, record)


@router.delete("/applications/{application_id}", status_code=204)
def delete_application(application_id: int, db: Db):
    db.delete(require(db, Application, application_id))
    db.commit()

