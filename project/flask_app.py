"""Define a flask app to handle authentication for the dash app"""

import logging
from re import U

from decouple import config
from flask import Flask, redirect, render_template, url_for
from flask_ldap3_login import LDAP3LoginManager
from flask_ldap3_login.forms import LDAPLoginForm
from flask_login import LoginManager, UserMixin, login_required, login_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from scope.global_vars import user_data

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.config["SECRET_KEY"] = config("SECRET_KEY")
app.config["DEBUG"] = True

# Setup LDAP Configuration Variables. Change these to your own settings.
# All configuration directives can be found in the documentation.

# Hostname of your LDAP Server
app.config["LDAP_HOST"] = "ldaps.nexus.csiro.au"
app.config["LDAP_PORT"] = 636
app.config["LDAP_USE_SSL"] = True
# Base DN of your directory
app.config["LDAP_BASE_DN"] = config("LDAP_BASE_DN")

# Users DN to be prepended to the Base DN
app.config["LDAP_USER_DN"] = "OU=People"
app.config["LDAP_USER_SEARCH_SCOPE"] = "SUBTREE"

# Groups DN to be prepended to the Base DN
app.config["LDAP_GROUP_DN"] = "OU=Groups"

# The RDN attribute for your user schema on LDAP
app.config["LDAP_USER_RDN_ATTR"] = "cn"

# The Attribute you want users to authenticate to LDAP with.
app.config["LDAP_USER_LOGIN_ATTR"] = "uid"

# The Username to bind to LDAP with
app.config["LDAP_BIND_USER_DN"] = config("LDAP_BIND_DN")

# The Password to bind to LDAP with
app.config["LDAP_BIND_USER_PASSWORD"] = config("LDAP_BIND_PASS")

login_manager = LoginManager(app)  # Setup a Flask-Login Manager
login_manager.login_view = "login"
ldap_manager = LDAP3LoginManager(app)  # Setup a LDAP3 Login Manager.


class Base(DeclarativeBase):
    """define a base class for the user database"""


db = SQLAlchemy(model_class=Base)
db_file = user_data / "users.sqlite"
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:////{db_file}"


# Declare an Object Model for the user, and make it comply with the
# flask-login UserMixin mixin.
class User(db.Model, UserMixin):
    """define a user model"""

    id: Mapped[str] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)


# initialize the app with the extension
db.init_app(app)
with app.app_context():
    db.create_all()


@login_manager.user_loader
def load_user(this_id):
    """Declare a User Loader for Flask-Login.
    Simply returns the User if it exists in our 'database', otherwise
    returns None."""
    return User.query.get(this_id)


@ldap_manager.save_user
def save_user(dn, username, _data, _memberships):
    """Declare The User Saver for Flask-Ldap3-Login
    This method is called whenever a LDAPLoginForm() successfully validates.
    Here you have to save the user, and return it so it can be used in the
    login controller."""

    # the user might already exist
    user = User.query.get(dn)
    if user is None:
        user = User(id=dn, username=username)

        # add the new user to the database
        db.session.add(user)
        db.session.commit()

    return user


@app.route("/")
@login_required
def home():
    """Declare some routes for usage to show the authentication process."""
    # Redirect users who are not logged in.
    # if not current_user or current_user.is_anonymous:
    #     return redirect(url_for("login"))
    return redirect(url_for("/tes/"))


@app.route("/login", methods=["GET", "POST"])
def login():
    """define the login route"""
    # Instantiate a LDAPLoginForm which has a validator to check if the user
    # exists in LDAP.
    form = LDAPLoginForm()

    if form.validate_on_submit():
        # Successfully logged in, We can now access the saved user object
        # via form.user.
        login_user(form.user, remember=True)  # Tell flask-login to log them in.
        return redirect("/")  # Send them home

    return render_template("login.html", form=form)
