from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length

CARD_TYPES = [
    ("ktp", "KTP"),
    ("sim", "SIM"),
    ("employee", "Kartu Karyawan"),
    ("membership", "Membership"),
    ("student", "Kartu Pelajar"),
    ("custom", "Lainnya"),
]

CARD_COLORS = [
    ("indigo", "Indigo"),
    ("emerald", "Emerald"),
    ("slate", "Slate"),
    ("purple", "Purple"),
    ("amber", "Amber"),
]


class CardForm(FlaskForm):
    card_type = SelectField("Jenis Kartu", choices=CARD_TYPES, validators=[DataRequired()])
    holder_name = StringField("Nama Pemilik", validators=[DataRequired(), Length(max=120)])
    identifier = StringField(
        "Nomor / ID",
        validators=[DataRequired(), Length(min=4, max=128)],
        description="Nomor otomatis akan dimasking.",
    )
    issuer = StringField("Penerbit", validators=[Length(max=120)])
    color = SelectField("Tema Kartu", choices=CARD_COLORS, default="indigo")
    notes = TextAreaField("Catatan", validators=[Length(max=500)])
    card_image = FileField(
        "Foto Kartu (opsional)",
        validators=[FileAllowed(["png", "jpg", "jpeg", "webp", "gif"], "Hanya gambar yang diizinkan.")],
    )
    submit = SubmitField("Simpan Kartu")


class CardFilterForm(FlaskForm):
    search = StringField("Cari")
    card_type = SelectField(
        "Filter Jenis",
        choices=[("", "Semua Jenis")] + CARD_TYPES,
        default="",
    )
    submit = SubmitField("Filter")

    class Meta:
        csrf = False
