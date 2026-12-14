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
