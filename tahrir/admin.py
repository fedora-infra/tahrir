import time

import yaml
from flask import abort, current_app, flash, g, redirect, request, session, url_for
from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.theme import Bootstrap4Theme
from tahrir_api import model

from .database import db
from .utils.series import ensure_series_team, import_series_data, SERIES_TEAM_ID, TYPE_ORDER


class TahrirAdminAccess:
    """
    Gatekeep the database administration interface for application admins.

    This interface is visited directly in the browser, unlike the API that the
    frontend reaches with bearer tokens. Access relies on a server-side session
    that the frontend mints from its access token at ``POST /api/session``.
    Visitors without a valid session, including those authenticated on the
    frontend only, are sent back to the site.
    """

    def is_accessible(self):
        profile = session.get("frontend_profile")
        if profile is not None:
            if profile.get("expires_at", 0) <= time.time():
                session.pop("frontend_profile", None)
                return False
            admin_groups = current_app.config["TAHRIR_ADMIN_GROUPS"]
            return bool(set(profile.get("groups", [])).intersection(admin_groups))
        return g.oidc_user.is_admin

    def inaccessible_callback(self, name, **kwargs):
        return redirect("/")


class TahrirAdminIndexView(TahrirAdminAccess, AdminIndexView):
    pass


class TahrirModelView(TahrirAdminAccess, ModelView):
    page_size = 50


admin = Admin(
    name="Database",
    url="/database",
    endpoint="database",
    theme=Bootstrap4Theme(fluid=True),
    index_view=TahrirAdminIndexView(url="/database", endpoint="database"),
)


class BadgeToPersonView(TahrirModelView):
    column_searchable_list = ["badge_id", "badge.name", "person.nickname", "person.email"]


class BadgeView(TahrirModelView):
    column_display_pk = True
    form_columns = [
        "id",
        "name",
        "description",
        "image",
        "stl",
        "criteria",
        "tags",
        "issuer_id",
        "legacy",
    ]
    column_searchable_list = ["id", "name", "description"]
    column_editable_list = ["name", "description", "tags", "legacy"]
    column_filters = ["tags.name"]


class AssertionView(BadgeToPersonView):
    form_columns = ["badge_id", "person_id", "issued_on", "issued_for"]
    form_excluded_columns = ["recipient"]


class PersonView(TahrirModelView):
    form_columns = [
        "nickname",
        "email",
        "_avatar",
        "website",
        "bio",
        "created_on",
        "last_login",
        "opt_out",
        "assertions",
        "authorizations",
        "invitations",
    ]
    column_searchable_list = ["nickname", "email", "_avatar"]
    form_excluded_columns = ["rank"]
    inline_models = [
        model.Authorization,
        model.Invitation,
        (model.Assertion, dict(form_columns=("id", "badge_id", "issued_on", "issued_for"))),
    ]


class SeriesUploadView(TahrirAdminAccess, BaseView):
    """Admin view to import series and milestones from a series.yaml file."""

    @expose("/", methods=("GET", "POST"))
    def index(self):
        if request.method == "POST":
            upload = request.files.get("file")
            if not upload or not upload.filename:
                flash("Choose a series.yaml file to upload.", "danger")
                return redirect(url_for(".index"))

            try:
                data = yaml.safe_load(upload.read().decode("utf-8")) or {}
            except (UnicodeDecodeError, yaml.YAMLError) as exc:
                flash(f"Could not parse the uploaded file: {exc}", "danger")
                return redirect(url_for(".index"))

            series_list = data.get("series", data) if isinstance(data, dict) else data
            if not isinstance(series_list, list):
                flash("The file must contain a 'series' list.", "danger")
                return redirect(url_for(".index"))

            stats = import_series_data(g.tahrirdb, series_list)
            flash(
                f"Imported {stats['series']} series and "
                f"{stats['milestones']} milestones "
                f"({stats['skipped']} entries skipped).",
                "success",
            )
            return redirect(url_for(".index"))

        count = len(g.tahrirdb.get_all_series().all())
        return self.render("admin/series_upload.html", count=count)


