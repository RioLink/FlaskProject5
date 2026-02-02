import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "instance", "app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

gamer_game = db.Table(
    "gamer_game",
    db.Column("gamer_id", db.Integer, db.ForeignKey("gamer.id")),
    db.Column("game_id", db.Integer, db.ForeignKey("game.id"))
)

class GameDeveloper(db.Model):
    __tablename__ = "game_developer"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    country = db.Column(db.String(80))

    games = db.relationship("Game", back_populates="developer")

class Game(db.Model):
    __tablename__ = "game"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)

    developer_id = db.Column(db.Integer, db.ForeignKey("game_developer.id"))
    developer = db.relationship("GameDeveloper", back_populates="games")

    genre = db.Column(db.String(80))

    gamers = db.relationship(
        "Gamer",
        secondary=gamer_game,
        back_populates="games"
    )

class Gamer(db.Model):
    __tablename__ = "gamer"

    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(80), nullable=False)

    profile = db.relationship(
        "Profile",
        back_populates="gamer",
        uselist=False,
        cascade="all, delete"
    )

    games = db.relationship(
        "Game",
        secondary=gamer_game,
        back_populates="gamers"
    )
class Profile(db.Model):
    __tablename__ = "profile"

    id = db.Column(db.Integer, primary_key=True)
    level = db.Column(db.Integer)

    gamer_id = db.Column(db.Integer, db.ForeignKey("gamer.id"), unique=True)
    gamer = db.relationship("Gamer", back_populates="profile")

@app.route("/seed")
def seed():
    if GameDeveloper.query.count() > 0:
        return "Seed already done"

    dev1 = GameDeveloper(name="Valve", country="USA")
    dev2 = GameDeveloper(name="CD Projekt", country="Poland")

    g1 = Game(title="Half-Life", genre="FPS", developer=dev1)
    g2 = Game(title="Cyberpunk 2077", genre="RPG", developer=dev2)

    gamer1 = Gamer(nickname="PlayerOne")
    gamer2 = Gamer(nickname="NightCity")

    gamer1.profile = Profile(level=10)
    gamer2.profile = Profile(level=25)

    gamer1.games.extend([g1, g2])
    gamer2.games.append(g2)

    db.session.add_all([dev1, dev2, g1, g2, gamer1, gamer2])
    db.session.commit()

    return "Seed done!"


@app.route("/developers")
def developers():
    devs = GameDeveloper.query.all()
    return render_template("developers.html", devs=devs)

@app.route("/games")
def games():
    games = Game.query.all()
    return render_template("games.html", games=games)

@app.route("/gamers")
def gamers():
    gamers = Gamer.query.all()
    return render_template("gamers.html", gamers=gamers)

if __name__ == "__main__":
    os.makedirs(os.path.join(basedir, "instance"), exist_ok=True)
    app.run(debug=True)
