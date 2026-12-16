
from functools import wraps

from flask import (
    Blueprint, session, redirect, url_for,
    flash, render_template, abort
)

from backend.database import get_db_connection

dashboard_bp = Blueprint("dashboard", __name__)


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))
        return function(*args, **kwargs)
    return wrapper


@dashboard_bp.route("/dashboard")
@login_required
def index():

    role = session.get("role")
    user_id = session.get("user_id")
    name = session.get("full_name")

    connection = get_db_connection()

    try:

        # PROPERTY HOLDER DASHBOARD
        if role == "property_holder":

            stats = connection.execute("""
                SELECT
                    COUNT(DISTINCT b.building_id) AS property_count,
                    COUNT(DISTINCT a.apartment_id) AS apartment_count,

                    COUNT(DISTINCT CASE
                        WHEN a.status = 'occupied'
                        THEN a.apartment_id END
                    ) AS occupied_count,

                    COUNT(DISTINCT CASE
                        WHEN a.status = 'vacant'
                        THEN a.apartment_id END
                    ) AS vacant_count,

                    COUNT(DISTINCT l.tenant_id) AS tenant_count,

                    COALESCE(SUM(DISTINCT
                        CASE WHEN l.status = 'active'
                        THEN l.monthly_rent END
                    ), 0) AS monthly_income

                FROM buildings b
                LEFT JOIN apartments a
                    ON b.building_id = a.building_id
                LEFT JOIN leases l
                    ON a.apartment_id = l.apartment_id
                    AND l.status = 'active'
                WHERE b.manager_id = ?
            """, (user_id,)).fetchone()

            # PROPERTY CARDS WITH ACTUAL COUNTS AND INCOME
            properties = connection.execute("""
                SELECT
                    b.*,

                    (
                        SELECT COUNT(*)
                        FROM apartments a
                        WHERE a.building_id = b.building_id
                    ) AS apartment_count,

                    (
                        SELECT COALESCE(SUM(l.monthly_rent), 0)
                        FROM leases l
                        JOIN apartments a
                            ON a.apartment_id = l.apartment_id
                        WHERE a.building_id = b.building_id
                        AND l.status = 'active'
                    ) AS monthly_income

                FROM buildings b
                WHERE b.manager_id = ?
                ORDER BY b.building_id DESC
            """, (user_id,)).fetchall()

            apartments = connection.execute("""
                SELECT
                    a.*,
                    b.building_name,
                    b.city
                FROM apartments a
                JOIN buildings b
                    ON a.building_id = b.building_id
                WHERE b.manager_id = ?
                ORDER BY b.building_name, a.unit_number
            """, (user_id,)).fetchall()

            tenants = connection.execute("""
                SELECT
                    u.user_id,
                    u.full_name,
                    u.email,
                    a.unit_number,
                    b.building_name,
                    l.monthly_rent,
                    l.start_date,
                    l.end_date
                FROM leases l
                JOIN users u
                    ON l.tenant_id = u.user_id
                JOIN apartments a
                    ON l.apartment_id = a.apartment_id
                JOIN buildings b
                    ON a.building_id = b.building_id
                WHERE l.status = 'active'
                AND b.manager_id = ?
                ORDER BY u.full_name
            """, (user_id,)).fetchall()

            leases = connection.execute("""
                SELECT
                    l.*,
                    u.full_name AS tenant_name,
                    u.email,
                    a.unit_number,
                    b.building_name,
                    b.city
                FROM leases l
                JOIN users u
                    ON l.tenant_id = u.user_id
                JOIN apartments a
                    ON l.apartment_id = a.apartment_id
                JOIN buildings b
                    ON a.building_id = b.building_id
                WHERE b.manager_id = ?
                ORDER BY l.lease_id DESC
            """, (user_id,)).fetchall()

            return render_template(
                "property_holder_dashboard.html",
                name=name,
                stats=stats,
                properties=properties,
                apartments=apartments,
                active_tenants=tenants,
                leases=leases,
                role=role
            )

        # TENANT DASHBOARD
        if role == "tenant":

            tenant_lease = connection.execute("""
                SELECT
                    l.*,
                    a.unit_number,
                    a.floor_number,
                    a.bedrooms,
                    a.bathrooms,
                    a.area_sqft,
                    a.furnishing,
                    a.status AS apartment_status,
                    b.building_name,
                    b.address,
                    b.city,
                    b.state,
                    b.pincode,
                    b.property_type
                FROM leases l
                JOIN apartments a
                    ON l.apartment_id = a.apartment_id
                JOIN buildings b
                    ON a.building_id = b.building_id
                WHERE l.tenant_id = ?
                ORDER BY
                    CASE WHEN l.status = 'active'
                    THEN 0 ELSE 1 END,
                    l.lease_id DESC
                LIMIT 1
            """, (user_id,)).fetchone()

            payments = connection.execute("""
                SELECT
                    p.*
                FROM payments p
                WHERE p.tenant_id = ?
                ORDER BY p.billing_month DESC, p.payment_id DESC
            """, (user_id,)).fetchall()

            maintenance = connection.execute("""
                SELECT
                    m.*,
                    a.unit_number,
                    b.building_name
                FROM maintenance_requests m
                JOIN apartments a
                    ON m.apartment_id = a.apartment_id
                JOIN buildings b
                    ON a.building_id = b.building_id
                WHERE m.reported_by = ?
                   OR m.apartment_id IN (
                       SELECT apartment_id
                       FROM leases
                       WHERE tenant_id = ?
                   )
                ORDER BY m.created_at DESC
            """, (user_id, user_id)).fetchall()

            payment_summary = {
                "total": len(payments),
                "paid": sum(
                    1 for p in payments
                    if (p["status"] or "").lower() == "paid"
                ),
                "pending": sum(
                    1 for p in payments
                    if (p["status"] or "").lower() != "paid"
                ),
                "amount": sum(
                    float(p["amount"] or 0)
                    for p in payments
                )
            }

            maintenance_summary = {
                "total": len(maintenance),
                "open": sum(
                    1 for m in maintenance
                    if m["status"] == "Open"
                ),
                "in_progress": sum(
                    1 for m in maintenance
                    if m["status"] == "In Progress"
                ),
                "completed": sum(
                    1 for m in maintenance
                    if m["status"] == "Completed"
                )
            }

            return render_template(
                "tenant_dashboard.html",
                name=name,
                role=role,
                lease=tenant_lease,
                payments=payments,
                payment_summary=payment_summary,
                maintenance=maintenance,
                maintenance_summary=maintenance_summary
            )

        # ADMIN AND PROPERTY MANAGER
        dashboard_pages = {
            "admin": "admin_dashboard.html",
            "property_manager": "admin_dashboard.html"
        }

        if role not in dashboard_pages:
            flash("Access denied.", "error")
            return redirect(url_for("auth.login"))

        return render_template(
            dashboard_pages[role],
            name=name,
            role=role
        )

    finally:
        connection.close()


