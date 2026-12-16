
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    session,
    redirect,
    url_for,
    flash,
    request
)

from backend.database import get_db_connection


maintenance_bp = Blueprint(
    "maintenance",
    __name__,
    url_prefix="/maintenance"
)


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))
        return function(*args, **kwargs)
    return wrapper


@maintenance_bp.route("/", methods=["GET", "POST"])
@login_required
def index():

    connection = get_db_connection()

    try:
        role = session.get("role")
        user_id = session.get("user_id")

        if role not in (
            "admin",
            "property_manager",
            "property_holder",
            "tenant"
        ):
            flash("Access denied.", "error")
            return redirect(url_for("dashboard.index"))

        if request.method == "POST":

            action = request.form.get("action", "create")

            if action == "update":

                request_id = request.form.get("request_id")
                new_status = request.form.get("status")

                if role == "tenant":
                    flash(
                        "Tenants cannot update maintenance status.",
                        "error"
                    )

                elif (
                    not request_id
                    or not request_id.isdigit()
                    or new_status not in (
                        "Open",
                        "In Progress",
                        "Completed"
                    )
                ):
                    flash("Invalid maintenance update.", "error")

                else:
                    update_query = """
                        UPDATE maintenance_requests
                        SET status = ?
                        WHERE request_id = ?
                    """

                    params = [new_status, int(request_id)]

                    if role in ("property_holder", "property_manager"):
                        update_query += """
                            AND apartment_id IN (
                                SELECT a.apartment_id
                                FROM apartments a
                                JOIN buildings b
                                    ON a.building_id = b.building_id
                                WHERE b.manager_id = ?
                            )
                        """
                        params.append(user_id)

                    cursor = connection.execute(
                        update_query,
                        params
                    )

                    connection.commit()

                    if cursor.rowcount:
                        flash(
                            "Maintenance status updated.",
                            "success"
                        )
                    else:
                        flash(
                            "Request not found or access denied.",
                            "error"
                        )

                return redirect(url_for("maintenance.index"))

            # CREATE MAINTENANCE REQUEST

            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            priority = request.form.get("priority", "Medium")

            if not category or not description:
                flash(
                    "Please enter the category and description.",
                    "error"
                )
                return redirect(url_for("maintenance.index"))

            if priority not in ("Low", "Medium", "High"):
                flash("Invalid priority.", "error")
                return redirect(url_for("maintenance.index"))

            if role == "tenant":

                apartment = connection.execute("""
                    SELECT a.apartment_id, b.manager_id
                    FROM leases l
                    JOIN apartments a
                        ON l.apartment_id = a.apartment_id
                    JOIN buildings b
                        ON a.building_id = b.building_id
                    WHERE l.tenant_id = ?
                    AND l.status = 'active'
                    LIMIT 1
                """, (user_id,)).fetchone()

                if not apartment:
                    flash(
                        "An active lease is required to submit a request.",
                        "error"
                    )
                    return redirect(url_for("maintenance.index"))

                apartment_id = apartment["apartment_id"]
                assigned_to = apartment["manager_id"]

            else:

                apartment_id = request.form.get("apartment_id")

                if not apartment_id or not apartment_id.isdigit():
                    flash("Please select a valid apartment.", "error")
                    return redirect(url_for("maintenance.index"))

                apartment = connection.execute("""
                    SELECT a.apartment_id, b.manager_id
                    FROM apartments a
                    JOIN buildings b
                        ON a.building_id = b.building_id
                    WHERE a.apartment_id = ?
                """, (int(apartment_id),)).fetchone()

                if not apartment:
                    flash("Apartment not found.", "error")
                    return redirect(url_for("maintenance.index"))

                if role in ("property_holder", "property_manager"):
                    if apartment["manager_id"] != user_id:
                        flash("You cannot use this apartment.", "error")
                        return redirect(url_for("maintenance.index"))

                apartment_id = apartment["apartment_id"]
                assigned_to = apartment["manager_id"]

            connection.execute("""
                INSERT INTO maintenance_requests (
                    apartment_id,
                    reported_by,
                    assigned_to,
                    category,
                    description,
                    priority,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, 'Open')
            """, (
                apartment_id,
                user_id,
                assigned_to,
                category,
                description,
                priority
            ))

            connection.commit()

            flash(
                "Maintenance request submitted successfully.",
                "success"
            )

            return redirect(url_for("maintenance.index"))

        # FETCH MAINTENANCE REQUESTS

        query = """
            SELECT
                m.*,
                reporter.full_name AS reporter_name,
                a.unit_number,
                b.building_name,
                b.city
            FROM maintenance_requests m
            JOIN apartments a
                ON m.apartment_id = a.apartment_id
            JOIN buildings b
                ON a.building_id = b.building_id
            LEFT JOIN users reporter
                ON m.reported_by = reporter.user_id
        """

        params = []

        if role == "tenant":
            query += """
                WHERE (
                    m.reported_by = ?
                    OR m.apartment_id IN (
                        SELECT apartment_id
                        FROM leases
                        WHERE tenant_id = ?
                        AND status = 'active'
                    )
                )
            """
            params.extend([user_id, user_id])

        elif role in ("property_holder", "property_manager"):
            query += " WHERE b.manager_id = ?"
            params.append(user_id)

        query += " ORDER BY m.created_at DESC"

        requests_list = connection.execute(
            query,
            params
        ).fetchall()

        # APARTMENT OPTIONS

        apartments = []

        if role != "tenant":

            apartment_query = """
                SELECT
                    a.apartment_id,
                    a.unit_number,
                    b.building_name
                FROM apartments a
                JOIN buildings b
                    ON a.building_id = b.building_id
            """

            apartment_params = []

            if role in ("property_holder", "property_manager"):
                apartment_query += " WHERE b.manager_id = ?"
                apartment_params.append(user_id)

            apartment_query += " ORDER BY b.building_name, a.unit_number"

            apartments = connection.execute(
                apartment_query,
                apartment_params
            ).fetchall()

        summary = {
            "total": len(requests_list),
            "open": sum(
                1 for item in requests_list
                if item["status"] == "Open"
            ),
            "in_progress": sum(
                1 for item in requests_list
                if item["status"] == "In Progress"
            ),
            "completed": sum(
                1 for item in requests_list
                if item["status"] == "Completed"
            )
        }

        return render_template(
            "maintenance.html",
            requests=requests_list,
            apartments=apartments,
            summary=summary,
            role=role,
            name=session.get("full_name")
        )

    finally:
        connection.close()
