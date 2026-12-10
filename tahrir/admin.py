import time

import yaml
from flask import current_app, flash, g, redirect, request, session, url_for
from flask_admin import Admin, AdminIndexView, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.theme import Bootstrap4Theme
from tahrir_api import model

from .database import db
from .utils.series import import_series_data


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


admin.add_view(BadgeView(model.Badge, db.Session))
admin.add_view(PersonView(model.Person, db.Session))
admin.add_view(AssertionView(model.Assertion, db.Session))
admin.add_view(BadgeToPersonView(model.Authorization, db.Session))
admin.add_view(BadgeToPersonView(model.Invitation, db.Session))
admin.add_view(SeriesUploadView(name="Import series", url="import-series"))
