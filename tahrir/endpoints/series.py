from flask import g, jsonify

from ..utils.badge import badge_json_generator
from ..utils.series import badge_type, series_type, TYPE_ORDER
from . import blueprint as bp


def _collect_series():
    """Group the series and standalone badges by type, straight from the database."""
    all_badges = g.tahrirdb.get_all_badges(include_legacy=True).all()

    series_by_type = {btype: [] for btype in TYPE_ORDER}
    in_series = set()
    for series in g.tahrirdb.get_all_series():
        milestones = sorted(
            g.tahrirdb.get_all_milestones(series.id),
            key=lambda ms: (ms.position is None, ms.position or 0, ms.badge.name),
        )
        in_series |= {ms.badge_id for ms in milestones}
        series_by_type.setdefault(series_type(series), []).append(
            {
                "id": series.id,
                "name": series.name,
                "description": series.description,
                "badges": [badge_json_generator(ms.badge) for ms in milestones],
            }
        )

    standalone_by_type = {btype: [] for btype in TYPE_ORDER}
    for badge in all_badges:
        if badge.id in in_series:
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
