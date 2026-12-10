"""Badge series helpers.

The series themselves live in the database (the ``series`` and
``milestone`` tables); this module holds the display-order of the
explore-page categories and helpers to classify badges and series.
"""

from tahrir.defaults import TAHRIR_DISPLAY_TAGS

# The six explore-page categories, in display order.
TYPE_ORDER = ["community", "content", "development", "event", "miscellaneous", "quality"]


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
