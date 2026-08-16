import os

from flask import Flask, render_template
from flask_cors import CORS

from config import Config
from models import db
from routes import api
from seed import seed_database


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)
    db.init_app(app)
    app.register_blueprint(api)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/assessments")
    def assessments_page():
        return render_template("assessments.html")

    @app.route("/incidents")
    def incidents_page():
        return render_template("incidents.html")

    @app.route("/incidents/<int:incident_id>")
    def incident_detail_page(incident_id):
        return render_template("incident_detail.html", incident_id=incident_id)

    @app.route("/findings")
    def findings_page():
        return render_template("findings.html")

    @app.route("/assets")
    def assets_page():
        return render_template("assets.html")

    @app.route("/playbooks")
    def playbooks_page():
        return render_template("playbooks.html")

    with app.app_context():
        db.create_all()
        seed_database()

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
