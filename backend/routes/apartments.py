
from functools import wraps
import math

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

apartments_bp = Blueprint("apartments", __name__)


def login_required(function):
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
                "You do not have permission to access apartment management.",
                "error"
            )
            return redirect(url_for("dashboard.index"))

        return function(*args, **kwargs)

    return wrapper


@apartments_bp.route("/apartments", methods=["GET", "POST"])
@login_required
def index():

    connection = get_db_connection()
    role = session.get("role")
    user_id = session.get("user_id")

    if request.method == "POST":

        try:
            building_id = int(request.form.get("building_id", ""))
            unit_number = request.form.get(
                "unit_number", ""
            ).strip()

            floor_number = int(
                request.form.get("floor_number", "")
            )

            bedrooms = int(request.form.get("bedrooms", ""))
            bathrooms = int(request.form.get("bathrooms", ""))

            area_sqft = float(
                request.form.get("area_sqft", "")
            )

            furnishing = request.form.get(
                "furnishing", ""
            ).strip()

            status = request.form.get("status", "vacant").strip()

            monthly_rent_text = request.form.get(
                "monthly_rent", ""
            ).strip()

            selling_price_text = request.form.get(
                "selling_price", ""
            ).strip()

            monthly_rent = (
                float(monthly_rent_text)
                if monthly_rent_text else None
            )

            selling_price = (
                float(selling_price_text)
                if selling_price_text else None
            )

            numeric_values = [
                area_sqft,
                monthly_rent,
                selling_price
            ]

            for value in numeric_values:
                if value is not None and not math.isfinite(value):
                    raise ValueError("Enter valid numeric values.")

            if role == "property_holder":

                building = connection.execute("""
                    SELECT total_floors
                    FROM buildings
                    WHERE building_id = ?
                    AND manager_id = ?
                """, (building_id, user_id)).fetchone()

            else:

                building = connection.execute("""
                    SELECT total_floors
                    FROM buildings
                    WHERE building_id = ?
                """, (building_id,)).fetchone()

            if not building:
                raise ValueError(
                    "You cannot add apartments to this building."
                )

            if not unit_number:
                raise ValueError("Unit number is required.")

            if floor_number < 1 or floor_number > building["total_floors"]:
                raise ValueError(
                    "Floor number must be within the building's floor range."
                )

            if bedrooms < 0 or bathrooms < 0 or area_sqft <= 0:
                raise ValueError(
                    "Enter valid apartment measurements."
                )

            if status not in (
                "vacant",
                "occupied",
                "maintenance"
            ):
                raise ValueError("Invalid apartment status.")

            if monthly_rent is not None and monthly_rent < 0:
                raise ValueError("Monthly rent cannot be negative.")

            if selling_price is not None and selling_price < 0:
                raise ValueError("Selling price cannot be negative.")

            duplicate = connection.execute("""
                SELECT apartment_id
                FROM apartments
                WHERE building_id = ?
                AND unit_number = ?
            """, (building_id, unit_number)).fetchone()

            if duplicate:
                raise ValueError(
                    "This unit number already exists in the building."
                )

            connection.execute("""
                INSERT INTO apartments (
                    building_id,
                    unit_number,
                    floor_number,
                    bedrooms,
                    bathrooms,
                    area_sqft,
                    furnishing,
                    status,
                    monthly_rent,
                    selling_price
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                building_id,
                unit_number,
                floor_number,
                bedrooms,
                bathrooms,
                area_sqft,
                furnishing,
                status,
                monthly_rent,
                selling_price
            ))

            connection.commit()

            flash("Apartment added successfully!", "success")

        except ValueError as error:
            connection.rollback()
            flash(str(error), "error")

        except Exception:
            connection.rollback()
            flash(
                "Could not add apartment. Please check the details.",
                "error"
            )

        finally:
            connection.close()

        return redirect(url_for("apartments.index"))

    try:

        if role == "property_holder":

            buildings = connection.execute("""
                SELECT building_id, building_name, total_floors
                FROM buildings
                WHERE manager_id = ?
                ORDER BY building_name
            """, (user_id,)).fetchall()

            apartments = connection.execute("""
                SELECT a.*, b.building_name
                FROM apartments a
                JOIN buildings b
                ON a.building_id = b.building_id
                WHERE b.manager_id = ?
                ORDER BY a.apartment_id DESC
            """, (user_id,)).fetchall()

        else:

            buildings = connection.execute("""
                SELECT building_id, building_name, total_floors
                FROM buildings
                ORDER BY building_name
            """).fetchall()

            apartments = connection.execute("""
                SELECT a.*, b.building_name
                FROM apartments a
                JOIN buildings b
                ON a.building_id = b.building_id
                ORDER BY a.apartment_id DESC
            """).fetchall()

    finally:
        connection.close()

    return render_template(
        "apartments.html",
        buildings=buildings,
        apartments=apartments,
        role=role
    )
