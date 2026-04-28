import sqlalchemy as sqla
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login = LoginManager()


def create_app():
    app = Flask(__name__, static_folder="images", static_url_path="/images")
    app.config["SECRET_KEY"] = "dev-key"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///househub.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login.init_app(app)

    from app.main import main_blueprint
    app.register_blueprint(main_blueprint)

    with app.app_context():
        from app.main.models import House, Roomie, Chore, Supply, Issue
        db.create_all()

        existing_house = db.session.scalar(
            sqla.select(House).where(House.code == "apt101")
        )

        if existing_house is None:
            house = House(name="Boynton Apartment", code="apt101")

            marc = Roomie(username="marc", house=house, password_hash="dummy")
            alex = Roomie(username="alex", house=house, password_hash="dummy")

            chore1 = Chore(title="Dishes", status="in_progress", house=house, assigned_roomie=marc)
            chore2 = Chore(title="Trash", status="in_progress", house=house, assigned_roomie=alex)
            chore3 = Chore(title="Cleaning", status="in_progress", house=house, assigned_roomie=marc)
            chore4 = Chore(title="Replace Light In Kitchen", status="in_progress", house=house, assigned_roomie=alex)

            supply1 = Supply(name="Toilet Paper", status="low", house=house)
            supply2 = Supply(name="Dish Soap", status="ok", house=house)
            supply3 = Supply(name="Trash Bags", status="out", house=house)

            issue1 = Issue(
                title="Leak under kitchen sink",
                description="Water dripping after the dishwasher runs. Put a bucket under it for now.",
                status="open",
                house=house,
                reporter=alex,
            )

            db.session.add_all([
                house, marc, alex,
                chore1, chore2, chore3, chore4,
                supply1, supply2, supply3,
                issue1,
            ])
            db.session.commit()

    return app