
import math
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from backend.services.ml_service import (
    predict_rent,
    predict_selling_price
)

predictions_bp = Blueprint("predictions", __name__)


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return wrapper


def valid_number(value):
    return math.isfinite(value)


@predictions_bp.route("/predictions")
@login_required
def predictions_home():

    return render_template("predictions.html")


@predictions_bp.route("/predict-rent", methods=["POST"])
@login_required
def rent_prediction():

    try:
        data = {
            "BHK": float(request.form["BHK"]),
            "Size": float(request.form["Size"]),
            "Area Type": request.form["Area Type"].strip(),
            "City": request.form["City"].strip(),
            "Furnishing Status": request.form["Furnishing Status"].strip(),
            "Bathroom": float(request.form["Bathroom"])
        }

        numeric_fields = [
            "BHK",
            "Size",
            "Bathroom"
        ]

        for field in numeric_fields:
            if not valid_number(data[field]) or data[field] <= 0:
                raise ValueError("Enter valid positive values.")

        text_fields = [
            "Area Type",
            "City",
            "Furnishing Status"
        ]

        if any(not data[field] for field in text_fields):
            raise ValueError("Missing property details.")

        result = predict_rent(data)

        return render_template(
            "predictions.html",
            rent_result=result
        )

    except (ValueError, KeyError):
        flash(
            "Please enter valid rental property details.",
            "error"
        )

    except Exception:
        flash(
            "Rental prediction is temporarily unavailable. Please try again.",
            "error"
        )

    return redirect(url_for("predictions.predictions_home"))


@predictions_bp.route("/predict-selling", methods=["POST"])
@login_required
def selling_prediction():

    try:
        data = {
            "Bedrooms": float(request.form["Bedrooms"]),
            "Carpet_Area_Sqft": float(request.form["Carpet_Area_Sqft"]),
            "Bathroom": float(request.form["Bathroom"]),
            "Balcony": float(request.form["Balcony"]),
            "location": request.form["location"].strip(),
            "Furnishing": request.form["Furnishing"].strip(),
            "Car Parking": request.form["Car Parking"].strip(),
            "Ownership": request.form["Ownership"].strip(),
            "Status": request.form["Status"].strip(),
            "Transaction": request.form["Transaction"].strip(),
            "facing": request.form["facing"].strip(),
            "overlooking": request.form["overlooking"].strip()
        }

        numeric_fields = [
            "Bedrooms",
            "Carpet_Area_Sqft",
            "Bathroom",
            "Balcony"
        ]

        for field in numeric_fields:

            if not valid_number(data[field]):
                raise ValueError("Enter valid numeric values.")

            if data[field] < 0:
                raise ValueError("Values cannot be negative.")

        if (
            data["Bedrooms"] <= 0
            or data["Carpet_Area_Sqft"] <= 0
            or data["Bathroom"] <= 0
        ):
            raise ValueError(
                "Bedrooms, carpet area and bathrooms must be positive."
            )

        text_fields = [
            "location",
            "Furnishing",
            "Car Parking",
            "Ownership",
            "Status",
            "Transaction",
            "facing",
            "overlooking"
        ]

        if any(not data[field] for field in text_fields):
            raise ValueError("Missing property details.")

        result = predict_selling_price(data)

        return render_template(
            "predictions.html",
            selling_result=result
        )

    except (ValueError, KeyError):
        flash(
            "Please enter valid selling property details.",
            "error"
        )

    except Exception:
        flash(
            "Selling prediction is temporarily unavailable. Please try again.",
            "error"
        )

    return redirect(url_for("predictions.predictions_home"))
