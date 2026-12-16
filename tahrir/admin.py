import time

from flask import current_app, g, redirect, session
from flask_admin import Admin, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_admin.theme import Bootstrap4Theme
from tahrir_api import model

from .database import db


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
        "new_artwork",
    ]
    column_searchable_list = ["id", "name", "description"]
    column_editable_list = ["name", "description", "tags", "legacy", "new_artwork"]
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


admin.add_view(BadgeView(model.Badge, db.Session))
admin.add_view(PersonView(model.Person, db.Session))
admin.add_view(AssertionView(model.Assertion, db.Session))
admin.add_view(BadgeToPersonView(model.Authorization, db.Session))
admin.add_view(BadgeToPersonView(model.Invitation, db.Session))
