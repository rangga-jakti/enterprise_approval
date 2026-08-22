"""
Flask extensions — diinisialisasi tanpa app (Application Factory pattern).
Import dari sini, bukan langsung dari flask_xxx, untuk menghindari circular import.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_mail import Mail

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
mail = Mail()
