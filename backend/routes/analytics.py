
from functools import wraps
from pathlib import Path

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session,
    flash
)

import pandas as pd

analytics_bp = Blueprint("analytics", __name__)

BASE_DIR = Path(__file__).resolve().parents[2]

REPORT_PATH = (
    BASE_DIR / "outputs" / "reports" / "ml_evaluation_report.csv"
)


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return wrapper


@analytics_bp.route("/analytics")
@login_required
def analytics_home():

    if not REPORT_PATH.exists():
        flash(
            "ML evaluation report has not been generated yet.",
            "error"
        )
        return redirect(url_for("dashboard.index"))

    try:
        report = pd.read_csv(REPORT_PATH)

        required_columns = [
            "Prediction Type"
        ]

        if not all(column in report.columns for column in required_columns):
            flash(
                "The ML evaluation report has an unexpected format.",
                "error"
            )
            return redirect(url_for("dashboard.index"))

        rental_results = report[
            report["Prediction Type"] == "Rental Price"
        ].to_dict(orient="records")

        selling_results = report[
            report["Prediction Type"] == "Selling Price"
        ].to_dict(orient="records")

        return render_template(
            "analytics.html",
            rental_results=rental_results,
            selling_results=selling_results
        )

    except Exception:
        flash(
            "Unable to load ML analytics. Please try again.",
            "error"
        )
        return redirect(url_for("dashboard.index"))
