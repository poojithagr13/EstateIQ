
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from backend.database import get_db_connection

properties_bp = Blueprint("properties", __name__)


def property_access_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))

        if session.get("role") not in (
            "admin",
            "property_manager",
            "property_holder"
        ):
            flash(
                "You do not have permission to access property management.",
                "error"
            )
            return redirect(url_for("dashboard.index"))

        return function(*args, **kwargs)

    return wrapper


@properties_bp.route("/properties", methods=["GET", "POST"])
@property_access_required
def index():

    role = session.get("role")
    user_id = session.get("user_id")

    connection = get_db_connection()

    if request.method == "POST":

        try:
            building_name = request.form.get(
                "building_name", ""
            ).strip()

            address = request.form.get("address", "").strip()
            city = request.form.get("city", "").strip()
            state = request.form.get("state", "").strip()
            pincode = request.form.get("pincode", "").strip()

            property_type = request.form.get(
                "property_type", ""
            ).strip()

            total_floors = int(
                request.form.get("total_floors", "1")
            )

            if not all([
                building_name,
                address,
                city,
                state
            ]):
                raise ValueError(
                    "Please complete all required building details."
                )

            if total_floors < 1:
                raise ValueError(
                    "Number of floors must be at least 1."
                )

            connection.execute("""
                INSERT INTO buildings (
                    building_name,
                    address,
                    city,
                    state,
                    pincode,
                    property_type,
                    total_floors,
                    manager_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                building_name,
                address,
                city,
                state,
                pincode,
                property_type,
                total_floors,
                user_id
            ))

            connection.commit()

            flash("Building added successfully!", "success")

        except ValueError as error:
            connection.rollback()
            flash(str(error), "error")

        except Exception:
            connection.rollback()
            flash(
                "Unable to add building. Please check the details.",
                "error"
            )

        finally:
            connection.close()

        return redirect(url_for("properties.index"))

    try:

        if role == "property_holder":

            buildings = connection.execute("""
                SELECT
                    b.*,
                    COUNT(a.apartment_id) AS apartment_count

                FROM buildings b

                LEFT JOIN apartments a
                ON b.building_id = a.building_id

                WHERE b.manager_id = ?

                GROUP BY b.building_id

                ORDER BY b.building_id DESC

            """, (user_id,)).fetchall()

        else:

            buildings = connection.execute("""
                SELECT
                    b.*,
                    COUNT(a.apartment_id) AS apartment_count

                FROM buildings b

                LEFT JOIN apartments a
                ON b.building_id = a.building_id

                GROUP BY b.building_id

                ORDER BY b.building_id DESC

            """).fetchall()

    finally:
        connection.close()

    return render_template(
        "properties.html",
        buildings=buildings,
        role=role
    )
