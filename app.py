import json
import os
import traceback
from datetime import date

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from flask import Flask, jsonify, render_template, request
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage

load_dotenv()

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_PATH = os.path.join(BASE_DIR, "credentials.json")
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
TASK_SHEET_NAME = "Tasks"
TASK_COLUMNS = [
    "id",
    "日付",
    "タスク名",
    "内容",
    "繰り返し",
    "期限",
    "色",
    "完了",
    "通知対象",
]
LINE_CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET")
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN) if LINE_CHANNEL_ACCESS_TOKEN else None
handler = WebhookHandler(LINE_CHANNEL_SECRET or "")

GSPREAD_SCOPES = (
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
)

_gspread_client = None


@app.route("/")
def index():
    return render_template("index.html")


def get_gspread_client():
    global _gspread_client
    if _gspread_client is not None:
        return _gspread_client

    json_str = (os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON") or "").strip()
    if json_str:
        info = json.loads(json_str)
        creds = Credentials.from_service_account_info(info, scopes=GSPREAD_SCOPES)
        _gspread_client = gspread.authorize(creds)
        return _gspread_client

    if os.path.exists(CREDENTIALS_PATH):
        _gspread_client = gspread.service_account(filename=CREDENTIALS_PATH)
        return _gspread_client

    raise FileNotFoundError(
        "Google認証情報がありません。"
        "Renderでは環境変数 GOOGLE_SERVICE_ACCOUNT_JSON を設定するか、"
        "ローカルでは credentials.json を配置してください。"
    )


def get_tasks_sheet():
    if not SPREADSHEET_ID:
        raise ValueError("SPREADSHEET_ID が設定されていません")

    client = get_gspread_client()
    spreadsheet = client.open_by_key(SPREADSHEET_ID)
    return spreadsheet.worksheet(TASK_SHEET_NAME)


def get_tasks():
    sheet = get_tasks_sheet()
    values = sheet.get_all_values()
    if not values:
        return []

    headers = values[0]
    tasks = []
    for row in values[1:]:
        padded_row = row + [""] * (len(headers) - len(row))
        tasks.append(dict(zip(headers, padded_row)))
    return tasks


def add_task(task_data):
    sheet = get_tasks_sheet()
    row = [task_data.get(column, "") for column in TASK_COLUMNS]
    sheet.append_row(row, value_input_option="USER_ENTERED")
    return row


def get_today_tasks():
    today = date.today().isoformat()
    tasks = get_tasks()
    return [task for task in tasks if str(task.get("日付", "")).strip() == today]


def build_today_message(tasks):
    if not tasks:
        return "今日のタスクはありません。"
    lines = ["今日のタスク"]
    for task in tasks:
        task_name = (task.get("タスク名") or "").strip() or "（タスク名未設定）"
        lines.append(f"・{task_name}")
    return "\n".join(lines)


def reply_line_message(reply_token, message_text):
    if not line_bot_api:
        raise ValueError("LINE_CHANNEL_ACCESS_TOKEN が設定されていません")
    line_bot_api.reply_message(reply_token, TextSendMessage(text=message_text))


@app.route("/api/tasks", methods=["GET"])
def api_get_tasks():
    try:
        tasks = get_tasks()
        return jsonify({"success": True, "tasks": tasks}), 200
    except Exception as e:
        print("API TASKS ERROR:", e)
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/tasks", methods=["POST"])
def api_add_task():
    task_data = request.get_json(silent=True)
    if not isinstance(task_data, dict):
        return (
            jsonify({"success": False, "error": "リクエストのJSON形式が正しくありません"}),
            400,
        )

    try:
        add_task(task_data)
        return jsonify({"success": True, "message": "タスクを追加しました"}), 201
    except Exception as e:
        print("API TASKS ERROR:", e)
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/webhook", methods=["POST"])
def webhook():
    if not handler:
        return jsonify({"success": False, "error": "LINE_CHANNEL_SECRET が設定されていません"}), 500

    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        return jsonify({"success": False, "error": "署名検証に失敗しました"}), 400
    except Exception as e:
        print("WEBHOOK ERROR:", e)
        traceback.print_exc()
        return "OK", 200

    return jsonify({"success": True}), 200


@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    user_text = (event.message.text or "").strip()
    if user_text == "今日":
        today_tasks = get_today_tasks()
        reply_text = build_today_message(today_tasks)
    else:
        reply_text = "「今日」と送ると、今日のタスクを確認できます。"

    reply_line_message(event.reply_token, reply_text)


if __name__ == "__main__":
    app.run(debug=True)
