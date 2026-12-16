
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


payments_bp = Blueprint(
    "payments",
    __name__,
    url_prefix="/payments"
)


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return wrapper


@payments_bp.route("/", methods=["GET", "POST"])
@login_required
def index():

    connection = get_db_connection()

    try:
        role = session.get("role")
        user_id = session.get("user_id")

        # UPDATE PAYMENT STATUS
        if request.method == "POST":

            payment_id = request.form.get("payment_id")

            if role not in (
                "admin",
                "property_manager",
                "property_holder"
            ):
                flash(
                    "You are not authorized to update payments.",
                    "error"
                )

            elif not payment_id or not payment_id.isdigit():
                flash("Invalid payment record.", "error")

            else:
                update_query = """
                    UPDATE payments
                    SET
                        status = 'Paid',
                        payment_date = DATE('now'),
                        payment_method = 'Demo Payment'
                    WHERE payment_id = ?
                    AND lower(status) != 'paid'
                """

                params = [int(payment_id)]

                if role == "property_holder":
                    update_query += """
                        AND lease_id IN (
                            SELECT l.lease_id
                            FROM leases l
                            JOIN apartments a
                                ON l.apartment_id = a.apartment_id
                            JOIN buildings b
                                ON a.building_id = b.building_id
                            WHERE b.manager_id = ?
                        )
                    """
                    params.append(user_id)

                elif role == "property_manager":
                    update_query += """
                        AND lease_id IN (
                            SELECT l.lease_id
                            FROM leases l
                            JOIN apartments a
                                ON l.apartment_id = a.apartment_id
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
                        "Demo payment successfully marked as paid.",
                        "success"
                    )
                else:
                    flash(
                        "Payment not found or you cannot update it.",
                        "error"
                    )

            return redirect(url_for("payments.index"))

        # FETCH PAYMENT RECORDS
        query = """
            SELECT
                p.payment_id,
                p.lease_id,
                p.tenant_id,
                p.amount,
                p.billing_month,
                p.due_date,
                p.payment_date,
                p.payment_method,
                p.status,
                p.reference_code,

                u.full_name AS tenant_name,
                u.email AS tenant_email,

                a.unit_number,
                b.building_name,
                b.city

            FROM payments p

            JOIN users u
                ON p.tenant_id = u.user_id

            JOIN leases l
                ON p.lease_id = l.lease_id

            JOIN apartments a
                ON l.apartment_id = a.apartment_id

            JOIN buildings b
                ON a.building_id = b.building_id
        """

        params = []

        if role == "tenant":

            query += """
                WHERE p.tenant_id = ?
            """

            params.append(user_id)

        elif role in ("property_holder", "property_manager"):

            query += """
                WHERE b.manager_id = ?
            """

            params.append(user_id)

        elif role != "admin":
            flash("Access denied.", "error")
            return redirect(url_for("dashboard.index"))

        query += """
            ORDER BY
                p.billing_month DESC,
                p.payment_id DESC
        """

        payments = connection.execute(
            query,
            params
        ).fetchall()

        # PAYMENT SUMMARY
        total_amount = sum(
            float(payment["amount"] or 0)
            for payment in payments
        )

        paid_amount = sum(
            float(payment["amount"] or 0)
            for payment in payments
            if payment["status"].lower() == "paid"
        )

        pending_amount = total_amount - paid_amount

        summary = {
            "total": len(payments),

            "paid": sum(
                1 for payment in payments
                if payment["status"].lower() == "paid"
            ),

            "pending": sum(
                1 for payment in payments
                if payment["status"].lower() != "paid"
            ),

            "amount": total_amount,
            "paid_amount": paid_amount,
            "pending_amount": pending_amount
        }

        return render_template(
            "payments.html",
            payments=payments,
            summary=summary,
            role=role,
            name=session.get("full_name")
        )

    finally:
        connection.close()
