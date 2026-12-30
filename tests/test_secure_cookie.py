from flask import Flask

from flask_secure_cookie import SecureCookie

SECRET = "MySecret"


def make_app():
    app = Flask(__name__)
    app.config["COOKIE_SECRET"] = SECRET
    secure_cookie = SecureCookie(app)

    @app.route("/login")
    def login():
        response = app.make_response("ok")
        secure_cookie.set("mycookie", "Hello World", response)
        return response

    @app.route("/me")
    def me():
        return repr(secure_cookie.get("mycookie"))

    return app


def test_set_and_get_roundtrip():
    # fails on Werkzeug >= 2.3 if set_cookie gets a bytes value
    client = make_app().test_client()
    assert "mycookie=" in client.get("/login").headers["Set-Cookie"]
    assert client.get("/me").text == repr(b"Hello World")


def test_signed_value_v1_and_v2():
    secure_cookie = SecureCookie(cookie_secret=SECRET)
    for version in (1, 2):
        value = secure_cookie.create_signed_value("n", "v", version=version)
        assert secure_cookie.decode_signed_value(
            SECRET, "n", value) == b"v"


def test_tampered_and_expired_values_are_rejected():
    secure_cookie = SecureCookie(cookie_secret=SECRET)
    value = secure_cookie.create_signed_value("n", "v")
    assert secure_cookie.decode_signed_value(SECRET, "n", value + b"x") is None
    assert secure_cookie.decode_signed_value(
        SECRET, "n", value, max_age_days=-1) is None
