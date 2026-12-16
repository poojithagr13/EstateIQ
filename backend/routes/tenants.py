
from functools import wraps
from datetime import date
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

tenants_bp = Blueprint("tenants", __name__)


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
                "You do not have permission to manage tenants.",
                "error"
            )
            return redirect(url_for("dashboard.index"))

        return function(*args, **kwargs)

    return wrapper


@tenants_bp.route("/tenants", methods=["GET", "POST"])
@login_required
def index():

    connection = get_db_connection()
    role = session.get("role")
    user_id = session.get("user_id")

    if request.method == "POST":

        try:
            tenant_id = int(request.form.get("tenant_id", ""))
            apartment_id = int(request.form.get("apartment_id", ""))

            start_date = request.form.get(
                "start_date", ""
            ).strip()

            end_date = request.form.get(
                "end_date", ""
            ).strip() or None

            monthly_rent = float(
                request.form.get("monthly_rent", "")
            )

            security_deposit = float(
                request.form.get("security_deposit", "0")
            )

            if not start_date:
                raise ValueError(
                    "Please select a lease start date."
                )

            try:
                start = date.fromisoformat(start_date)

                if end_date:
                    end = date.fromisoformat(end_date)

                    if end < start:
                        raise ValueError(
                            "Lease end date cannot be before the start date."
                        )

            except ValueError:
                raise ValueError(
                    "Please enter valid lease dates."
                )

            if not math.isfinite(monthly_rent):
                raise ValueError("Enter a valid monthly rent.")

            if not math.isfinite(security_deposit):
                raise ValueError("Enter a valid security deposit.")

            if monthly_rent <= 0 or security_deposit < 0:
                raise ValueError(
                    "Enter valid rent and deposit amounts."
                )

            # Begin a transaction before checking availability.
            connection.execute("BEGIN IMMEDIATE")

            # Verify that the account has the tenant role.
            tenant = connection.execute("""
                SELECT u.user_id
                FROM users u
                JOIN user_roles ur
                ON u.user_id = ur.user_id
                WHERE u.user_id = ?
                AND ur.role = 'tenant'
                AND u.is_active = 1
            """, (tenant_id,)).fetchone()

            if not tenant:
                raise ValueError(
                    "Please select a valid registered tenant."
                )

            # Prevent multiple active leases for one tenant.
            active_lease = connection.execute("""
                SELECT lease_id
                FROM leases
                WHERE tenant_id = ?
                AND status = 'active'
            """, (tenant_id,)).fetchone()

            if active_lease:
                raise ValueError(
                    "This tenant already has an active lease."
                )

            # Verify apartment access and availability.
            if role == "property_holder":

                apartment = connection.execute("""
                    SELECT a.apartment_id
                    FROM apartments a
                    JOIN buildings b
                    ON a.building_id = b.building_id
                    WHERE a.apartment_id = ?
                    AND b.manager_id = ?
                    AND a.status = 'vacant'
                """, (apartment_id, user_id)).fetchone()

            else:

                apartment = connection.execute("""
                    SELECT apartment_id
                    FROM apartments
                    WHERE apartment_id = ?
                    AND status = 'vacant'
                """, (apartment_id,)).fetchone()

            if not apartment:
                raise ValueError(
                    "Select a vacant apartment belonging to your property."
                )

            # Create lease.
            connection.execute("""
                INSERT INTO leases (
                    apartment_id,
                    tenant_id,
                    start_date,
                    end_date,
                    monthly_rent,
                    security_deposit,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, 'active')
            """, (
                apartment_id,
                tenant_id,
                start_date,
                end_date,
                monthly_rent,
                security_deposit
            ))

            # Mark apartment occupied.
            update_result = connection.execute("""
                UPDATE apartments
                SET status = 'occupied'
                WHERE apartment_id = ?
                AND status = 'vacant'
            """, (apartment_id,))

            if update_result.rowcount != 1:
                raise ValueError(
                    "This apartment is no longer available."
                )

            connection.commit()

            flash(
                "Lease created successfully for the existing tenant account!",
                "success"
            )

        except ValueError as error:
            connection.rollback()
            flash(str(error), "error")

        except Exception:
            connection.rollback()
            flash(
                "Could not create the lease. Please check the details.",
                "error"
            )

        finally:
            connection.close()

        return redirect(url_for("tenants.index"))

    try:

        # Existing tenant accounts without active leases.
        available_tenants = connection.execute("""
            SELECT u.user_id, u.full_name, u.email
            FROM users u

            JOIN user_roles ur
            ON u.user_id = ur.user_id

            WHERE ur.role = 'tenant'
            AND u.is_active = 1

            AND NOT EXISTS (
                SELECT 1
                FROM leases l
                WHERE l.tenant_id = u.user_id
                AND l.status = 'active'
            )

            ORDER BY u.full_name
        """).fetchall()

        if role == "property_holder":

            apartments = connection.execute("""
                SELECT
                    a.apartment_id,
                    a.unit_number,
                    a.building_id,
                    b.building_name

                FROM apartments a

                JOIN buildings b
                ON a.building_id = b.building_id

                WHERE a.status = 'vacant'
                AND b.manager_id = ?

                ORDER BY b.building_name, a.unit_number
            """, (user_id,)).fetchall()

            tenants = connection.execute("""
                SELECT
                    u.user_id,
                    u.full_name,
                    u.email,
                    l.start_date,
                    l.end_date,
                    l.monthly_rent,
                    l.security_deposit,
                    l.status,
                    a.unit_number,
                    b.building_name

                FROM users u

                JOIN leases l
                ON u.user_id = l.tenant_id

                JOIN apartments a
                ON l.apartment_id = a.apartment_id

                JOIN buildings b
                ON a.building_id = b.building_id

                WHERE b.manager_id = ?

                ORDER BY l.lease_id DESC
            """, (user_id,)).fetchall()

        else:

            apartments = connection.execute("""
                SELECT
                    a.apartment_id,
                    a.unit_number,
                    a.building_id,
                    b.building_name

                FROM apartments a

                JOIN buildings b
                ON a.building_id = b.building_id

                WHERE a.status = 'vacant'

                ORDER BY b.building_name, a.unit_number
            """).fetchall()

            tenants = connection.execute("""
                SELECT
                    u.user_id,
                    u.full_name,
                    u.email,
                    l.start_date,
                    l.end_date,
                    l.monthly_rent,
                    l.security_deposit,
                    l.status,
                    a.unit_number,
                    b.building_name

                FROM users u

                JOIN leases l
                ON u.user_id = l.tenant_id

                JOIN apartments a
                ON l.apartment_id = a.apartment_id

                JOIN buildings b
                ON a.building_id = b.building_id

                ORDER BY l.lease_id DESC
            """).fetchall()

    finally:
        connection.close()

    return render_template(
        "tenants.html",
        apartments=apartments,
        available_tenants=available_tenants,
        tenants=tenants,
        role=role
    )
