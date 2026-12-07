# Bot Telegram chi de tai cac tool mien phi — chay tren Vercel (Python serverless).
#
# Telegram gui moi tin nhan den day bang HTTPS POST, ham xu ly xong tra ve
# 200 ngay. Bot KHONG cap key ban quyen, KHONG luu du lieu nguoi dung.
# Link tai lay dong tu GitHub API public (releases/latest) nen moi lan
# ra ban moi bot tu tro dung ban moi nhat; neu GitHub khong tra duoc thi
# dung link cung du phong trong api/tools.py.
# Vi sao dung link thay vi gui file: file .zip ban 0.6.0 nang 108 MB,
# vuot gioi han 50 MB cua Telegram Bot API khi bot gui file.
#
# Bien moi truong can dat tren Vercel (Settings -> Environment Variables):
#   TELEGRAM_BOT_TOKEN  token cua bot tai tool (lay tu @BotFather)
#   WEBHOOK_SECRET      (tuy chon) chuoi bat ky ban tu dat, dung de
#                       Telegram chung minh tin gui den that la tu Telegram
# KHONG BAO GIO ghi token vao code hay commit len git.

import html
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tools import TOOLS  # noqa: E402

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip().strip('"').strip("'")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "").strip().strip('"').strip("'")

GITHUB_API = "https://api.github.com"
RELEASE_CACHE_TTL = 600  # giay — cache de khong goi GitHub API moi lan bam /start
_release_cache: dict = {}


def log(msg: str) -> None:
    print(msg, flush=True)


# ------------------------------------------------------------------ GitHub
def _github_latest(repo: str) -> dict | None:
    """Tra ve release moi nhat cua repo (tag + danh sach asset), hoac None neu loi."""
    now = time.time()
    cached = _release_cache.get(repo)
    if cached and now - cached["at"] < RELEASE_CACHE_TTL:
        return cached["release"]
    release = None
    try:
        url = f"{GITHUB_API}/repos/{repo}/releases/latest"
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "tmp-studio-colab-download-bot",
        })
        with urllib.request.urlopen(req, timeout=10) as resp:
            release = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001 - GitHub loi thi dung link du phong
        log(f"Cảnh báo: không đọc được release mới nhất của {repo}: {exc}")
    _release_cache[repo] = {"at": now, "release": release}
    return release


def _find_asset_url(assets: list, suffix: str) -> str | None:
    for asset in assets or []:
        name = asset.get("name") or ""
        if name.endswith(suffix):
            return asset.get("browser_download_url")
    return None


def tool_downloads(tool: dict) -> dict:
    """Tra ve {"version", "exe_url", "zip_url"} — uu tien GitHub API, loi thi fallback."""
    fallback = tool["fallback"]
    release = _github_latest(tool["repo"])
    if release:
        assets = release.get("assets") or []
        exe_url = _find_asset_url(assets, ".exe")
        zip_url = _find_asset_url(assets, ".zip")
        if exe_url and zip_url:
            return {
                "version": release.get("tag_name") or fallback["tag"],
                "exe_url": exe_url,
                "zip_url": zip_url,
            }
        log(f"Cảnh báo: release {tool['repo']} thiếu asset .exe/.zip, dùng link dự phòng.")
    return {
        "version": fallback["tag"],
        "exe_url": fallback["exe_url"],
        "zip_url": fallback["zip_url"],
    }


# ------------------------------------------------------------------ Telegram
def tg_api(method: str, payload: dict) -> dict:
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send(chat_id: int, text: str, reply_markup: dict | None = None) -> None:
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    tg_api("sendMessage", payload)


def edit(chat_id: int, message_id: int, text: str, reply_markup: dict | None = None) -> None:
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    tg_api("editMessageText", payload)


HELP_TEXT = (
    "Bot này chỉ để tải các tool miễn phí.\n\n"
    "Gõ /start để xem danh sách tool, bấm nút tải để lấy bản mới nhất.\n\n"
    "Bot không cấp key bản quyền. Muốn lấy key kích hoạt TMP Studio Colab, "
    "bạn nhắn bot @key_TMPColab_bot."
)


