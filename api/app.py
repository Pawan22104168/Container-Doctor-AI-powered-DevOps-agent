import os
import time
import logging
from flask import Flask, jsonify
from sqlalchemy import create_engine, text

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://pawan:pawan123@db:5432/dockerdb")


def get_engine():
    return create_engine(DATABASE_URL, pool_size=20, pool_timeout=30, pool_recycle=3600)


@app.route("/")
def index():
    return jsonify({"service": "Container Doctor — Flask API", "status": "running"})


@app.route("/health")
def health():
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        logger.error(f"DB health check failed: {e}")
        db_status = "disconnected"

    return jsonify({
        "status":    "healthy" if db_status == "connected" else "degraded",
        "database":  db_status,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
    })


@app.route("/users")
def get_users():
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """))
            count = conn.execute(text("SELECT COUNT(*) FROM users")).scalar()
            if count == 0:
                conn.execute(text("INSERT INTO users (name) VALUES ('Alice'), ('Bob'), ('Charlie')"))
            conn.commit()
            rows = conn.execute(text("SELECT id, name, created_at FROM users ORDER BY id"))
            users = [{"id": r[0], "name": r[1], "created_at": str(r[2])} for r in rows]
        return jsonify({"users": users, "count": len(users)})
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
