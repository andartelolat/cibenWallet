from __future__ import annotations

from flask import abort, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from extensions import db
from forms import CardFilterForm, CardForm
from models import Card
from utils import allowed_mime, save_upload

from . import cards_bp


@cards_bp.route("/", methods=["GET"])
@login_required
def list_cards():
    form = CardFilterForm(request.args)
    query = Card.query.filter_by(user_id=current_user.id)

    if form.validate():
        if form.search.data:
            pattern = f"%{form.search.data.strip()}%"
            query = query.filter(
                or_(Card.holder_name.ilike(pattern), Card.identifier.ilike(pattern))
            )
        if form.card_type.data:
            query = query.filter_by(card_type=form.card_type.data)

    cards = query.order_by(Card.created_at.desc()).all()

    return render_template(
        "cards/list.html",
        cards=cards,
        filter_form=form,
        card_form=CardForm(),
    )


@cards_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_card():
    form = CardForm()
    if form.validate_on_submit():
        image_path = None
        if form.card_image.data:
            file = form.card_image.data
            mimetype = file.mimetype or ""
            if not mimetype.startswith("image/") or not allowed_mime(mimetype, file.filename or ""):
                flash("Foto kartu harus berupa gambar yang valid.", "danger")
                return redirect(url_for("cards.list_cards"))
            image_path = save_upload(file, current_user.id, "cards").as_posix()

        card = Card(
            user_id=current_user.id,
            card_type=form.card_type.data,
            holder_name=form.holder_name.data,
            identifier=form.identifier.data.replace(" ", ""),
            issuer=form.issuer.data,
            color=form.color.data,
            notes=form.notes.data,
            card_image=image_path,
        )
        db.session.add(card)
        db.session.commit()
        flash("Kartu berhasil disimpan.", "success")
        return redirect(url_for("cards.list_cards"))

    flash("Periksa kembali formulir kartu.", "danger")
    return redirect(url_for("cards.list_cards"))


@cards_bp.route("/<int:card_id>/edit", methods=["GET", "POST"])
@login_required
def edit_card(card_id: int):
    card = Card.query.filter_by(id=card_id, user_id=current_user.id).first_or_404()
    form = CardForm(obj=card)
    if form.validate_on_submit():
        new_image_path = card.card_image
        if form.card_image.data:
            file = form.card_image.data
            mimetype = file.mimetype or ""
            if not mimetype.startswith("image/") or not allowed_mime(mimetype, file.filename or ""):
                flash("Foto kartu harus berupa gambar yang valid.", "danger")
                return redirect(url_for("cards.edit_card", card_id=card_id))
            new_path = save_upload(file, current_user.id, "cards").as_posix()
            old_path = card.image_path()
            if old_path and old_path.exists():
                old_path.unlink()
            new_image_path = new_path

        form.populate_obj(card)
        card.identifier = form.identifier.data.replace(" ", "")
        card.card_image = new_image_path
        db.session.commit()
        flash("Kartu berhasil diperbarui.", "success")
        return redirect(url_for("cards.list_cards"))
    return render_template("cards/edit.html", form=form, card=card)


@cards_bp.route("/<int:card_id>/delete", methods=["POST"])
@login_required
def delete_card(card_id: int):
    card = Card.query.filter_by(id=card_id, user_id=current_user.id).first_or_404()
    db.session.delete(card)
    db.session.commit()
    flash("Kartu dihapus.", "info")
    return redirect(url_for("cards.list_cards"))


@cards_bp.route("/<int:card_id>/image")
@login_required
def card_image(card_id: int):
    card = Card.query.filter_by(id=card_id, user_id=current_user.id).first_or_404()
    if not card.card_image:
        abort(404)
    path = card.image_path()
    if not path or not path.exists():
        abort(404)
    return send_from_directory(directory=str(path.parent), path=path.name, as_attachment=False)
