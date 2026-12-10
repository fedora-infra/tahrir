import time

from flask import g, jsonify, request, session

from ..app import csrf, oidc
from ..utils.user import _populate_access_user
from . import blueprint as bp

# The server-side session must not outlive the frontend login for long: an
# upper bound keeps a stale bridge from granting access after the token has
# expired and the frontend has moved on.
MAX_SESSION_DURATION = 8 * 60 * 60
DEFAULT_SESSION_DURATION = 60 * 60


@bp.route("/api/session", methods=["POST"])
@csrf.exempt
@oidc.accept_token()
def create_frontend_session():
    """Mint a server-side session from the frontend's access token.

    A browser cannot carry its bearer token along on a top-level navigation to
    the database administration interface, so the frontend exchanges the token
    for a session cookie here. Only the profile is stored: the token itself
    never lands in the session.
    """
    _populate_access_user()
    profile = g.token_profile or {}

    now = int(time.time())
    requested_expiry = (request.get_json(silent=True) or {}).get("expires_at")
    if not isinstance(requested_expiry, (int, float)) or requested_expiry <= now:
        requested_expiry = now + DEFAULT_SESSION_DURATION
    expires_at = min(int(requested_expiry), now + MAX_SESSION_DURATION)

    # The frontend session is the single source of truth; drop any stale
    # server-side OIDC login so the two identities cannot diverge.
    session.pop("oidc_auth_token", None)
    session.pop("oidc_auth_profile", None)
    session["frontend_profile"] = {
        "nickname": profile.get("preferred_username") or profile.get("nickname"),
        "groups": profile.get("groups", []),
        "expires_at": expires_at,
    }

    return jsonify({"message": "Session established"}), 201


@bp.route("/api/session", methods=["DELETE"])
@csrf.exempt
def delete_frontend_session():
    """Drop the server-side session minted from the frontend access token.

    The frontend calls this when the user signs out, so the database
    administration interface cannot be reopened with a stale cookie.
    """
    session.clear()
    return jsonify({"message": "Session cleared"})