class SeriesEditorView(TahrirAdminAccess, BaseView):
    """Admin view to create, edit and delete badge series and their entries."""

    @expose("/", methods=("GET", "POST"))
    def index(self):
        tahrirdb = g.tahrirdb
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            description = request.form.get("description", "").strip()
            stype = request.form.get("type", "miscellaneous")
            sid = request.form.get("id", "").strip() or None
            if not name or not description:
                flash("A new series needs at least a name and a description.", "danger")
            elif sid and tahrirdb.series_exists(sid):
                flash(f"Series {sid!r} already exists.", "danger")
            else:
                ensure_series_team(tahrirdb)
                sid = tahrirdb.create_series(
                    name=name,
                    desc=description,
                    team_id=SERIES_TEAM_ID,
                    tags=[stype],
                    series_id=sid,
                )
                tahrirdb.session.commit()
                flash(f"Series {sid!r} created.", "success")
                return redirect(url_for(".edit", series_id=sid))

        series_list = tahrirdb.get_all_series().order_by(model.Series.name).all()
        counts = {series.id: len(tahrirdb.get_all_milestones(series.id)) for series in series_list}
        return self.render(
            "admin/series_editor.html",
            series_list=series_list,
            counts=counts,
            types=TYPE_ORDER,
        )

    @expose("/<series_id>", methods=("GET", "POST"))
    def edit(self, series_id):
        tahrirdb = g.tahrirdb
        series = tahrirdb.get_series(series_id)
        if series is None:
            abort(404, f"No such series {series_id!r}")

        if request.method == "POST":
            action = request.form.get("action")

            if action == "delete":
                for milestone in tahrirdb.get_all_milestones(series_id):
                    tahrirdb.session.delete(milestone)
                tahrirdb.session.delete(series)
                tahrirdb.session.commit()
                flash(f"Series {series.name!r} deleted (the badges are untouched).", "success")
                return redirect(url_for(".index"))

            if action == "add":
                badge_id = request.form.get("badge_id", "").strip()
                position = request.form.get("position", type=int)
                badge = tahrirdb.get_badge(badge_id)
                if badge is None:
                    flash(f"No such badge {badge_id!r}.", "danger")
                elif tahrirdb.get_milestone_from_badge_series(badge_id, series_id).first():
                    flash(f"Badge {badge_id!r} is already in this series.", "danger")
                else:
                    tahrirdb.create_milestone(
                        position=position, badge_id=badge_id, series_id=series_id
                    )
                    tahrirdb.session.commit()
                    flash(f"Added {badge.name!r} at position {position}.", "success")
                return redirect(url_for(".edit", series_id=series_id))

            # action == "save": series fields, positions and removals
            series.name = request.form.get("name", series.name).strip()
            series.description = request.form.get("description", series.description).strip()
            tahrirdb._set_series_tags(series, [request.form.get("type", "miscellaneous")])
            for milestone in tahrirdb.get_all_milestones(series_id):
                position = request.form.get(f"pos-{milestone.id}", type=int)
                if position is not None:
                    milestone.position = position
                if request.form.get(f"del-{milestone.id}"):
                    tahrirdb.session.delete(milestone)
            tahrirdb.session.commit()
            flash("Series saved.", "success")
            return redirect(url_for(".edit", series_id=series_id))

        milestones = sorted(
            tahrirdb.get_all_milestones(series_id),
            key=lambda ms: (ms.position is None, ms.position or 0, ms.badge.name),
        )
        badges = tahrirdb.get_all_badges(include_legacy=True).order_by(model.Badge.name).all()
        next_position = max((ms.position or 0 for ms in milestones), default=0) + 10
        return self.render(
            "admin/series_edit.html",
            series=series,
            milestones=milestones,
            badges=badges,
            next_position=next_position,
            types=TYPE_ORDER,
        )


admin.add_view(BadgeView(model.Badge, db.Session))
admin.add_view(PersonView(model.Person, db.Session))
admin.add_view(AssertionView(model.Assertion, db.Session))
admin.add_view(BadgeToPersonView(model.Authorization, db.Session))
admin.add_view(BadgeToPersonView(model.Invitation, db.Session))
admin.add_view(SeriesUploadView(name="Import series", url="import-series"))
admin.add_view(SeriesEditorView(name="Series editor", url="series-editor"))
