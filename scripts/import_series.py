#!/usr/bin/env python3
"""Import series and milestones from a badges-assets series.yaml.

This is a one-off database operation, not part of the web application.
Inspect the dry-run output before running it against production.

Usage:
    python scripts/import_series.py series.yaml --database-uri postgresql://...
    python scripts/import_series.py series.yaml --config /etc/tahrir/tahrir.cfg --dry-run
"""

from __future__ import annotations

import argparse
import pathlib
import sys
import types

import yaml
from tahrir_api.dbapi import TahrirDatabase

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tahrir.utils.series import ensure_series_team, SERIES_TEAM_ID  # noqa: E402


def load_config(path: pathlib.Path) -> dict:
    """Read the uppercase settings from a Tahrir config file."""
    module = types.ModuleType("config")
    module.__file__ = str(path)
    with path.open("rb") as handle:
        exec(compile(handle.read(), str(path), "exec"), module.__dict__)
    return {name: getattr(module, name) for name in dir(module) if name.isupper()}


def database_uri(args) -> str:
    if args.database_uri:
        return args.database_uri
    config = load_config(args.config)
    try:
        return config["SQLALCHEMY_DATABASE_URI"]
    except KeyError:
        raise SystemExit(f"error: {args.config} has no SQLALCHEMY_DATABASE_URI") from None


def load_series(path: pathlib.Path) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    series = data.get("series", data) if isinstance(data, dict) else data
    if not isinstance(series, list):
        raise SystemExit("error: the file must contain a 'series' list")

    seen = set()
    for entry in series:
        series_id = entry.get("id")
        if not series_id:
            raise SystemExit("error: every series needs an 'id'")
        if series_id in seen:
            raise SystemExit(f"error: duplicate series id {series_id!r}")
        seen.add(series_id)
        if not entry.get("name"):
            raise SystemExit(f"error: series {series_id!r} has no name")

        badges = entry.get("badges") or []
        if not isinstance(badges, list):
            raise SystemExit(f"error: series {series_id!r} badges must be a list")
        seen_badges = set()
        for badge in badges:
            badge_id = badge.get("id")
            if not badge_id:
                raise SystemExit(f"error: series {series_id!r} has a badge without an id")
            if badge_id in seen_badges:
                raise SystemExit(f"error: series {series_id!r} repeats badge {badge_id!r}")
            seen_badges.add(badge_id)
    return series


def check_badges(tahrirdb, series: list[dict]) -> None:
    missing = {
        badge["id"]
        for entry in series
        for badge in entry.get("badges") or []
        if tahrirdb.get_badge(badge["id"]) is None
    }
    if missing:
        raise SystemExit("error: badges not found: " + ", ".join(sorted(missing)))


def import_series(tahrirdb, series: list[dict], dry_run: bool) -> dict:
    ensure_series_team(tahrirdb)
    stats = {
        "series_created": 0,
        "series_updated": 0,
        "milestones_added": 0,
        "milestones_removed": 0,
        "positions_updated": 0,
    }

    for entry in series:
        series_id = entry["id"]
        tag = entry.get("type") or "miscellaneous"
        row = tahrirdb.get_series(series_id)
        if row is None:
            tahrirdb.create_series(
                name=entry["name"],
                desc=entry.get("description") or "",
                team_id=SERIES_TEAM_ID,
                tags=[tag],
                series_id=series_id,
            )
            stats["series_created"] += 1
        else:
            row.name = entry["name"]
            row.description = entry.get("description") or ""
            tahrirdb._set_series_tags(row, [tag])
            stats["series_updated"] += 1

        existing = {ms.badge_id: ms for ms in tahrirdb.get_all_milestones(series_id)}
        desired = [badge["id"] for badge in entry.get("badges") or []]
        for badge_id in set(existing) - set(desired):
            tahrirdb.session.delete(existing[badge_id])
            stats["milestones_removed"] += 1
        for index, badge_id in enumerate(desired):
            position = (index + 1) * 10
            milestone = existing.get(badge_id)
            if milestone is None:
                tahrirdb.create_milestone(position=position, badge_id=badge_id, series_id=series_id)
                stats["milestones_added"] += 1
            elif milestone.position != position:
                milestone.position = position
                stats["positions_updated"] += 1
        print(f"{series_id}: {len(desired)} badges")

    if dry_run:
        tahrirdb.session.rollback()
    else:
        tahrirdb.session.commit()
    return stats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Import series and milestones from a badges-assets series.yaml.",
    )
    ap.add_argument("series_file", type=pathlib.Path, help="path to series.yaml")
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--database-uri", help="SQLAlchemy database URI")
    source.add_argument(
        "--config", type=pathlib.Path, help="Tahrir config file with SQLALCHEMY_DATABASE_URI"
    )
    ap.add_argument("--dry-run", action="store_true", help="show the changes and roll back")
    args = ap.parse_args(argv)

    series = load_series(args.series_file)
    tahrirdb = TahrirDatabase(dburi=database_uri(args), autocommit=False)
    try:
        check_badges(tahrirdb, series)
        stats = import_series(tahrirdb, series, args.dry_run)
    finally:
        tahrirdb.session.close()

    if args.dry_run:
        print("dry-run: no changes committed")
    else:
        print("committed")
    print(stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
