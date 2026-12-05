# frontend_app/app.py
import os
from flask import Flask, session, redirect, url_for, request, jsonify, render_template_string
from dotenv import load_dotenv
import requests
from msal import ConfidentialClientApplication

load_dotenv()

TENANT_ID = os.getenv("TENANT_ID")
FRONTEND_CLIENT_ID = os.getenv("FRONTEND_CLIENT_ID")
FRONTEND_CLIENT_SECRET = os.getenv("FRONTEND_CLIENT_SECRET")
FRONTEND_REDIRECT_URI = os.getenv("FRONTEND_REDIRECT_URI", "http://localhost:5000/auth/redirect")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

# バックエンドAPIのスコープ（Expose an API で定義したスコープ）
BACKEND_SCOPE = os.getenv("BACKEND_SCOPE")  # 例: api://<BACKEND_CLIENT_ID>/access_as_user

# バックエンドAPIのエンドポイント
API_BASE = os.getenv("API_BASE", "http://localhost:5001")

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "dev-secret")  # デモ用

def build_msal_app():
    return ConfidentialClientApplication(
        client_id=FRONTEND_CLIENT_ID,
        client_credential=FRONTEND_CLIENT_SECRET,
        authority=AUTHORITY,
    )

INDEX_HTML = """
<h1>OBO Quickstart (Python)</h1>
<ol>
<li><a href="{{ url_for('login') }}">Sign in</a></li>
<li><a href="{{ url_for('call_api') }}">Call Graph via OBO</a></li>
</ol>
<pre>{{ me or "No data" }}</pre>
"""

@app.get("/")
def index():
    me = session.get("me_json")
    return render_template_string(INDEX_HTML, me=me)

@app.get("/login")
def login():
    msal_app = build_msal_app()
    flow = msal_app.initiate_auth_code_flow(
        scopes=[BACKEND_SCOPE],  # バックエンドAPIに対する委任スコープ
        redirect_uri=FRONTEND_REDIRECT_URI,
    )
    session["auth_flow"] = flow
    return redirect(flow["auth_uri"])

@app.get("/auth/redirect")
def auth_redirect():
    flow = session.get("auth_flow", {})
    msal_app = build_msal_app()
    result = msal_app.acquire_token_by_auth_code_flow(flow, request.args)
    if "access_token" not in result:
        return jsonify({"error": "login failed", "detail": result}), 400
    session["user_at"] = result["access_token"]  # バックエンドAPI用のユーザーアクセストークン
    return redirect(url_for("call_api"))

@app.get("/call")
def call_api():
    user_at = session.get("user_at")
    if not user_at:
        return redirect(url_for("login"))

    # バックエンドAPI を呼ぶ（ユーザーのアクセストークンを転送）
    resp = requests.get(f"{API_BASE}/api/me", headers={"Authorization": f"Bearer {user_at}"})
    session["me_json"] = resp.json()
    return redirect(url_for("index"))

# 見やすいエイリアス
call_api = app.route("/call_api")(call_api)

if __name__ == "__main__":
    app.run(port=5000, debug=True)
