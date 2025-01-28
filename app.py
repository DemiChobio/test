import os

from authlib.integrations.flask_client import OAuth
from flask import Flask, redirect, render_template, session, url_for

app = Flask(__name__)
app.secret_key = "your_secret_key"
oauth = OAuth(app)

# Configure the OIDC client
oauth.register(
    name="oidc",
    client_id="",
    client_secret="",
    server_metadata_url="https://central.test.aaf.edu.au/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid profile email",
    },
)


@app.route("/")
def home():
    user = session.get("user")
    return render_template("home.html", user=user)


@app.route("/login")
def login():
    redirect_uri = "https://aaf.sample.webapp.csiro.au/authorize"  # Fixed redirect URI
    nonce = os.urandom(16).hex()  # Generate a nonce
    session["nonce"] = nonce  # Store the nonce in the session
    return oauth.oidc.authorize_redirect(redirect_uri, nonce=nonce)


@app.route("/authorize")
def authorize():
    token = oauth.oidc.authorize_access_token()
    nonce = session.pop("nonce", None)  # Retrieve the nonce from the session
    if nonce is None:
        return "Nonce not found in session", 400
    user = oauth.oidc.parse_id_token(token, nonce=nonce)
    userinfo = oauth.oidc.userinfo()
    session["user"] = user
    session["userinfo"] = userinfo  # Store userinfo in the session

    # Print ID token and userinfo
    print("ID Token:", user)
    print("User Info:", userinfo)

    return redirect("/")


@app.route("/protected")
def protected():
    userinfo = session.get("userinfo")
    if not userinfo:
        return redirect(url_for("login"))

    return f'Access Granted to /protected, {userinfo["email"]}!'


@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("userinfo", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=8050)
