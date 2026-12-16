
from flask import Flask, redirect, url_for

from backend.config import Config
from backend.database import initialize_database

# CREATE FLASK APPLICATION
app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static"
)

# LOAD CONFIGURATION
app.config.from_object(Config)

# INITIALIZE DATABASE
# This runs when Gunicorn imports app.py on Render.
# It also runs when the application starts locally.
initialize_database()

# IMPORT ALL BLUEPRINTS
from backend.routes.auth import auth_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.properties import properties_bp
from backend.routes.apartments import apartments_bp
from backend.routes.tenants import tenants_bp
from backend.routes.predictions import predictions_bp
from backend.routes.analytics import analytics_bp
from backend.routes.payments import payments_bp
from backend.routes.maintenance import maintenance_bp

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


# RUN APPLICATION LOCALLY
if __name__ == "__main__":
    app.run(debug=True)
