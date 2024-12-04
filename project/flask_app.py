"""Define a flask app to handle authentication for the dash app"""

import logging

from dotenv import dotenv_values
from flask import Flask, redirect, render_template, url_for
from flask_ldap3_login import LDAP3LoginManager
from flask_ldap3_login.forms import LDAPLoginForm
from flask_login import LoginManager, UserMixin, current_user, login_user

logging.basicConfig(level=logging.DEBUG)
config = dotenv_values(".env")
app = Flask(__name__)
app.config["SECRET_KEY"] = config["SECRET_KEY"]
app.config["DEBUG"] = True

# Setup LDAP Configuration Variables. Change these to your own settings.
# All configuration directives can be found in the documentation.

# Hostname of your LDAP Server
app.config["LDAP_HOST"] = "ldaps.nexus.csiro.au"
app.config["LDAP_PORT"] = 636
app.config["LDAP_USE_SSL"] = True
# Base DN of your directory
app.config["LDAP_BASE_DN"] = config["LDAP_BASE_DN"]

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
app.config["LDAP_BIND_USER_DN"] = config["LDAP_BIND_DN"]

# The Password to bind to LDAP with
app.config["LDAP_BIND_USER_PASSWORD"] = config["LDAP_BIND_PASS"]

login_manager = LoginManager(app)  # Setup a Flask-Login Manager
ldap_manager = LDAP3LoginManager(app)  # Setup a LDAP3 Login Manager.

# Create a dictionary to store the users in when they authenticate
# This example stores users in memory.
users = {}


# Declare an Object Model for the user, and make it comply with the
# flask-login UserMixin mixin.
class User(UserMixin):
    """define a user model"""

    def __init__(self, dn, username, data):
        self.dn = dn
        self.username = username
        self.data = data

    def __repr__(self):
        return self.dn

    def get_id(self):
        return self.dn


@login_manager.user_loader
def load_user(this_id):
    """Declare a User Loader for Flask-Login.
    Simply returns the User if it exists in our 'database', otherwise
    returns None."""

    if this_id in users:
        return users[this_id]
    return None


@ldap_manager.save_user
def save_user(dn, username, data, _memberships):
    """Declare The User Saver for Flask-Ldap3-Login
    This method is called whenever a LDAPLoginForm() successfully validates.
    Here you have to save the user, and return it so it can be used in the
    login controller."""

    user = User(dn, username, data)
    users[dn] = user
    return user


@app.route("/")
def home():
    """Declare some routes for usage to show the authentication process."""
    # Redirect users who are not logged in.
    if not current_user or current_user.is_anonymous:
        return redirect(url_for("login"))
    return redirect(url_for("/tes/"))


@app.route("/manual_login")
def manual_login():
    """Instead of using the form, you can alternatively authenticate
    using the authenticate method.
    This WILL NOT fire the save_user() callback defined above.
    You are responsible for saving your users."""
    # pylint: disable=no-member
    app.ldap3_login_manager.authenticate("username", "password")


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
