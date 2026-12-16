from flask import Flask, redirect, url_for

from backend.config import Config
from backend.database import initialize_database

# Import all blueprints
from backend.routes.auth import auth_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.properties import properties_bp
from backend.routes.apartments import apartments_bp
from backend.routes.tenants import tenants_bp
from backend.routes.predictions import predictions_bp
from backend.routes.analytics import analytics_bp
from backend.routes.payments import payments_bp
from backend.routes.maintenance import maintenance_bp


# CREATE FLASK APPLICATION
app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static"
)


# LOAD CONFIGURATION
app.config.from_object(Config)

# INITIALIZE DATABASE FOR BOTH LOCAL RUNS AND GUNICORN/RENDER
initialize_database()


# REGISTER BLUEPRINTS
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(properties_bp)
app.register_blueprint(apartments_bp)
app.register_blueprint(tenants_bp)
app.register_blueprint(predictions_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(payments_bp)
app.register_blueprint(maintenance_bp)


# HOME ROUTE
@app.route("/")
def home():
    return redirect(url_for("auth.login"))


# RUN APPLICATION
if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)