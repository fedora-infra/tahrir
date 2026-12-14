from flask import abort, g, jsonify, request
from tahrir_api import model

from ...app import csrf, oidc
from ...utils.badge import badge_json_generator, convert_name_to_id
from ...utils.series import ensure_series_team, SERIES_TEAM_ID, series_type
from ...utils.user import need_access_root, need_access_user
from . import blueprint as bp


def _milestones_sorted(series_id):
    return sorted(
        g.tahrirdb.get_all_milestones(series_id),
        key=lambda ms: (ms.position is None, ms.position or 0, ms.badge.name),
    )


def _series_payload(series):
    return {
        "id": series.id,
        "name": series.name,
        "description": series.description,
        "type": series_type(series),
        "entries": [
            {
                "id": milestone.id,
                "position": milestone.position,
                "badge": badge_json_generator(milestone.badge),
            }
            for milestone in _milestones_sorted(series.id)
        ],
    }


def _get_series_or_404(series_id):
    series = g.tahrirdb.get_series(series_id)
    if series is None:
        abort(404, f"No such series {series_id!r}")
    return series


@bp.route("/api/admin/series", methods=["GET"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def list_series():
    """Endpoint to list all series with their entries, for the admin UI."""

    series_list = g.tahrirdb.get_all_series().order_by(model.Series.name).all()
    return jsonify([_series_payload(series) for series in series_list])


@bp.route("/api/admin/series", methods=["POST"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def create_series():
    """Endpoint to create a new series."""

    data = request.get_json()
    if not data:
        abort(400, "No details provided")

    name = (data.get("name") or "").strip()
    description = (data.get("description") or "").strip()
    if not name or not description:
        abort(400, "A series needs at least a name and a description")

    sid = (data.get("id") or "").strip() or convert_name_to_id(name)
    if g.tahrirdb.series_exists(sid):
        abort(409, f"Series {sid!r} already exists")

    ensure_series_team(g.tahrirdb)
    sid = g.tahrirdb.create_series(
        name=name,
        desc=description,
        team_id=SERIES_TEAM_ID,
        tags=[data.get("type") or "miscellaneous"],
        series_id=sid,
    )
    g.tahrirdb.session.commit()
    return jsonify(_series_payload(g.tahrirdb.get_series(sid))), 201


@bp.route("/api/admin/series/<string:series_id>", methods=["PUT"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def update_series(series_id):
    """Endpoint to update the name, description or type of a series."""

    series = _get_series_or_404(series_id)
    data = request.get_json()
    if not data:
        abort(400, "No details provided")

    if data.get("name") is not None:
        series.name = data["name"].strip()
    if data.get("description") is not None:
        series.description = data["description"].strip()
    if data.get("type") is not None:
        g.tahrirdb._set_series_tags(series, [data["type"]])
    g.tahrirdb.session.commit()
    return jsonify(_series_payload(series))


@bp.route("/api/admin/series/<string:series_id>", methods=["DELETE"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def delete_series(series_id):
    """Endpoint to delete a series (the badges themselves are untouched)."""

    series = _get_series_or_404(series_id)
    for milestone in g.tahrirdb.get_all_milestones(series_id):
        g.tahrirdb.session.delete(milestone)
    g.tahrirdb.session.delete(series)
    g.tahrirdb.session.commit()
    return jsonify({"message": f"Series {series_id!r} deleted"})


@bp.route("/api/admin/series/<string:series_id>/milestones", methods=["POST"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def add_milestone(series_id):
    """Endpoint to add a badge to a series."""

    _get_series_or_404(series_id)
    data = request.get_json()
    if not data:
        abort(400, "No details provided")

    badge_id = (data.get("badge_id") or "").strip()
    if not g.tahrirdb.get_badge(badge_id):
        abort(404, f"No such badge {badge_id!r}")
    if g.tahrirdb.get_milestone_from_badge_series(badge_id, series_id).first():
        abort(409, f"Badge {badge_id!r} is already in this series")
    position = data.get("position")
    if not isinstance(position, int):
        abort(400, "A position (integer) is required")

    milestone_id = g.tahrirdb.create_milestone(
        position=position, badge_id=badge_id, series_id=series_id
    )
    g.tahrirdb.session.commit()
    milestone = g.tahrirdb.get_milestone(milestone_id).first()
    return (
        jsonify(
            {
                "id": milestone.id,
                "position": milestone.position,
                "badge": badge_json_generator(milestone.badge),
            }
        ),
        201,
    )


@bp.route("/api/admin/series/<string:series_id>/milestones/<int:milestone_id>", methods=["PUT"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def update_milestone(series_id, milestone_id):
    """Endpoint to change the position of an entry."""

    _get_series_or_404(series_id)
    milestone = g.tahrirdb.get_milestone(milestone_id).first()
    if milestone is None or milestone.series_id != series_id:
        abort(404, f"No such milestone {milestone_id!r} in series {series_id!r}")

    data = request.get_json()
    if not data or not isinstance(data.get("position"), int):
        abort(400, "A position (integer) is required")

    milestone.position = data["position"]
    g.tahrirdb.session.commit()
    return jsonify({"id": milestone.id, "position": milestone.position})


@bp.route("/api/admin/series/<string:series_id>/milestones/<int:milestone_id>", methods=["DELETE"])
@csrf.exempt
@oidc.accept_token()
@need_access_user
@need_access_root
def delete_milestone(series_id, milestone_id):
    """Endpoint to remove a badge from a series."""

    _get_series_or_404(series_id)
    milestone = g.tahrirdb.get_milestone(milestone_id).first()
    if milestone is None or milestone.series_id != series_id:
        abort(404, f"No such milestone {milestone_id!r} in series {series_id!r}")

    g.tahrirdb.session.delete(milestone)
    g.tahrirdb.session.commit()
    return jsonify({"message": f"Milestone {milestone_id!r} deleted"})
