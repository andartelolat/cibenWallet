from flask import Blueprint

cards_bp = Blueprint("cards", __name__, url_prefix="/cards")

from . import routes  # noqa: E402,F401
