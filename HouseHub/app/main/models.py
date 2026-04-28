from typing import Optional
from datetime import datetime, date
import sqlalchemy as sqla
import sqlalchemy.orm as sqlo
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login

@login.user_loader
def load_user(id):
    return db.session.get(Roomie, int(id))

class House(db.Model):
    __tablename__ = "house"

    id: sqlo.Mapped[int] = sqlo.mapped_column(primary_key=True)
    name: sqlo.Mapped[str] = sqlo.mapped_column(sqla.String(100), nullable=False)
    code: sqlo.Mapped[str] = sqlo.mapped_column(sqla.String(32), unique=True, nullable=False)

    roomies: sqlo.Mapped[list["Roomie"]] = sqlo.relationship(
        back_populates="house",
        cascade="all, delete-orphan"
    )

    chores: sqlo.Mapped[list["Chore"]] = sqlo.relationship(
        back_populates="house",
        cascade="all, delete-orphan"
    )

    supplies: sqlo.Mapped[list["Supply"]] = sqlo.relationship(
        back_populates="house",
        cascade="all, delete-orphan"
    )

    issues: sqlo.Mapped[list["Issue"]] = sqlo.relationship(
        back_populates="house",
        cascade="all, delete-orphan"
    )

    def get_roomies(self):
        return self.roomies

    def __repr__(self):
        return f"<House {self.name}>"

class Roomie(UserMixin, db.Model):
    __tablename__ = "roomie"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    house_id = db.Column(db.Integer, db.ForeignKey("house.id"))

    password_hash: sqlo.Mapped[Optional[str]] = sqlo.mapped_column(sqla.String(256))

    house: sqlo.Mapped["House"] = sqlo.relationship(back_populates="roomies")

    assigned_chores: sqlo.Mapped[list["Chore"]] = sqlo.relationship(
        back_populates="assigned_roomie"
    )

    reported_issues: sqlo.Mapped[list["Issue"]] = sqlo.relationship(
        back_populates="reporter"
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def get_roomie(self):
        return db.session.get(Roomie, self.id)

    def get_house(self):
        return self.house

    def __repr__(self):
        return f"<Roomie {self.username}>"

class Chore(db.Model):
    __tablename__ = "chore"

    id: sqlo.Mapped[int] = sqlo.mapped_column(primary_key=True)

    title: sqlo.Mapped[str] = sqlo.mapped_column(sqla.String(100), nullable=False)
    description: sqlo.Mapped[Optional[str]] = sqlo.mapped_column(sqla.String(300))
    status: sqlo.Mapped[str] = sqlo.mapped_column(
        sqla.String(20),
        nullable=False,
        default="todo"
    )

    assigned_at: sqlo.Mapped[datetime] = sqlo.mapped_column(
        sqla.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    due_date: sqlo.Mapped[Optional[date]] = sqlo.mapped_column(sqla.Date)

    house_id: sqlo.Mapped[int] = sqlo.mapped_column(
        sqla.ForeignKey("house.id"),
        nullable=False
    )

    assigned_roomie_id: sqlo.Mapped[Optional[int]] = sqlo.mapped_column(
        sqla.ForeignKey("roomie.id")
    )

    house: sqlo.Mapped["House"] = sqlo.relationship(back_populates="chores")

    assigned_roomie: sqlo.Mapped[Optional["Roomie"]] = sqlo.relationship(
        back_populates="assigned_chores"
    )

    def __repr__(self):
        return f"<Chore {self.title}: {self.status}>"


class Supply(db.Model):
    __tablename__ = "supply"

    id: sqlo.Mapped[int] = sqlo.mapped_column(primary_key=True)

    name: sqlo.Mapped[str] = sqlo.mapped_column(sqla.String(100), nullable=False)
    quantity_label: sqlo.Mapped[Optional[str]] = sqlo.mapped_column(sqla.String(50))
    status: sqlo.Mapped[str] = sqlo.mapped_column(
        sqla.String(20),
        nullable=False,
        default="ok"
    )

    house_id: sqlo.Mapped[int] = sqlo.mapped_column(
        sqla.ForeignKey("house.id"),
        nullable=False
    )

    house: sqlo.Mapped["House"] = sqlo.relationship(back_populates="supplies")

    def __repr__(self):
        return f"<Supply {self.name}: {self.status}>"


class Issue(db.Model):
    __tablename__ = "issue"

    id: sqlo.Mapped[int] = sqlo.mapped_column(primary_key=True)

    title: sqlo.Mapped[str] = sqlo.mapped_column(sqla.String(200), nullable=False)
    description: sqlo.Mapped[Optional[str]] = sqlo.mapped_column(sqla.String(500))
    status: sqlo.Mapped[str] = sqlo.mapped_column(
        sqla.String(20),
        nullable=False,
        default="open"
    )
    created_at: sqlo.Mapped[datetime] = sqlo.mapped_column(
        sqla.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    house_id: sqlo.Mapped[int] = sqlo.mapped_column(
        sqla.ForeignKey("house.id"),
        nullable=False
    )

    reporter_id: sqlo.Mapped[Optional[int]] = sqlo.mapped_column(
        sqla.ForeignKey("roomie.id")
    )

    house: sqlo.Mapped["House"] = sqlo.relationship(back_populates="issues")

    reporter: sqlo.Mapped[Optional["Roomie"]] = sqlo.relationship(
        back_populates="reported_issues"
    )

    def __repr__(self):
        return f"<Issue {self.title}: {self.status}>"