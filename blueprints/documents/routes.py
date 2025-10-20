from __future__ import annotations

import mimetypes
from pathlib import Path

from flask import (
    abort,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy import or_

from extensions import db
from forms import DocumentFilterForm, DocumentForm, DocumentUpdateForm
from models import Document
from utils import allowed_mime, save_upload

from . import documents_bp


@documents_bp.route("/", methods=["GET"])
@login_required
def list_documents():
    filter_form = DocumentFilterForm(request.args)
    query = Document.query.filter_by(user_id=current_user.id)

    if filter_form.validate():
        if filter_form.search.data:
            pattern = f"%{filter_form.search.data.strip()}%"
            query = query.filter(
                or_(Document.title.ilike(pattern), Document.description.ilike(pattern))
            )
        if filter_form.category.data:
            query = query.filter_by(category=filter_form.category.data)

    documents = query.order_by(Document.created_at.desc()).all()

    return render_template(
        "documents/list.html",
        documents=documents,
        filter_form=filter_form,
        upload_form=DocumentForm(),
    )


@documents_bp.route("/upload", methods=["POST"])
@login_required
def upload_document():
    form = DocumentForm()
    if form.validate_on_submit():
        uploaded_file = form.file.data
        guessed_mime = uploaded_file.mimetype or mimetypes.guess_type(uploaded_file.filename)[0]
        if not guessed_mime or not allowed_mime(guessed_mime, uploaded_file.filename):
            flash("Tipe file tidak diperbolehkan.", "danger")
            return redirect(url_for("documents.list_documents"))

        relative_path = save_upload(uploaded_file, current_user.id, "documents").as_posix()
        document = Document(
            user_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            filename=relative_path,
            mime_type=guessed_mime,
            original_name=uploaded_file.filename,
            thumbnail=relative_path if guessed_mime.startswith("image/") else None,
        )
        db.session.add(document)
        db.session.commit()
        flash("Dokumen berhasil diunggah.", "success")
        return redirect(url_for("documents.list_documents"))

    flash("Periksa kembali formulir dokumen.", "danger")
    return redirect(url_for("documents.list_documents"))


@documents_bp.route("/<int:doc_id>/edit", methods=["GET", "POST"])
@login_required
def edit_document(doc_id: int):
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first_or_404()
    form = DocumentUpdateForm(obj=document)

    if form.validate_on_submit():
        document.title = form.title.data
        document.description = form.description.data
        document.category = form.category.data

        if form.file.data:
            new_file = form.file.data
            guessed_mime = new_file.mimetype or mimetypes.guess_type(new_file.filename)[0]
            if not guessed_mime or not allowed_mime(guessed_mime, new_file.filename):
                flash("Tipe file tidak diperbolehkan.", "danger")
                return redirect(url_for("documents.edit_document", doc_id=doc_id))

            old_path = document.file_path()
            relative_path = save_upload(new_file, current_user.id, "documents").as_posix()
            document.filename = relative_path
            document.mime_type = guessed_mime
            document.original_name = new_file.filename
            document.thumbnail = relative_path if guessed_mime.startswith("image/") else None
            if old_path.exists():
                old_path.unlink()

        db.session.commit()
        flash("Dokumen berhasil diperbarui.", "success")
        return redirect(url_for("documents.list_documents"))

    return render_template("documents/edit.html", form=form, document=document)


@documents_bp.route("/<int:doc_id>/delete", methods=["POST"])
@login_required
def delete_document(doc_id: int):
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first_or_404()
    db.session.delete(document)
    db.session.commit()
    flash("Dokumen dihapus.", "info")
    return redirect(url_for("documents.list_documents"))


@documents_bp.route("/<int:doc_id>/download")
@login_required
def download_document(doc_id: int):
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first_or_404()
    file_path = document.file_path()
    if not file_path.exists():
        abort(404)
    return send_from_directory(
        directory=str(file_path.parent),
        path=file_path.name,
        as_attachment=True,
        download_name=document.original_name,
    )


@documents_bp.route("/<int:doc_id>/preview")
@login_required
def preview_document(doc_id: int):
    document = Document.query.filter_by(id=doc_id, user_id=current_user.id).first_or_404()
    file_path = document.file_path()
    if not file_path.exists():
        abort(404)
    return send_from_directory(
        directory=str(file_path.parent),
        path=file_path.name,
        as_attachment=False,
    )
