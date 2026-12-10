"""Badge series helpers.

Series and their milestones live in the Tahrir database (the ``series`` and
``milestone`` tables exposed by :mod:`tahrir_api`).  Series are created and
edited through the admin API; the public API only reads them back out.

This module keeps the small pieces shared by those endpoints: the explore-page
type list, badge type detection, series type detection and the team that owns
the series.
"""

from tahrir.defaults import TAHRIR_DISPLAY_TAGS

# The six explore-page categories, in display order.
TYPE_ORDER = ["community", "content", "development", "event", "miscellaneous", "quality"]

# The team owning the series (the series.team_id FK is mandatory).
SERIES_TEAM_ID = "badges"


def badge_type(badge):
    """The single explore-page category of a badge.

    Replicates how /api/badges classifies badges: the category tags in
    TAHRIR_DISPLAY_TAGS order, the first of the badge's own tags breaking
    ties, and "miscellaneous" as the fallback.
    """
    tags = badge.get("tags") or []
    cats = [tag for tag in TAHRIR_DISPLAY_TAGS if tag in tags]
    if len(cats) == 1:
        return cats[0]
    if cats:
        return tags[0] if tags and tags[0] in cats else cats[0]
    return "miscellaneous"


def series_type(series):
    """The explore-page category of a series, from its tags."""
    for tag in series.tags:
        if tag.name in TYPE_ORDER:
            return tag.name
    return "miscellaneous"


def ensure_series_team(tahrirdb):
    """Make sure the team owning the series exists (the FK is mandatory)."""
    if not tahrirdb.team_exists(SERIES_TEAM_ID):
        tahrirdb.create_team("Badges", SERIES_TEAM_ID)


def import_series_data(tahrirdb, series_list):
    """Create/update series and their milestones from parsed series data.

    ``series_list`` is the ``series`` list from a badges-assets-style YAML
    file.  Existing series keep their id; milestones are rewritten to match
    the file order in steps of ten.
    """
    ensure_series_team(tahrirdb)
    stats = {"series": 0, "milestones": 0, "skipped": 0}

    for entry in series_list:
        sid = entry.get("id")
        if not sid:
            stats["skipped"] += 1
            continue
        tag = entry.get("type") or "miscellaneous"
        row = tahrirdb.get_series(sid)
        if row is None:
            tahrirdb.create_series(
                name=entry["name"],
                desc=entry.get("description") or "",
                team_id=SERIES_TEAM_ID,
                tags=[tag],
                series_id=sid,
            )
        else:
            row.name = entry["name"]
            row.description = entry.get("description") or ""
            tahrirdb._set_series_tags(row, [tag])

        existing = {ms.badge_id: ms for ms in tahrirdb.get_all_milestones(sid)}
        desired = [b["id"] for b in entry.get("badges") or [] if b.get("id")]
        for badge_id in set(existing) - set(desired):
            tahrirdb.session.delete(existing[badge_id])
        for index, badge_id in enumerate(desired):
            position = (index + 1) * 10
            milestone = existing.get(badge_id)
            if milestone is None:
                tahrirdb.create_milestone(position=position, badge_id=badge_id, series_id=sid)
                stats["milestones"] += 1
            else:
                milestone.position = position
        stats["series"] += 1

    tahrirdb.session.commit()
    return stats
