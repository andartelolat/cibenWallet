from __future__ import annotations

from flask import render_template
from flask_login import current_user, login_required

from models import Card, Document

from . import dashboard_bp


@dashboard_bp.route("/")
@login_required
def overview():
    cards = (
        Card.query.filter_by(user_id=current_user.id)
        .order_by(Card.created_at.desc())
        .limit(6)
        .all()
    )
    documents = (
        Document.query.filter_by(user_id=current_user.id)
        .order_by(Document.created_at.desc())
        .limit(6)
        .all()
    )

    stats = {
        "total_cards": Card.query.filter_by(user_id=current_user.id).count(),
        "total_documents": Document.query.filter_by(user_id=current_user.id).count(),
    }

    return render_template(
        "dashboard/overview.html",
        cards=cards,
        documents=documents,
        stats=stats,
    )
