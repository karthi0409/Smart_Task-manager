# Google OAuth authentication for Smart Task Manager

import json
import os
import logging

import requests
from app import db
from flask import Blueprint, redirect, request, url_for, session, flash
from flask_login import login_user, logout_user, login_required
from models import User
from oauthlib.oauth2 import WebApplicationClient

# Google OAuth configuration
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_OAUTH_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET")
GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"

# Redirect URL for development
DEV_REDIRECT_URL = f'https://{os.environ.get("REPLIT_DEV_DOMAIN", "localhost")}/google_login/callback'

# Display setup instructions
print(f"""
🔐 Google OAuth Setup Instructions:
1. Go to https://console.cloud.google.com/apis/credentials
2. Click on your OAuth 2.0 Client ID (or create new one)
3. In 'Authorized redirect URIs' section, add EXACTLY this URL:
   {DEV_REDIRECT_URL}
4. Make sure to click 'SAVE' after adding the URL
5. Wait a few minutes for changes to propagate

IMPORTANT: The URL must match EXACTLY (including https:// and no trailing slash)

Current domain: {os.environ.get('REPLIT_DEV_DOMAIN')}
""")

# Initialize OAuth client
if GOOGLE_CLIENT_ID:
    client = WebApplicationClient(GOOGLE_CLIENT_ID)
else:
    client = None
    logging.warning("Google OAuth not configured - GOOGLE_OAUTH_CLIENT_ID missing")

google_auth = Blueprint("google_auth", __name__)


@google_auth.route("/google_login")
def login():
    """Initiate Google OAuth login"""
    if not client or not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        flash("Google login is not configured. Please contact administrator.", "error")
        return redirect(url_for('login'))
    
    try:
        google_provider_cfg = requests.get(GOOGLE_DISCOVERY_URL).json()
        authorization_endpoint = google_provider_cfg["authorization_endpoint"]

        # Use the exact redirect URL
        redirect_uri = f"https://{os.environ.get('REPLIT_DEV_DOMAIN')}/google_login/callback"
        request_uri = client.prepare_request_uri(
            authorization_endpoint,
            redirect_uri=redirect_uri,
            scope=["openid", "email", "profile"],
        )
        logging.debug(f"Using redirect URI: {redirect_uri}")
        return redirect(request_uri)
    except Exception as e:
        logging.error(f"Google OAuth error: {e}")
        flash("Unable to connect to Google. Please try again later.", "error")
        return redirect(url_for('login'))


@google_auth.route("/google_login/callback")
def callback():
    """Handle Google OAuth callback"""
    if not client or not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        flash("Google login is not configured.", "error")
        return redirect(url_for('login'))
    
    try:
        code = request.args.get("code")
        if not code:
            flash("Authorization failed. Please try again.", "error")
            return redirect(url_for('login'))

        google_provider_cfg = requests.get(GOOGLE_DISCOVERY_URL).json()
        token_endpoint = google_provider_cfg["token_endpoint"]

        # Use the exact redirect URL that matches Google Console
        redirect_uri = f"https://{os.environ.get('REPLIT_DEV_DOMAIN')}/google_login/callback"
        token_url, headers, body = client.prepare_token_request(
            token_endpoint,
            authorization_response=request.url.replace("http://", "https://"),
            redirect_url=redirect_uri,
            code=code,
        )
        logging.debug(f"Token request using redirect URI: {redirect_uri}")
        
        token_response = requests.post(
            token_url,
            headers=headers,
            data=body,
            auth=(GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET),
        )

        if token_response.status_code != 200:
            raise Exception(f"Token request failed: {token_response.status_code}")

        client.parse_request_body_response(json.dumps(token_response.json()))

        userinfo_endpoint = google_provider_cfg["userinfo_endpoint"]
        uri, headers, body = client.add_token(userinfo_endpoint)
        userinfo_response = requests.get(uri, headers=headers, data=body)

        if userinfo_response.status_code != 200:
            raise Exception(f"User info request failed: {userinfo_response.status_code}")

        userinfo = userinfo_response.json()
        
        if not userinfo.get("email_verified"):
            flash("Please verify your email with Google first.", "error")
            return redirect(url_for('login'))

        users_email = userinfo["email"]
        users_name = userinfo.get("given_name", userinfo.get("name", "User"))

        # Find or create user
        user = User.query.filter_by(email=users_email).first()
        if not user:
            # Create new user with Google account
            user = User(username=users_name, email=users_email)
            # Set a placeholder password hash for Google users
            user.password_hash = "google_oauth_user"
            db.session.add(user)
            db.session.commit()
            flash(f"Welcome to Smart Task Manager, {users_name}!", "success")
        else:
            flash(f"Welcome back, {user.username}!", "success")

        # Store user info in session
        session['user_id'] = user.id
        session['username'] = user.username

        logging.info(f"Google OAuth successful for user: {users_email}")
        return redirect(url_for('dashboard'))

    except Exception as e:
        logging.error(f"Google OAuth callback error: {e}")
        flash("Login failed. Please try again or use regular login.", "error")
        return redirect(url_for('login'))


@google_auth.route("/logout")
@login_required
def logout():
    """Logout user and clear session"""
    username = session.get('username', 'User')
    session.clear()
    flash(f"Goodbye {username}! You've been logged out successfully.", "success")
    return redirect(url_for('index'))