def tool_keyboard(tool: dict, dl: dict) -> dict:
    return {"inline_keyboard": [
        [{"text": "⬇️ Bản cài đặt (.exe)", "url": dl["exe_url"]}],
        [{"text": "⬇️ Bản .zip", "url": dl["zip_url"]}],
        [{"text": "📖 Hướng dẫn", "url": tool["guide_url"]}],
        [{"text": "⬅️ Danh sách tool", "callback_data": "list"}],
    ]}


def tool_text(tool: dict, dl: dict) -> str:
    return (
        f"<b>{html.escape(tool['name'])}</b> — {html.escape(tool['tagline'])}\n"
        f"Phiên bản mới nhất: <b>{html.escape(dl['version'])}</b>\n\n"
        f"{html.escape(tool['description'])}"
    )


def send_tool(chat_id: int, tool: dict) -> None:
    dl = tool_downloads(tool)
    send(chat_id, tool_text(tool, dl), tool_keyboard(tool, dl))


LIST_TEXT = "Chọn tool để tải:"


def tool_list_keyboard() -> dict:
    return {"inline_keyboard": [
        [{"text": tool["name"], "callback_data": f"tool:{tool['id']}"}]
        for tool in TOOLS
    ]}


def send_tool_list(chat_id: int) -> None:
    # Luon hien danh sach truoc, ke ca khi moi chi co 1 tool — bam vao
    # tool moi thay the chi tiet (nut Bam cai dat / Ban .zip / Huong dan).
    send(chat_id, LIST_TEXT, tool_list_keyboard())


def edit_tool_list(chat_id: int, message_id: int) -> None:
    edit(chat_id, message_id, LIST_TEXT, tool_list_keyboard())


def handle_callback(query: dict) -> None:
    msg = query.get("message") or {}
    chat = msg.get("chat") or {}
    if chat.get("type") != "private":
        return
    chat_id = chat.get("id")
    message_id = msg.get("message_id")
    data = query.get("data") or ""
    if data == "list":
        if chat_id and message_id:
            try:
                edit_tool_list(chat_id, message_id)
            except Exception as exc:  # noqa: BLE001
                log(f"Cảnh báo: không về được danh sách tool: {exc}")
    else:
        tool = next((t for t in TOOLS if data == f"tool:{t['id']}"), None)
        if tool and chat_id and message_id:
            dl = tool_downloads(tool)
            try:
                edit(chat_id, message_id, tool_text(tool, dl), tool_keyboard(tool, dl))
            except Exception as exc:  # noqa: BLE001 - vd tin nhan khong doi, van tra loi callback
                log(f"Cảnh báo: không sửa được tin nhắn tool {tool['id']}: {exc}")
    try:
        tg_api("answerCallbackQuery", {"callback_query_id": query["id"]})
    except Exception as exc:  # noqa: BLE001
        log(f"Cảnh báo: không trả lời được callback: {exc}")


def handle_update(update: dict) -> None:
    query = update.get("callback_query") or {}
    if query:
        handle_callback(query)
        return
    msg = update.get("message") or update.get("edited_message") or {}
    chat = msg.get("chat") or {}
    if chat.get("type") != "private":
        return
    chat_id = chat.get("id")
    text = (msg.get("text") or "").strip()
    if not text:
        return
    if text.startswith("/start"):
        send_tool_list(chat_id)
    elif text.startswith("/help"):
        send(chat_id, HELP_TEXT)
    else:
        send(chat_id, "Gõ /start để xem danh sách tool nhé.")


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"ok": True, "bot": "tmp-studio-colab-download-bot"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            if WEBHOOK_SECRET:
                got = self.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
                if got != WEBHOOK_SECRET:
                    self.send_response(403)
                    self.end_headers()
                    return
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            update = json.loads(raw.decode("utf-8"))
            handle_update(update)
        except Exception as exc:  # noqa: BLE001 - tra 200 de Telegram khong gui lai lien tuc
            log(f"Lỗi xử lý update: {exc}")
        body = json.dumps({"ok": True}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # tắt log mặc định của BaseHTTPRequestHandler
        pass
