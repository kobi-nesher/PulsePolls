import hashlib
import json
import logging
import os
import secrets
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

from bson.son import SON
from flask import Flask, jsonify, request
from flask_cors import CORS
from prometheus_client import Counter, Histogram
from prometheus_flask_exporter import PrometheusMetrics
from pymongo import MongoClient
from pymongo.errors import ConfigurationError, DuplicateKeyError
from werkzeug.exceptions import HTTPException 

metrics = PrometheusMetrics(app=None)
request_logger = logging.getLogger("polls_app.http")
if not request_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    request_logger.addHandler(handler)
request_logger.setLevel(logging.INFO)

polls_created_total = Counter(
    "polls_created_total",
    "Number of polls successfully created",
)
poll_votes_total = Counter(
    "poll_votes_total",
    "Number of votes recorded per poll",
    ["poll_id"],
)
poll_vote_duplicates_total = Counter(
    "poll_vote_duplicates_total",
    "Number of duplicate vote attempts rejected per poll",
    ["poll_id"],
)
poll_vote_failures_total = Counter(
    "poll_vote_failures_total",
    "Number of vote attempts that failed due to server error per poll",
    ["poll_id"],
)
poll_public_requests_total = Counter(
    "poll_public_requests_total",
    "Number of requests for the public polls listing by sort option",
    ["sort"],
)
poll_results_requests_total = Counter(
    "poll_results_requests_total",
    "Number of requests for poll results",
)
mongo_operation_seconds = Histogram(
    "mongo_operation_seconds",
    "Latency of MongoDB operations",
    ["operation"],
)


