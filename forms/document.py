from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length

ALLOWED_EXTENSIONS = [
    "pdf",
    "png",
    "jpg",
    "jpeg",
    "gif",
    "webp",
    "bmp",
    "svg",
]

ALLOWED_LABELS = [
    ("identity", "Identitas"),
    ("contract", "Kontrak"),
    ("invoice", "Invoice"),
    ("certificate", "Sertifikat"),
    ("other", "Lainnya"),
]


class DocumentForm(FlaskForm):
    title = StringField("Judul Dokumen", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Deskripsi", validators=[Length(max=500)])
    category = SelectField("Kategori", choices=ALLOWED_LABELS, default="identity")
    file = FileField(
        "File Dokumen",
        validators=[
            FileRequired("Pilih file untuk diunggah."),
            FileAllowed(ALLOWED_EXTENSIONS, message="Format file tidak diizinkan."),
        ],
    )
    submit = SubmitField("Simpan Dokumen")


class DocumentFilterForm(FlaskForm):
    search = StringField("Cari")
    category = SelectField(
        "Kategori",
        choices=[("", "Semua Kategori")] + ALLOWED_LABELS,
        default="",
    )
    submit = SubmitField("Filter")

    class Meta:
        csrf = False


class DocumentUpdateForm(FlaskForm):
    title = StringField("Judul Dokumen", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Deskripsi", validators=[Length(max=500)])
    category = SelectField("Kategori", choices=ALLOWED_LABELS, default="identity")
    file = FileField(
        "Ganti File (opsional)",
        validators=[
            FileAllowed(ALLOWED_EXTENSIONS, message="Format file tidak diizinkan."),
        ],
    )
    submit = SubmitField("Perbarui Dokumen")
