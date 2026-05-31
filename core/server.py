from flask import Flask, jsonify, render_template, request
from core.module_manager import ModuleManager


def create_app(module_manager):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/modules")
    def get_modules():
        return jsonify(module_manager.get_modules_info())

    @app.route("/api/<module_name>/data")
    def get_module_data(module_name):
        return jsonify(module_manager.get_module_data(module_name))

    @app.route("/api/alert/show", methods=["POST"])
    def show_alert():
        data  = request.get_json(silent=True) or {}
        entry = module_manager.get_module("alert")
        if entry:
            entry["instance"].show_alert(
                title=data.get("title", ""),
                message=data.get("message", ""),
                duration=data.get("duration", 5000),
                alert_type=data.get("type", "notification"),
            )
        return jsonify({"status": "ok"})

    @app.route("/api/alert/hide", methods=["POST"])
    def hide_alert():
        entry = module_manager.get_module("alert")
        if entry:
            entry["instance"].hide_alert()
        return jsonify({"status": "ok"})

    return app
