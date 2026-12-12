import os
from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

ALLOWED_STATUSES = {"open", "in_progress", "resolved"}


def get_db_connection():
    """Create and return a MySQL connection using environment settings."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "campus_maintenance"),
    )


def error_response(message, status_code):
    return jsonify({"error": message}), status_code


def get_json_body():
    """Return a JSON object, or a useful validation error."""
    if not request.is_json:
        return None, error_response("Content-Type must be application/json", 400)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, error_response("Request body must be a valid JSON object", 400)

    return data, None


def validate_text_field(data, field, max_length):
    value = data.get(field)

    if not isinstance(value, str):
        return f"{field} is required and must be text"

    if not value.strip():
        return f"{field} cannot be blank"

    if len(value) > max_length:
        return f"{field} must not exceed {max_length} characters"

    return None


@app.route("/requests", methods=["POST"])
def create_request():
    data, error = get_json_body()
    if error:
        return error

    for field, limit in (("location", 100), ("description", 255)):
        message = validate_text_field(data, field, limit)
        if message:
            return error_response(message, 400)

    location = data["location"].strip()
    description = data["description"].strip()

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            INSERT INTO maintenance_requests (location, description, status)
            VALUES (%s, %s, %s)
            """,
            (location, description, "open"),
        )
        connection.commit()
        request_id = cursor.lastrowid

        cursor.execute(
            """
            SELECT request_id, location, description, status
            FROM maintenance_requests
            WHERE request_id = %s
            """,
            (request_id,),
        )
        saved_record = cursor.fetchone()
        return jsonify(saved_record), 201

    except Error:
        app.logger.exception("Database error while creating a request")
        return error_response("Database operation failed", 500)
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/requests", methods=["GET"])
def list_requests():
    status = request.args.get("status")

    if status is not None and status not in ALLOWED_STATUSES:
        return error_response(
            "Invalid status. Allowed values: open, in_progress, resolved",
            400,
        )

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if status:
            cursor.execute(
                """
                SELECT request_id, location, description, status
                FROM maintenance_requests
                WHERE status = %s
                ORDER BY request_id
                """,
                (status,),
            )
        else:
            cursor.execute(
                """
                SELECT request_id, location, description, status
                FROM maintenance_requests
                ORDER BY request_id
                """
            )

        records = cursor.fetchall()
        return jsonify(records), 200

    except Error:
        app.logger.exception("Database error while listing requests")
        return error_response("Database operation failed", 500)
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/requests/<int:request_id>/status", methods=["PATCH"])
def update_request_status(request_id):
    data, error = get_json_body()
    if error:
        return error

    status = data.get("status")
    if not isinstance(status, str) or status not in ALLOWED_STATUSES:
        return error_response(
            "Invalid status. Allowed values: open, in_progress, resolved",
            400,
        )

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT request_id FROM maintenance_requests WHERE request_id = %s",
            (request_id,),
        )
        if cursor.fetchone() is None:
            return error_response("Maintenance request not found", 404)

        cursor.execute(
            "UPDATE maintenance_requests SET status = %s WHERE request_id = %s",
            (status, request_id),
        )
        connection.commit()

        cursor.execute(
            """
            SELECT request_id, location, description, status
            FROM maintenance_requests
            WHERE request_id = %s
            """,
            (request_id,),
        )
        updated_record = cursor.fetchone()
        return jsonify(updated_record), 200

    except Error:
        app.logger.exception("Database error while updating a request")
        return error_response("Database operation failed", 500)
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
