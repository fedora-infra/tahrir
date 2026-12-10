from flask import abort, g, jsonify, request

from ..utils.badge import badge_json_generator
from ..utils.series import badge_type, series_type, TYPE_ORDER
from ..utils.user import _populate_access_user, get_person
from . import blueprint as bp


def _collect_series(owned=None):
    """Group the series and standalone badges by type, straight from the database.

    When ``owned`` (a set of badge ids) is given, series members are limited to
    those badges and series with no member left are skipped.
    """
    all_badges = g.tahrirdb.get_all_badges(include_legacy=True).all()

    series_by_type = {btype: [] for btype in TYPE_ORDER}
    in_series = set()
    for series in g.tahrirdb.get_all_series():
        milestones = sorted(
            g.tahrirdb.get_all_milestones(series.id),
            key=lambda ms: (ms.position is None, ms.position or 0, ms.badge.name),
        )
        in_series |= {ms.badge_id for ms in milestones}
        badges = [ms.badge for ms in milestones]
        if owned is not None:
            badges = [badge for badge in badges if badge.id in owned]
            if not badges:
                continue
        series_by_type.setdefault(series_type(series), []).append(
            {
                "id": series.id,
                "name": series.name,
                "description": series.description,
                "badges": [badge_json_generator(badge) for badge in badges],
            }
        )

    standalone_by_type = {btype: [] for btype in TYPE_ORDER}
    for badge in all_badges:
        if badge.id in in_series:
            continue
        if owned is not None and badge.id not in owned:
            continue
        data = badge_json_generator(badge)
        standalone_by_type.setdefault(badge_type(data), []).append(data)

    for series_list in series_by_type.values():
        series_list.sort(key=lambda series: series["name"].lower())

    return {
        "types": TYPE_ORDER,
        "series": series_by_type,
        "standalone": standalone_by_type,
    }


@bp.route("/api/series", methods=["GET"])
def get_series():
    """Endpoint to fetch the badges organized into series, as stored in the database."""

    return jsonify(_collect_series())


@bp.route("/api/series/<string:user_id>", methods=["GET"])
def get_series_for_user(user_id):
    """Endpoint to fetch a user's badges organized into series, as stored in the database.

    Series in which the user has no badges are skipped.
    """

    person = get_person(user_id)
    if not person:
        abort(404, f"No such user {user_id!r}")

    requester_email = None
    if request.authorization:
        try:
            _populate_access_user()
            requester_email = g.token_email
        except Exception:
            pass

    if person.opt_out and person.email != requester_email:
        abort(404, f"User {user_id!r} has opted out.")

    owned = {assertion.badge_id for assertion in person.assertions}
    return jsonify(_collect_series(owned))
