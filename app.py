import json
import sqlite3
import time

from collections import deque
from threading import Lock, BoundedSemaphore

from flask import Flask, jsonify, render_template, request

from ai_provider import generate_sql
from sql_utils import execute_query


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


# ========================================
# API PROTECTION SETTINGS
# ========================================

MAX_REQUESTS_PER_MINUTE = 5
MAX_REQUESTS_PER_DAY = 30
MAX_CONCURRENT_REQUESTS = 2

request_times = deque()

rate_lock = Lock()

request_slots = BoundedSemaphore(
    MAX_CONCURRENT_REQUESTS
)


# ========================================
# RATE LIMIT CHECK
# ========================================

def reserve_query():

    now = time.monotonic()

    with rate_lock:

        # Remove requests older than 24 hours

        while request_times and now - request_times[0] >= 86400:
            request_times.popleft()

        # Count requests in the last minute

        minute_count = sum(
            now - timestamp < 60
            for timestamp in request_times
        )

        # Check daily limit

        if len(request_times) >= MAX_REQUESTS_PER_DAY:

            return (
                "Daily demo query limit reached. "
                "Please try again later."
            )

        # Check minute limit

        if minute_count >= MAX_REQUESTS_PER_MINUTE:

            return (
                "Too many requests. "
                "Please wait a minute and try again."
            )

        # Record accepted request

        request_times.append(now)

        return None


# ========================================
# HOMEPAGE
# ========================================

@app.route("/")
def home():

    return render_template("index.html")


# ========================================
# LARGE REQUEST ERROR
# ========================================

@app.errorhandler(413)
def request_too_large(error):

    return jsonify(
        error="Request is too large."
    ), 413


# ========================================
# AI QUERY API
# ========================================

@app.route("/api/query", methods=["POST"])
def query():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):

        return jsonify(
            error="Invalid request."
        ), 400

    question = payload.get("question")


    # Validate question

    if (
        not isinstance(question, str)
        or not question.strip()
        or len(question) > 2000
    ):

        return jsonify(
            error="Enter a question of up to 2,000 characters."
        ), 400


    # Limit simultaneous AI requests

    if not request_slots.acquire(blocking=False):

        return jsonify(
            error="The AI engine is busy. Please try again shortly."
        ), 429


    try:

        # Check rate limits before calling AI

        limit_error = reserve_query()

        if limit_error:

            return jsonify(
                error=limit_error
            ), 429


        started = time.monotonic()


        # Generate SQL using AI providers

        result = generate_sql(question.strip())

        columns = []
        rows = []


        # Execute generated SQL

        if result["sql"] is not None:

            data = execute_query(result["sql"])

            table = json.loads(
                data.to_json(orient="split")
            )

            columns = table["columns"]
            rows = table["data"]


        # Return successful response

        return jsonify(

            provider=result["provider"],

            sql=result["sql"],

            explanation=result["explanation"],

            columns=columns,

            rows=rows,

            elapsed_ms=round(
                (time.monotonic() - started) * 1000
            )

        )


    # Database errors

    except sqlite3.DatabaseError:

        return jsonify(
            error=(
                "The generated SQL could not be executed. "
                "Try rephrasing your question."
            )
        ), 422


    # AI and processing errors

    except (
        ValueError,
        RuntimeError,
        TypeError,
        OverflowError
    ):

        return jsonify(
            error=(
                "Unable to process your question. "
                "Please try again."
            )
        ), 503


    finally:

        # Always release the request slot

        request_slots.release()


# ========================================
# RUN LOCAL APPLICATION
# ========================================

if __name__ == "__main__":

    app.run(debug=False)