# TENANT DETAILS PAGE
@dashboard_bp.route("/tenant-details/<section>")
@login_required
def tenant_details(section):

    allowed_sections = ["rental", "lease", "property"]

    if section not in allowed_sections:
        abort(404)

    if session.get("role") != "tenant":
        abort(403)

    user_id = session.get("user_id")
    connection = get_db_connection()

    try:

        details = connection.execute("""
            SELECT
                l.lease_id,
                l.start_date,
                l.end_date,
                l.monthly_rent,
                l.security_deposit,
                l.status AS lease_status,

                a.apartment_id,
                a.unit_number,
                a.floor_number,
                a.bedrooms,
                a.bathrooms,
                a.area_sqft,
                a.furnishing,
                a.status AS apartment_status,

                b.building_name,
                b.address,
                b.city,
                b.state,
                b.pincode,
                b.property_type

            FROM leases l
            JOIN apartments a
                ON l.apartment_id = a.apartment_id
            JOIN buildings b
                ON a.building_id = b.building_id

            WHERE l.tenant_id = ?

            ORDER BY
                CASE WHEN l.status = 'active'
                THEN 0 ELSE 1 END,
                l.lease_id DESC

            LIMIT 1
        """, (user_id,)).fetchone()

        return render_template(
            "tenant_details.html",
            name=session.get("full_name"),
            details=details,
            section=section
        )

    finally:
        connection.close()
