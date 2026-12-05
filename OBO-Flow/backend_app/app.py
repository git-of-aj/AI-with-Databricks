# backend_app/app.py
import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import requests
from msal import ConfidentialClientApplication

load_dotenv()  # .env の読み込み

TENANT_ID = os.getenv("TENANT_ID")
BACKEND_CLIENT_ID = os.getenv("BACKEND_CLIENT_ID")
BACKEND_CLIENT_SECRET = os.getenv("BACKEND_CLIENT_SECRET")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
GRAPH_SCOPES = ["https://graph.microsoft.com/User.Read"]

app = Flask(__name__)

cca = ConfidentialClientApplication(
    client_id=BACKEND_CLIENT_ID,
    client_credential=BACKEND_CLIENT_SECRET,
    authority=AUTHORITY,
)

@app.get("/api/me")
def get_me():
    # フロントからの Authorization: Bearer <user_access_token>
    authz = request.headers.get("Authorization", "")
    if not authz.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401
    user_access_token = authz.split(" ", 1)[1]

    # OBO で Graph 用アクセストークン取得
    result = cca.acquire_token_on_behalf_of(
        user_assertion=user_access_token,
        scopes=GRAPH_SCOPES
    )
    if "access_token" not in result:
        # 条件付きアクセスやMFAで step-up が必要な場合などはここにエラー詳細が来る
        return jsonify({"error": "OBO failed", "detail": result}), 500

    graph_token = result["access_token"]

    # Graph /me 呼び出し
    graph_resp = requests.get(
        "https://graph.microsoft.com/v1.0/me",
        headers={"Authorization": f"Bearer {graph_token}"}
    )
    return jsonify(graph_resp.json()), graph_resp.status_code


if __name__ == "__main__":
    app.run(port=5001, debug=True)
