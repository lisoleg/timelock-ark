"""Flask application factory for Timelock Ark."""

import os
import logging

from flask import Flask

from backend.config import Config
from backend.extensions import db, cors


def create_app(config_name: str = "default") -> Flask:
    """Create and configure the Flask application.

    Args:
        config_name: Configuration environment name (default/development/production).

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)

    # Load configuration
    config_map = {
        "default": Config,
        "development": Config,
        "production": Config,
    }
    app.config.from_object(config_map.get(config_name, Config))

    # Override with environment variables
    env_db = os.environ.get("DATABASE_URL")
    if env_db:
        app.config["SQLALCHEMY_DATABASE_URI"] = env_db

    # Initialize extensions
    db.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # Configure logging
    logging.basicConfig(
        level=getattr(logging, app.config.get("LOG_LEVEL", "INFO")),
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    )

    # Register blueprints
    from backend.api.timelock import timelock_bp
    from backend.api.contract import contract_bp
    from backend.api.sandbox import sandbox_bp
    from backend.api.governance import governance_bp
    from backend.api.account import account_bp
    from backend.api.dashboard import dashboard_bp

    app.register_blueprint(timelock_bp)
    app.register_blueprint(contract_bp)
    app.register_blueprint(sandbox_bp)
    app.register_blueprint(governance_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(dashboard_bp)

    # Create database tables
    with app.app_context():
        from backend.models import (  # noqa: F401
            TimeLockChain,
            LockLayer,
            CarbonSiliconContract,
            ContractExchange,
            LayeredAccount,
            SandboxInstance,
            IORequest,
            GovernanceEvent,
        )
        db.create_all()

    return app


# Convenience: create default app instance
app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
