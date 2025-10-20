from __future__ import annotations

from datetime import datetime
from pathlib import Path

from sqlalchemy import event

from extensions import db


class Card(db.Model):
    __tablename__ = "cards"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    card_type = db.Column(db.String(50), nullable=False)
    holder_name = db.Column(db.String(120), nullable=False)
    identifier = db.Column(db.String(128), nullable=False)
    issuer = db.Column(db.String(120))
    color = db.Column(db.String(30), default="indigo")
    notes = db.Column(db.Text)
    card_image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", back_populates="cards")

    def masked_identifier(self) -> str:
        if len(self.identifier) <= 4:
            return self.identifier
        return f"{'*' * (len(self.identifier) - 4)}{self.identifier[-4:]}"

    def image_path(self) -> Path | None:
        if not self.card_image:
            return None
        from flask import current_app

        base = Path(current_app.config["UPLOAD_FOLDER"])
        return base / self.card_image


class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), default="other", nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    mime_type = db.Column(db.String(100), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    thumbnail = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship("User", back_populates="documents")

    def file_path(self) -> Path:
        from flask import current_app

        base = Path(current_app.config["UPLOAD_FOLDER"])
        return base / self.filename

    def is_pdf(self) -> bool:
        return self.mime_type == "application/pdf"

    def file_icon(self) -> str:
        if self.is_pdf():
            return "pdf"
        if self.mime_type.startswith("image/"):
            return "image"
        return "file"


@event.listens_for(Document, "after_delete")
def delete_document_file(mapper, connection, target: Document) -> None:  # type: ignore[override]
    path = target.file_path()
    if path.exists():
        path.unlink()


@event.listens_for(Card, "after_delete")
def delete_card_image(mapper, connection, target: Card) -> None:  # type: ignore[override]
    path = target.image_path()
    if path and path.exists():
        path.unlink()
