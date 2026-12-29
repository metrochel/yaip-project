from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from sqlalchemy import event, Engine
import os


basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "../db/projdatabase.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["ASSETS_DIR"] = "../db/assets"
CORS(app)

db = SQLAlchemy(app)



@event.listens_for(Engine, "connect")
def on_connect(dbapi_connection, record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()