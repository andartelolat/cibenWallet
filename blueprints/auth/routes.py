from __future__ import annotations

import requests
from flask import current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from extensions import db
from forms import LoginForm, RegistrationForm
from models import User

from . import auth_bp


@auth_bp.before_app_request
def redirect_authenticated() -> None:
    if (
        current_user.is_authenticated
        and request.endpoint
        and request.endpoint in {"auth.login", "auth.register"}
    ):
        return redirect(url_for("dashboard.overview"))
    return None


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.overview"))

    form = LoginForm()
    if form.validate_on_submit():
        api_url = current_app.config.get(
            "REMOTE_LOGIN_URL",
            "https://au1se187m1.execute-api.us-west-2.amazonaws.com/devs/loginUsers",
        )
        payload = {"username": form.username.data, "password": form.password.data}
        try:
            response = requests.post(api_url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                user_info = data.get("user") if isinstance(data, dict) else None
                username = user_info.get("username") if user_info else form.username.data
                email = user_info.get("email") if user_info else f"{username}@ciben.local"
                name = user_info.get("name") or username

                user = User.query.filter_by(email=email.lower()).first()
                if not user:
                    user = User(email=email.lower(), name=name)
                    user.set_password(form.password.data)
                    db.session.add(user)
                    db.session.commit()

                login_user(user)
                flash("Selamat datang kembali di Ciben Wallet!", "success")
                return redirect(request.args.get("next") or url_for("dashboard.overview"))

            flash("Login gagal. Periksa username atau password.", "danger")
        except requests.RequestException:
            flash("Tidak dapat terhubung ke layanan login. Coba lagi nanti.", "danger")
    return render_template("auth/login.html", form=form, dark_mode_default=True)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.overview"))

    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data.lower()).first():
            flash("Email sudah terdaftar.", "warning")
        else:
            user = User(
                email=form.email.data.lower(),
                name=form.name.data,
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Registrasi berhasil! Silakan login.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html", form=form, dark_mode_default=True)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Anda telah logout.", "info")
    return redirect(url_for("auth.login"))