def create_app() -> Flask:
    app = Flask(__name__)
    metrics.init_app(app)

    mongo_uri = os.environ.get("MONGO_URI")
    base_url = os.environ.get("BASE_URL", "http://localhost:8081")
    cors_origins = os.environ.get("CORS_ORIGINS", "").split(",")

    if not mongo_uri:
        raise RuntimeError("MONGO_URI environment variable is required")

    client = MongoClient(mongo_uri)
    try:
        db = client.get_default_database()
    except ConfigurationError:
        db = client.get_database("pollsdb")

    polls = db["polls"]
    votes = db["votes"]

    polls.create_index("poll_id", unique=True)
    polls.create_index([("is_public", 1), ("created_at", -1)])
    votes.create_index([("poll_id", 1), ("fingerprint", 1)], unique=True)

    allowed_origins = [origin.strip() for origin in cors_origins if origin.strip()]
    if allowed_origins:
        CORS(app, resources={r"/api/*": {"origins": allowed_origins}})
    else:
        CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        response = jsonify({"error": error.description or error.name})
        response.status_code = error.code or 500
        return response

    @app.errorhandler(Exception)
    def handle_generic_exception(error: Exception):
        response = jsonify({"error": "Internal server error"})
        response.status_code = 500
        return response

    def sanitize_poll(doc: Dict[str, Any]) -> Dict[str, Any]:
        created_at = doc.get("created_at")
        if isinstance(created_at, datetime):
            created_at_value = created_at.isoformat()
        else:
            created_at_value = str(created_at) if created_at is not None else None
        return {
            "poll_id": doc["poll_id"],
            "question": doc["question"],
            "options": doc["options"],
            "is_public": doc["is_public"],
            "created_at": created_at_value,
            "share_url": f"{base_url.rstrip('/')}/p/{doc['poll_id']}",
        }

    def client_fingerprint() -> str:
        forwarded_for = request.headers.get("X-Forwarded-For", "")
        ip = forwarded_for.split(",")[0].strip() if forwarded_for else request.remote_addr or ""
        user_agent = request.headers.get("User-Agent", "")
        cookie_vfp = request.cookies.get("vfp", "")
        raw = f"{ip}|{user_agent}|{cookie_vfp}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def get_poll_or_404(poll_id: str) -> Dict[str, Any]:
        with mongo_operation_seconds.labels("find_poll").time():
            poll = polls.find_one({"poll_id": poll_id})
        if not poll:
            from werkzeug.exceptions import NotFound 

            raise NotFound(description="Poll not found")
        return poll

    def require_admin(poll: Dict[str, Any]) -> None:
        admin_secret = request.headers.get("X-Admin-Secret")
        if not (admin_secret and admin_secret == poll.get("admin_secret") or admin_secret == os.environ.get("ADMIN_PASSWORD")):
            from werkzeug.exceptions import Forbidden

            raise Forbidden(description="Forbidden")

    @app.get("/api/health")
    def health() -> Any:
        return jsonify({"ok": True})

    @app.post("/api/polls")
    def create_poll() -> Any:
        payload = request.get_json(silent=True) or {}
        question = str(payload.get("question", "")).strip()
        options = payload.get("options")
        is_public = payload.get("is_public")

        if not question:
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="Question is required")

        if not isinstance(options, list) or len(options) < 2:
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="At least two options are required")

        cleaned_options: List[Dict[str, Any]] = []
        for opt in options:
            text = str(opt).strip()
            if not text:
                continue
            cleaned_options.append({"id": str(uuid.uuid4()), "text": text, "votes": 0})

        if len(cleaned_options) < 2:
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="At least two non-empty options are required")

        if not isinstance(is_public, bool):
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="is_public must be a boolean")

        poll_id = str(uuid.uuid4())
        admin_secret = secrets.token_hex(16)
        created_at = datetime.now(timezone.utc)

        doc = {
            "poll_id": poll_id,
            "question": question,
            "options": cleaned_options,
            "is_public": is_public,
            "created_at": created_at,
            "admin_secret": admin_secret, 
        }

        with mongo_operation_seconds.labels("insert_poll").time():
            polls.insert_one(doc)
        polls_created_total.inc()

        share_url = f"{base_url.rstrip('/')}/p/{poll_id}"
        return (
            jsonify(
                {
                    "poll_id": poll_id,
                    "admin_secret": admin_secret,
                    "share_url": share_url,
                }
            ),
            201,
        )

    @app.get("/api/polls/<poll_id>")
    def get_poll(poll_id: str) -> Any:
        poll = get_poll_or_404(poll_id)
        response = sanitize_poll(poll)
        return jsonify(response)

    @app.post("/api/polls/<poll_id>/votes")
    def vote(poll_id: str) -> Any:
        poll = get_poll_or_404(poll_id)
        payload = request.get_json(silent=True) or {}
        option_id = payload.get("option_id")

        if not option_id or not any(opt["id"] == option_id for opt in poll["options"]):
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="Invalid option")

        fingerprint = client_fingerprint()
        vote_doc = {
            "poll_id": poll_id,
            "option_id": option_id,
            "fingerprint": fingerprint,
            "voted_at": datetime.now(timezone.utc),
        }

        try:
            with mongo_operation_seconds.labels("insert_vote").time():
                votes.insert_one(vote_doc)
        except DuplicateKeyError:
            poll_vote_duplicates_total.labels(poll_id=poll_id).inc()
            return jsonify({"error": "Duplicate vote detected"}), 409

        with mongo_operation_seconds.labels("update_poll_option").time():
            update_result = polls.update_one(
                {"poll_id": poll_id, "options.id": option_id},
                {"$inc": {"options.$.votes": 1}},
            )

        if update_result.modified_count == 0:
            with mongo_operation_seconds.labels("delete_vote").time():
                votes.delete_one({"poll_id": poll_id, "fingerprint": fingerprint})
            poll_vote_failures_total.labels(poll_id=poll_id).inc()
            from werkzeug.exceptions import InternalServerError

            raise InternalServerError(description="Vote could not be recorded")

        poll_votes_total.labels(poll_id=poll_id).inc()
        return jsonify({"ok": True})

    @app.get("/api/polls/<poll_id>/results")
    def poll_results(poll_id: str) -> Any:
        poll_results_requests_total.inc()
        poll = get_poll_or_404(poll_id)
        total_votes = sum(option.get("votes", 0) for option in poll["options"])
        options_with_pct = []
        for option in poll["options"]:
            votes_count = option.get("votes", 0)
            pct = (votes_count / total_votes * 100) if total_votes else 0.0
            options_with_pct.append(
                {
                    "id": option["id"],
                    "text": option["text"],
                    "votes": votes_count,
                    "pct": round(pct, 2),
                }
            )

        return jsonify(
            {
                "question": poll["question"],
                "options": options_with_pct,
            }
        )

    @app.get("/api/polls/public")
    def public_polls() -> Any:
        sort_param = request.args.get("sort", "latest")
        try:
            limit = int(request.args.get("limit", 20))
        except ValueError:
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="limit must be an integer")
        limit = max(1, min(limit, 50))
        poll_public_requests_total.labels(sort_param).inc()

        match_stage = {"$match": {"is_public": True}}

        if sort_param == "top":
            pipeline = [
                match_stage,
                {"$addFields": {"total_votes": {"$sum": "$options.votes"}}},
                {"$sort": SON([("total_votes", -1), ("created_at", -1)])},
                {"$limit": limit},
            ]
        else:
            pipeline = [
                match_stage,
                {"$sort": SON([("created_at", -1)])},
                {"$limit": limit},
            ]

        with mongo_operation_seconds.labels("aggregate_public_polls").time():
            docs = list(polls.aggregate(pipeline))
        response = [sanitize_poll(doc) for doc in docs]
        return jsonify(response)

    @app.patch("/api/polls/<poll_id>")
    def update_poll(poll_id: str) -> Any:
        poll = get_poll_or_404(poll_id)
        require_admin(poll)

        payload = request.get_json(silent=True) or {}
        updates: Dict[str, Any] = {}

        if "question" in payload:
            question = str(payload["question"]).strip()
            if not question:
                from werkzeug.exceptions import BadRequest

                raise BadRequest(description="question cannot be empty")
            updates["question"] = question

        if "is_public" in payload:
            is_public = payload["is_public"]
            if not isinstance(is_public, bool):
                from werkzeug.exceptions import BadRequest

                raise BadRequest(description="is_public must be a boolean")
            updates["is_public"] = is_public

        if not updates:
            from werkzeug.exceptions import BadRequest

            raise BadRequest(description="No valid fields to update")

        with mongo_operation_seconds.labels("update_poll").time():
            polls.update_one({"poll_id": poll_id}, {"$set": updates})
        return jsonify({"ok": True})

    @app.delete("/api/polls/<poll_id>")
    def delete_poll(poll_id: str) -> Any:
        poll = get_poll_or_404(poll_id)
        require_admin(poll)

        with mongo_operation_seconds.labels("delete_poll").time():
            polls.delete_one({"poll_id": poll_id})
        with mongo_operation_seconds.labels("delete_poll_votes").time():
            votes.delete_many({"poll_id": poll_id})
        return jsonify({"ok": True})

    @app.after_request
    def log_request(response):
        try:
            if request.path == "/metrics":
                return response
            payload = {
                "event": "http_request",
                "method": request.method,
                "path": request.path,
                "status": response.status_code,
                "remote_addr": request.headers.get("X-Forwarded-For", request.remote_addr),
                "user_agent": request.user_agent.string,
                "content_length": request.content_length or 0,
            }
            request_logger.info(json.dumps(payload))
        except Exception:
            pass
        return response

    return app


app = create_app()
