
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import sqlite3

from backend.database import get_db_connection


auth_bp = Blueprint("auth", __name__)


# =========================================
# ROLE CONFIGURATION
# =========================================

ALLOWED_REGISTRATION_ROLES = {
    "tenant",
    "property_holder"
}

ALLOWED_ROLES = {
    "admin",
    "property_manager",
    "tenant",
    "property_holder"
}

SELF_ASSIGNABLE_ROLES = {
    "admin",
    "property_manager",
    "tenant",
    "property_holder"
}

# COLLEGE DEMONSTRATION MODE
DEMO_ROLES = [
    "admin",
    "property_manager",
    "property_holder",
    "tenant"
]


# =========================================
# REGISTER
# =========================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip()

        if not full_name or not email or not password or not role:
            flash("Please complete all fields.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        if role not in ALLOWED_REGISTRATION_ROLES:
            flash("Please select a valid account type.", "error")
            return redirect(url_for("auth.register"))

        connection = get_db_connection()

        try:
            password_hash = generate_password_hash(password)

            cursor = connection.execute(
                """
                INSERT INTO users
                (full_name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (full_name, email, password_hash, role)
            )

            user_id = cursor.lastrowid

            # Assign all four demonstration roles
            for demo_role in DEMO_ROLES:
                connection.execute(
                    """
                    INSERT OR IGNORE INTO user_roles
                    (user_id, role)
                    VALUES (?, ?)
                    """,
                    (user_id, demo_role)
                )

            connection.commit()

            flash(
                "Account created successfully! Please sign in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except sqlite3.IntegrityError:
            connection.rollback()
            flash("This email is already registered.", "error")

        finally:
            connection.close()

    return render_template("register.html")


# =========================================
# LOGIN
# =========================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter your email and password.", "error")
            return redirect(url_for("auth.login"))

        connection = get_db_connection()

        try:

            user = connection.execute(
                """
                SELECT *
                FROM users
                WHERE email = ? AND is_active = 1
                """,
                (email,)
            ).fetchone()

            if not user or not check_password_hash(
                user["password_hash"], password
            ):
                flash("Invalid email or password.", "error")
                return redirect(url_for("auth.login"))

            # Assign all four roles to every account
            # COLLEGE DEMONSTRATION MODE ONLY

            for role in DEMO_ROLES:
                connection.execute(
                    """
                    INSERT OR IGNORE INTO user_roles
                    (user_id, role)
                    VALUES (?, ?)
                    """,
                    (user["user_id"], role)
                )

            connection.commit()

            roles = connection.execute(
                """
                SELECT role
                FROM user_roles
                WHERE user_id = ?
                ORDER BY role
                """,
                (user["user_id"],)
            ).fetchall()

            available_roles = [
                item["role"]
                for item in roles
                if item["role"] in ALLOWED_ROLES
            ]

            if not available_roles:
                flash(
                    "No roles are assigned to this account.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            session.clear()

            session["pending_user_id"] = user["user_id"]
            session["pending_full_name"] = user["full_name"]

            return render_template(
                "select_role.html",
                name=user["full_name"],
                roles=available_roles
            )

        finally:
            connection.close()

    return render_template("login.html")


# =========================================
# SELECT ROLE
# =========================================

@auth_bp.route("/select-role", methods=["POST"])
def select_role():

    user_id = session.get("pending_user_id")

    if not user_id:
        flash("Please sign in again.", "error")
        return redirect(url_for("auth.login"))

    selected_role = request.form.get("role", "").strip()

    connection = get_db_connection()

    try:

        user = connection.execute(
            """
            SELECT user_id, full_name
            FROM users
            WHERE user_id = ? AND is_active = 1
            """,
            (user_id,)
        ).fetchone()

        assigned_role = connection.execute(
            """
            SELECT role
            FROM user_roles
            WHERE user_id = ? AND role = ?
            """,
            (user_id, selected_role)
        ).fetchone()

        if not user or not assigned_role:
            session.clear()
            flash("Invalid role selection. Please sign in again.", "error")
            return redirect(url_for("auth.login"))

        session.clear()

        session["user_id"] = user["user_id"]
        session["full_name"] = user["full_name"]
        session["role"] = selected_role

        return redirect(url_for("dashboard.index"))

    finally:
        connection.close()


# =========================================
# MY ACCOUNT AND ROLES
# =========================================

@auth_bp.route("/account/roles")
@auth_bp.route("/account/roles", endpoint="account_roles")
def manage_roles():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    connection = get_db_connection()

    try:

        roles = connection.execute(
            """
            SELECT role
            FROM user_roles
            WHERE user_id = ?
            ORDER BY role
            """,
            (session["user_id"],)
        ).fetchall()

        return render_template(
            "account_roles.html",
            name=session.get("full_name"),
            roles=[item["role"] for item in roles],
            current_role=session.get("role")
        )

    finally:
        connection.close()


# =========================================
# ADD ROLE TO EXISTING ACCOUNT
# =========================================

@auth_bp.route("/account/add-role", methods=["POST"])
def add_role():

    user_id = (
        session.get("user_id")
        or session.get("pending_user_id")
    )

    if not user_id:
        flash("Please sign in first.", "error")
        return redirect(url_for("auth.login"))

    new_role = request.form.get("role", "").strip()

    if new_role not in SELF_ASSIGNABLE_ROLES:
        flash(
            "This role requires authorized assignment.",
            "error"
        )

        if session.get("pending_user_id"):
            return redirect(url_for("auth.login"))

        return redirect(url_for("auth.manage_roles"))

    connection = get_db_connection()

    try:

        user = connection.execute(
            """
            SELECT user_id, full_name
            FROM users
            WHERE user_id = ? AND is_active = 1
            """,
            (user_id,)
        ).fetchone()

        if not user:
            session.clear()
            flash("Account not found. Please sign in again.", "error")
            return redirect(url_for("auth.login"))

        connection.execute(
            """
            INSERT OR IGNORE INTO user_roles (user_id, role)
            VALUES (?, ?)
            """,
            (user_id, new_role)
        )

        connection.commit()

        if session.get("pending_user_id") == user_id:

            roles = connection.execute(
                """
                SELECT role
                FROM user_roles
                WHERE user_id = ?
                ORDER BY role
                """,
                (user_id,)
            ).fetchall()

            available_roles = [
                item["role"]
                for item in roles
                if item["role"] in ALLOWED_ROLES
            ]

            return render_template(
                "select_role.html",
                name=user["full_name"],
                roles=available_roles
            )

        flash("Role added successfully to your account!", "success")

        return redirect(url_for("auth.manage_roles"))

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# =========================================
# SWITCH ROLE
# =========================================

@auth_bp.route("/account/switch-role", methods=["POST"])
def switch_role():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    selected_role = request.form.get("role", "").strip()

    if selected_role not in ALLOWED_ROLES:
        flash("Invalid role selected.", "error")
        return redirect(url_for("auth.manage_roles"))

    connection = get_db_connection()

    try:

        assigned_role = connection.execute(
            """
            SELECT role
            FROM user_roles
            WHERE user_id = ? AND role = ?
            """,
            (session["user_id"], selected_role)
        ).fetchone()

        if not assigned_role:
            flash(
                "This role is not assigned to your account.",
                "error"
            )
            return redirect(url_for("auth.manage_roles"))

        session["role"] = selected_role

        return redirect(url_for("dashboard.index"))

    finally:
        connection.close()


# =========================================
# LOGOUT
# =========================================

@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))
