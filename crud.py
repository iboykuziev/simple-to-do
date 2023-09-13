from sqlalchemy.orm import Session
from typing import List, Optional

import models
import schemas
from auth import get_password_hash


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def create_task(db: Session, task: schemas.TaskCreate, user_id: int) -> models.Task:
    db_task = models.Task(**task.model_dump(), owner_id=user_id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


def get_tasks(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    completed: Optional[bool] = None
) -> List[models.Task]:
    query = db.query(models.Task).filter(models.Task.owner_id == user_id)
    if completed is not None:
        query = query.filter(models.Task.is_completed == completed)
    return query.order_by(models.Task.created_at.desc()).offset(skip).limit(limit).all()


def get_task(db: Session, task_id: int, user_id: int) -> Optional[models.Task]:
    return db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == user_id
    ).first()


def update_task(
    db: Session,
    task_id: int,
    user_id: int,
    task_update: schemas.TaskUpdate
) -> Optional[models.Task]:
    db_task = get_task(db, task_id, user_id)
    if not db_task:
        return None

    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)

    db.commit()
    db.refresh(db_task)
    return db_task


def delete_task(db: Session, task_id: int, user_id: int) -> bool:
    db_task = get_task(db, task_id, user_id)
    if not db_task:
        return False
    db.delete(db_task)
    db.commit()
    return True


def get_tasks_stats(db: Session, user_id: int) -> dict:
    total = db.query(models.Task).filter(models.Task.owner_id == user_id).count()
    completed = db.query(models.Task).filter(
        models.Task.owner_id == user_id,
        models.Task.is_completed == True
    ).count()
    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
        "completion_rate": round(completed / total * 100, 1) if total > 0 else 0
    }
