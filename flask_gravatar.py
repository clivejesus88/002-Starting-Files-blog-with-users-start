"""Lightweight compatibility shim for Flask-Gravatar.

This provides a minimal `Gravatar` extension that registers a `gravatar`
helper in Jinja globals. It avoids importing the external `flask_gravatar`
package, which may depend on private Flask internals removed in newer Flask
releases.

Usage in templates:
  {{ gravatar(email) }}           -> returns gravatar image URL
  {{ gravatar(email, img=True) }} -> returns full <img .../> tag (safe HTML)

This file intentionally implements only what this project needs.
"""
from urllib.parse import urlencode
import hashlib
from markupsafe import Markup


class Gravatar:
    def __init__(self, app=None, size=100, default='identicon', rating='g', use_ssl=True):
        self.size = size
        self.default = default
        self.rating = rating
        self.use_ssl = use_ssl
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        # register as both a function in globals and a Jinja filter
        app.jinja_env.globals['gravatar'] = self.gravatar
        app.jinja_env.filters['gravatar'] = self.gravatar

    def gravatar(self, email, size=None, default=None, rating=None, img=False, secure=None, **kwargs):
        """Return a gravatar URL or an <img> tag.

        Parameters mirror flask-gravatar's common API.
        When img=True, returns safe HTML (not auto-escaped).
        """
        if email is None:
            email = ''
        email_norm = email.strip().lower().encode('utf-8')
        digest = hashlib.md5(email_norm).hexdigest()

        if secure is None:
            secure = self.use_ssl

        params = {}
        params['s'] = size or self.size
        params['d'] = default or self.default
        params['r'] = rating or self.rating
        # allow extra query params (ignore None values)
        params.update({k: v for k, v in kwargs.items() if v is not None})

        query = urlencode(params)
        base = 'https://www.gravatar.com/avatar/' if secure else 'http://www.gravatar.com/avatar/'
        url = f"{base}{digest}?{query}"

        if img:
            size_attr = params.get('s')
            html = f'<img src="{url}" alt="gravatar" height="{size_attr}" width="{size_attr}"/>'
            return Markup(html)
        return url
