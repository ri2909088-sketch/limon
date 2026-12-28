import requests
import time
import json
import os
import sqlite3
import uuid
import threading
import random
import re
import html
import pyotp
from collections import Counter 
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime 
from urllib.parse import urljoin, quote, unquote, urlparse
from flask import Flask
# ==========================================
# Configuration (Token & Owner ID)
# ==========================================
TOKEN = os.environ.get("BOT_TOKEN", "8797488348:AAHLNqkqyNTkXznbHxAwGW_XI-_YmWC2VUc")
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"

OWNER_ID = int(os.environ.get("OWNER_ID", "8239001454"))
BOT_USERNAME = os.environ.get("BOT_USERNAME", "@number857_bot")
DB_FILE = "bot_data.json"
LOCAL_DB_FILE = "bot_store.db"

# ==========================================
# Premium Emoji Database
# ==========================================
PEM = {
    "ok": '<tg-emoji emoji-id="5462919317832082236">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5258226313285607065">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5462935376714802451">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5429184896637607413">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5258362837411045098">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5257965810634202885">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5309881416803166209">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5429184896637607413">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5460978422111021593">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="5229085643082056010">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5429151133899695790">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5258216851472654189">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5260730055880876557">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5258130763148172425">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5431757002227326599">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5463386283856373524">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5258476306152038031">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5258331647358540449">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5226513232549664618">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5258509201306557640">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5258185631355378853">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5258337316715373336">👋</tg-emoji>',
    "dash_user": '<tg-emoji emoji-id="5260399854500191689">⭐</tg-emoji>',
    "dash_batch": '<tg-emoji emoji-id="5257969839313526622">⭐</tg-emoji>',
    "dash_upload": '<tg-emoji emoji-id="5260687681733533075">⭐</tg-emoji>',
    "dash_assign": '<tg-emoji emoji-id="6267291337171670780">⭐</tg-emoji>',
    "dash_panels": '<tg-emoji emoji-id="5287292843763713628">⭐</tg-emoji>',
    "dash_overview": '<tg-emoji emoji-id="5253959125838090076">⭐</tg-emoji>'
}

W_METHOD_EMOJIS = {
    "bkash": "6199359677696842417",
    "nagad": "6197474358852590571",
}
DEFAULT_W_METHOD_EMOJI = "5460978422111021593"

GLOBAL_BODY_EMOJIS = {
    "➖": "5870818207383686839", "🚫": "5258226313285607065", "😒": "5462989862669920629",
    "🖥": "5429151133899695790", "🌐": "5463386283856373524", "🌟": "5258185631355378853",
    "🕓": "5258105663359294787", "⌛": "5231265076991769644", "💬": "5429151133899695790",
    "🔐": "5258476306152038031", "🍏": "5258331647358540449", "❔": "5463273785777988426",
    "⚠️": "5462935376714802451", "🔥": "5460729485806544570", "💸": "5460978422111021593",
    "🥚": "5258216851472654189", "👨‍⚖": "5462989862669920629", "🐁": "5359625367248184820",
    "🧻": "5258130763148172425", "⚗": "5463245043856844354", "🛴": "5258073068852485953",
    "📊": "5429184896637607413", "🔢": "5226513232549664618", "👤": "5258362837411045098",
    "📁": "5257965810634202885", "🚀": "5309881416803166209", "💎": "5229085643082056010",
    "📍": "5258509201306557640", "👋": "5258337316715373336", "✅": "5462919317832082236",
    "1️⃣": "5226513232549664618", "2️⃣": "5226513232549664618", "3️⃣": "5226513232549664618",
    "4️⃣": "5226513232549664618", "5️⃣": "5226513232549664618", "6️⃣": "5226513232549664618",
    "7️⃣": "5226513232549664618", "8️⃣": "5226513232549664618", "9️⃣": "5226513232549664618",
    "🔤": "5258477770735885832", "📣": "5462950031143216831", "📤": "5431757002227326599",
    "✨": "5258185631355378853", "🔹": "5462912132351797094", "🎙": "5462950031143216831",
    "💴": "5212965153351416198", "📅": "5258105663359294787", "📴": "5429151133899695790",
    "✏️": "5395444784611480792", "📱": "5258331647358540449", "🔗": "5260730055880876557",
    "❌": "5258226313285607065", "⚙️": "5258216851472654189", "🫂": "5258513401784573443",
    "➕": "5429450987041463356", "🗑": "5258130763148172425", "🎁": "5229085643082056010",
    "➤": "5260450573768990626", "🏢": "5257963315258204021", "💳": "5460978422111021593",
    "📝": "5258331647358540449", "🛡": "5285087932107989972", "🤝": "5258513401784573443",
    "💰": "5212965153351416198", "👀": "5463200135678796607", "🕹": "5258508428212445001",
    "🟢": "5462906239656666557", "🧪": "5463245043856844354", "🎨": "5258450450448915742",
    "📂": "5257969839313526622", "🌍": "5780471598922337683", "📌": "5318986077455795572",
    "📢": "5789428375261023681", "🆔": "5226513232549664618", "📈": "5429184896637607413",
    "🔔": "5462950031143216831", "🏦": "5460978422111021593", "🧾": "5258331647358540449",
    "👨‍⚖️": "5462989862669920629", "🔍": "5463273785777988426",
    "🔑": "5197288647275071607"
}

DEFAULT_CUSTOM_MESSAGES = {
    "start": {"text": (f"{PEM['rocket']} <b>GET STARTED, {{name}}!</b>\n\n"
                        f"<b>Your stats</b>\n"
                        f"{PEM['money']} {{bal}}  •  {PEM['num']} {{otp}} OTP  •  {PEM['star']} {{ref}} refer\n\n"
                        f"<b>How to use</b>\n"
                        "1\ufe0f\u20e3 <b>GET NUMBER</b> \u099a\u09be\u09aa\u09c1\u09a8\n"
                        "2\ufe0f\u20e3 \u09a8\u09be\u09ae\u09cd\u09ac\u09be\u09b0 \u09a8\u09bf\u09a8\n"
                        "3\ufe0f\u20e3 OTP \u0986\u09b8\u09b2\u09c7 \u098f\u0996\u09be\u09a8\u09c7\u0987 \u09aa\u09be\u09ac\u09c7\u09a8\n\n"
                        f"{PEM['ok']} <i>\u09b8\u09ac \u09b0\u09c7\u09a1\u09bf \u2014 \u09b6\u09c1\u09b0\u09c1 \u0995\u09b0\u09c1\u09a8!</i>"), "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "select_country": {"text": f"📌 Select a country for {{service}}:", "buttons": []}, 
    "search_number": {"text": "◈━━━━━━━━━━━━◈\n🔍 <b>NUMBER SEARCH</b>\n◈━━━━━━━━━━━━◈\n⚡ Enter 3–9 digits to search\n━━━━━━━━━━━━━\n<b>Examples:</b>\n▸ 880\n▸ 9227373\n━━━━━━━━━━━━━\n🐉 Sakil OTP & Verify Zone Fast Lookup", "buttons": []},
    "traffic": {"text": f"{PEM['graph']} <b>Traffic Overview</b>\n\n{PEM['ok']} Available Numbers: {{avail}}\n{PEM['rocket']} Assigned Numbers: {{assigned}}", "buttons": []},
    "refer": {"text": f"➖➖➖➖➖➖➖\n« {PEM['gift']} REFER & EARN »\n➖➖➖➖➖➖➖\n{PEM['link']} YOUR LINK:\n<code>{{ref_link}}</code>\n➖➖➖➖➖➖➖\n{PEM['user']} TOTAL REFERS: <b>{{total_ref}}</b>\n➖➖➖➖➖➖➖\n{PEM['money']} PER REFER: <b>{{ref_reward}} TK</b>\n➖➖➖➖➖➖➖", "buttons": []},
    "withdrawal": {"text": "➖➖➖➖➖➖➖\n《 😒 WITHDRAWAL 》\n➖➖➖➖➖➖➖\n👋 Total Otp: {total_otp}\n➖➖➖➖➖➖➖\n🫂 Total Reffer :{total_ref}\n➖➖➖➖➖➖➖\n📅 BALANCE: {bal}৳\n➖➖➖➖➖➖➖\n🔐 MINIMUM: {min_w} ৳\n➖➖➖➖➖➖➖\nSELECT METHOD:", "buttons": []},
    "support": {"text": f"{PEM['msg']} Contact us for any help:", "buttons": []}
}

# ==========================================
# Local Database (SQLite) - Firebase removed
# Same API as before (db.collection(..).document(..)), so the rest of the code works unchanged.
# ==========================================
class _Increment:
    def __init__(self, n): self.n = n

class _FirestoreCompat:
    """Replacement for firebase_admin.firestore (only what this bot used)."""
    Increment = _Increment
    SERVER_TIMESTAMP = "__SERVER_TIMESTAMP__"

firestore = _FirestoreCompat()

class _Snap:
    def __init__(self, doc_id, data):
        self.id = doc_id
        self._data = data
    @property
    def exists(self): return self._data is not None
    def to_dict(self): return dict(self._data) if self._data is not None else None

class _DocRef:
    def __init__(self, store, coll, doc_id):
        self._s, self._c, self.id = store, coll, str(doc_id)
    def get(self): return _Snap(self.id, self._s._read(self._c, self.id))
    def set(self, data, merge=False):
        with self._s._lock:
            cur = self._s._read(self._c, self.id) if merge else None
            self._s._write(self._c, self.id, self._s._apply(cur or {}, data))
    def update(self, data):
        with self._s._lock:
            cur = self._s._read(self._c, self.id) or {}
            self._s._write(self._c, self.id, self._s._apply(cur, data))

class _Query:
    def __init__(self, store, coll):
        self._s, self._c = store, coll
        self._where, self._order, self._limit = [], None, None
    def where(self, field, op, value):
        self._where.append((field, op, value)); return self
    def order_by(self, field, direction="ASCENDING"):
        self._order = (field, str(direction).upper().startswith("DESC")); return self
    def limit(self, n):
        self._limit = n; return self
    def select(self, fields): return self
    def stream(self):
        rows = self._s._read_all(self._c)
        def ok(d):
            for f, op, v in self._where:
                x = d.get(f)
                if op == "==" and x != v: return False
                if op == "!=" and x == v: return False
                if op == ">" and not (x is not None and x > v): return False
                if op == ">=" and not (x is not None and x >= v): return False
                if op == "<" and not (x is not None and x < v): return False
                if op == "<=" and not (x is not None and x <= v): return False
            return True
        rows = [(i, d) for i, d in rows if ok(d)]
        if self._order:
            f, desc = self._order
            rows = [(i, d) for i, d in rows if f in d]
            rows.sort(key=lambda r: r[1].get(f) or 0, reverse=desc)
        if self._limit: rows = rows[:self._limit]
        return iter([_Snap(i, d) for i, d in rows])

class _CollRef(_Query):
    def document(self, doc_id): return _DocRef(self._s, self._c, doc_id)

class LocalDB:
    def __init__(self, path):
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("CREATE TABLE IF NOT EXISTS docs (coll TEXT, id TEXT, data TEXT, PRIMARY KEY (coll, id))")
        self._conn.commit()
    def collection(self, name): return _CollRef(self, name)
    @staticmethod
    def _apply(cur, data):
        out = dict(cur)
        for k, v in data.items():
            if isinstance(v, _Increment): out[k] = (out.get(k) or 0) + v.n
            elif v == firestore.SERVER_TIMESTAMP: out[k] = time.time()
            else: out[k] = v
        return out
    def _read(self, coll, doc_id):
        with self._lock:
            r = self._conn.execute("SELECT data FROM docs WHERE coll=? AND id=?", (coll, doc_id)).fetchone()
        return json.loads(r[0]) if r else None
    def _read_all(self, coll):
        with self._lock:
            rows = self._conn.execute("SELECT id, data FROM docs WHERE coll=?", (coll,)).fetchall()
        return [(i, json.loads(d)) for i, d in rows]
    def _write(self, coll, doc_id, data):
        with self._lock:
            self._conn.execute("INSERT OR REPLACE INTO docs (coll, id, data) VALUES (?,?,?)",
                               (coll, doc_id, json.dumps(data, ensure_ascii=False, default=str)))
            self._conn.commit()

db = LocalDB(LOCAL_DB_FILE)
print("✅ Local database ready (Firebase removed)")


# ==========================================
# 🌟 OTP TEMPLATE SYSTEM — admin-defined formats only
# ==========================================
DEFAULT_OTP_TEMPLATES_DATA = {}  # all built-in OTP formats removed on admin request

bot_settings = {
    "admins": [OWNER_ID],
    "panels": [], 
    "fw_groups": [], 
    "otp_link": "https://t.me/your_otp_group",  # OTP Group / channel button link
    "fresh_number_link": "",                    # blank = bot deep-link that opens Get Number
    "proxy_bot_link": "",                       # Proxy Bot button link (optional)
    "withdraw_on": True,
    "min_withdraw": 30.0,
    "otp_reward": 0.1,
    "refer_reward": 0.2,
    "service_country_rewards": {},   # {service: {country: reward}} per-country rewards
    "money_emoji_char": "💸",        # customizable money emoji shown to users
    "money_emoji_id": "5460978422111021593",  # premium emoji ID for money
    "use_blockquote_in_group": True,  # wrap group OTP messages in <blockquote>
    "cooldown": 10,
    "num_req": 3,
    "num_share": 1, 
    "support_link": "https://t.me/otprcvmethod0986748",
    "w_methods": ["bKash", "Nagad"],
    "w_group": "", 
    
    "fj_on": False,
    "fj_channels": [],
    "fj_channel_names": {},       # ⚡ Custom per-channel button labels e.g. {"@chan": "Join Now"}
    "fj_msg_text": "Please join our channels to use the bot!",  # ⚡ Editable FJ warning text
    "stex_keys": [], 
    "voltx_keys": [],
    "zenex_keys": [],
    "search_countries": [],
    "stex_services": {},
    "voltx_services": {},
    "zenex_services": {},
    "zenex_search_countries": [],
    "stex_auto": False,
    "stex_console_forward": False,
    "console_forward_services": {},  # {provider: {service_name: bool}}
    "voltx_auto": False,
    "voltx_console_forward": False,
    "zenex_auto": False,
    "zenex_console_forward": False,
    "zenex_random_otp": False,
    "yehub_auto": False,
    "yehub_console_forward": False,
    "yehub_keys": [],
    "nexusx_keys": [],
    "numpanel_keys": [],
    "numpanel_public_forward": False,
    "numpanel_manual_numbers": [],
    "fastx_keys": [],
    "nexaotp_keys": [],
    "xeron_keys": [],

    # ---- Merged from allfixbot: extra admin features ----
    "maintenance_mode": False,
    "maintenance_message": "🛠 Bot is currently under maintenance. Please try again later.",
    "subscription_plans": [],
    "subscription_required": False,
    "sub_payment_methods": [],
    "pending_subs": [],
    "user_subscriptions": {},
    "full_msg_btn_text": "👀 FULL MESSAGE",
    "full_msg_btn_emoji": "5258331647358540449",
    "full_msg_btn_mode": "full_msg",
    "otp_template": "╔═══════════════╗\n║ {app} {flag} {number} #EN\n╚═══════════════╝\n\n🔑 OTP: {otp}",

    # ---- Checker feature (number status: usable / logged-in-elsewhere / banned) ----
    "checker_enabled": False,
    "checker_visible": False,
    "checker_api_url": "",
    "checker_api_key": "",
    "currency_symbol": "TK",
    "dxa_label": "DRAGON",
    "num_broadcast_template": "◈━━━━━━━━━━━━━━━◈\n⚡ <b>NUMBERS ADDED</b> ⚡\n◈━━━━━━━━━━━━━━━◈\n{flag} <b>{country}</b> ▸ {app} ({service})\n━━━━━━━━━━━━━━━\n📦 <b>Qty:</b> {count} numbers\n━━━━━━━━━━━━━━━\n/start to grab yours!",
    "yehub_services": {},
    "nexusx_services": {},
    "numpanel_services": {},
    "fastx_services": {},
    "nexaotp_services": {},
    "xeron_services": {},
    "yehub_search_countries": [],
    "nexusx_search_countries": [],
    "numpanel_search_countries": [],
    "fastx_search_countries": [],
    "nexaotp_search_countries": [],
    "xeron_search_countries": [],
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
    },
    "premium_apps": {
        "FACEBOOK": {"char": "🚫", "id": "5258226313285607065", "name": "Facebook"},
        "WHATSAPP": {"char": "🚫", "id": "5258226313285607065", "name": "WhatsApp"}
    },
    "custom_messages": DEFAULT_CUSTOM_MESSAGES.copy(),
    "otp_mask": "❖DRGN❖",
    "otp_group_template": "16",
    "otp_private_template": "16",
    "otp_templates": {},
    "otp_layout_v16_migrated": False,
    "hidden_buttons": [],
    "button_emojis": {},
    "menu_btn_names": {},
    "user_langs": {},
    # 🌟 New settings
    "num_life_minutes": 15,          # How long a number stays active (shown to user)
    "bot_brand_footer": "",          # Custom footer appended to OTP messages (leave blank to disable)
    "daily_report_on": True,         # Auto daily stats report to admin at midnight
    "test_all_panels_on": True,      # Enable "Test All Panels" feature
    # ─── Sakil OTP & Verify Zone v2: new features ───────────────────────────
    "btn_studio": {},                # Button Studio: full button customizer
    "number_blacklist": [],          # Number Blacklist: numbers never served to users
    "panel_health_alert_min": 30,    # Panel Health: alert if no OTP in X minutes
    "panel_last_otp_time": {},       # Panel Health: last OTP timestamp per panel
    # ─── v2.1 New Features ─────────────────────────────────────────────────────
    "allow_multi_number": False,     # U2: allow user to hold multiple active numbers simultaneously
    "private_otp_buttons": [],       # U3: custom inline buttons shown under private OTP messages
    "num_waiting_text": "",          # U5: custom waiting header (empty = use default)
    "num_waiting_hidden": False,     # U5: hide "Active Xmin" header row entirely
    "traffic_panel_filter": "",      # U4: which panel's traffic users see (empty = All)
    "panel_otp_counts": {},          # L2: per-panel OTP counter for daily report

    # ─── Report & Timing Settings ──────────────────────────────────────────────
    "report_interval_hours": 4,      # Auto comprehensive report interval (hours, 1-24)
    "daily_report_hour": 0,          # Daily stats report time — hour (0-23, default midnight)
    "daily_report_minute": 0,        # Daily stats report time — minute (0-59)

    # ─── Processing Message Template (Part 4 fix) ──────────────────────────────
    "processing_msg_template": "",   # Custom "PROCESSING / Finding number" text (empty = use default)

    # ─── Button Studio Row Layout ───────────────────────────────────────────────
    "btn_studio_row_layout": {},      # {group_key: int} — buttons per row for each group (1/2/3)
    "btn_studio_order": {},           # {group_key: [list of bs_keys in order]}

    # ─── Service Design (Button Studio → Service Design) ────────────────────────
    "service_design": {},             # {service_name: "primary|success|danger"} per-service button color
    "service_btn_row": 1,             # buttons per row in service selection keyboard (1/2/3)
}

FS_KEYS = [
    "admins", "panels", "fw_groups", "otp_link", "fresh_number_link", "withdraw_on", 
    "min_withdraw", "otp_reward", "refer_reward", "service_country_rewards", "money_emoji_char", "money_emoji_id", "use_blockquote_in_group", "cooldown", 
    "num_req", "num_share", "support_link", "w_methods", "w_group", "stex_keys", "voltx_keys", "zenex_keys", "search_countries", "stex_services", "voltx_services", "zenex_services", "zenex_search_countries",
    "stex_auto", "stex_console_forward", "console_forward_services", "voltx_auto", "voltx_console_forward", "zenex_auto", "zenex_console_forward", "zenex_random_otp",
    "yehub_auto", "yehub_console_forward",
    "yehub_keys", "nexusx_keys", "numpanel_keys", "numpanel_public_forward", "numpanel_manual_numbers", "fastx_keys", "nexaotp_keys", "xeron_keys",
    "yehub_services", "nexusx_services", "numpanel_services", "fastx_services", "nexaotp_services", "xeron_services",
    "yehub_search_countries", "nexusx_search_countries", "numpanel_search_countries", "fastx_search_countries", "nexaotp_search_countries", "xeron_search_countries",
    "maintenance_mode", "maintenance_message", "subscription_plans", "subscription_required", "sub_payment_methods",
    "pending_subs", "user_subscriptions", "full_msg_btn_text", "full_msg_btn_emoji", "full_msg_btn_mode",
    "otp_template", "currency_symbol", "dxa_label", "num_broadcast_template",
    "fj_on", "fj_channels", "fj_channel_names", "fj_msg_text",
    "otp_mask", "otp_group_template", "otp_private_template", "otp_templates", "otp_layout_v16_migrated", "hidden_buttons", "button_emojis",
    "menu_btn_names", "user_langs",
    "num_life_minutes", "bot_brand_footer", "daily_report_on", "test_all_panels_on",
    "checker_enabled", "checker_visible", "checker_api_url", "checker_api_key",
    "premium_flags", "premium_apps", "text_safe_emoji_ids",
    "btn_studio", "number_blacklist", "panel_health_alert_min", "panel_last_otp_time",
    # v2.1 new feature keys
    "allow_multi_number", "private_otp_buttons", "num_waiting_text", "num_waiting_hidden",
    "traffic_panel_filter", "panel_otp_counts",
    # Report timing keys
    "report_interval_hours", "daily_report_hour", "daily_report_minute",
    # Part 4: Processing template / Part 2: Button Studio row+order
    "processing_msg_template", "btn_studio_row_layout", "btn_studio_order",
    # Service Design
    "service_design", "service_btn_row",
]

# These are UI preferences, not secrets. Keep a local copy as a fallback when
# Firestore is unavailable or when an older Firestore document does not contain
# the newer Button Studio fields yet.
LOCAL_UI_SETTING_KEYS = {"btn_studio_row_layout", "btn_studio_order"}

number_batches = {}
used_numbers_list = []
stex_assigned_numbers = {} 
voltx_assigned_numbers = {}
zenex_assigned_numbers = {}
yehub_assigned_numbers = {}
nexusx_assigned_numbers = {}
numpanel_assigned_numbers = {}
fastx_assigned_numbers = {}
nexaotp_assigned_numbers = {}
xeron_assigned_numbers = {}

# 🌟 F1 FIX: INSTANT OWNER LOOKUP MAP — populated on assign, cleared on expire
# This is the FIRST lookup tried in every listener (O(1) vs O(n) iteration)
number_to_owner_map = {}   # { "88012345678": chat_id_int }
STEX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tness/@public/api"
VOLTX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
ZENEX_BASE_URL = "https://api.zenexnetwork.com"
ZENEX_WEB_URL = "https://www.zenexnetwork.com"  # Web API (global-broadcast live console)
YEHUB_BASE_URL = "https://yesms.online"
NEXUSX_BASE_URL = "https://v2.nexus-x.site"
NUMPANEL_BASE_URL = "https://numberpanel.tech"
FASTX_BASE_URL = "https://fastxotps.com"
NEXAOTP_BASE_URL = "http://nexaotpservice.com/api/v1"
# MinosMS API — replaces the old Xeron Network provider.
# API keys are entered from the admin panel and are never hardcoded here.
MINO_BASE_URL = "https://minosms.com"
SMSHADI_CR_URL = "http://147.135.212.197/crapi/had/viewstats"
total_uploaded_stats = 0
total_assigned_stats = 0
processed_otps = set() 
recent_traffic = []

# ─── Auto Range force-sync flags ─────────────────────────────────────────────
# Set to True from toggle callbacks so the console listener fires immediately
# instead of waiting for the 55-second timer.
_auto_force_sync = {"stex": False, "voltx": False, "zenex": False, "yehub": False}
user_banned_cache = {}

# ============================================================
# 🌟 IMPROVEMENT: Global helpers added for reliability & safety
# ============================================================
admin_error_log = []   # Rolling error log — shown via /admin_errors
_number_lock = threading.Lock()   # 🔒 Thread lock for number assignment — prevents race conditions
_assign_lock  = threading.Lock()  # 🌟 v2: protects total_assigned_stats from race conditions
_otp_dedup_lock = threading.Lock()  # 🔒 Thread lock for processed_otps set — prevents concurrent mutation
_referral_lock = threading.Lock()  # 🔒 prevents a referral from being counted twice

def log_admin_error(context, error, critical=False):
    """Append error to rolling log (max 20 entries). If critical=True, also push Telegram alert to all admins."""
    from datetime import datetime as _dt
    entry = f"[{_dt.now().strftime('%m-%d %H:%M:%S')}] {context}: {error}"
    admin_error_log.append(entry)
    if len(admin_error_log) > 20:
        admin_error_log.pop(0)
    if critical:
        # 🚨 Push real-time Telegram alert to all admins
        def _push():
            _alert = render_body_text(
                f"🚨 <b>BOT ALERT</b>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"⚠️ <b>Context:</b> {html.escape(str(context))}\n"
                f"❌ <b>Error:</b> <code>{html.escape(str(error))[:300]}</code>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"<i>Check /admin_errors for full log.</i>"
            )
            for _adm in bot_settings.get("admins", [OWNER_ID]):
                try:
                    send_message(_adm, _alert)
                except Exception:
                    pass
        threading.Thread(target=_push, daemon=True).start()

def get_currency_sym():
    """Return configured currency symbol (default TK). Replaces every hardcoded ৳/TK."""
    return bot_settings.get("currency_symbol", "TK")

_DEFAULT_PROCESSING_MSG = "◈ <b>PROCESSING</b> ◈\n⚡ <i>Finding your number...</i>"

def get_processing_msg():
    """Return the active Processing/Finding-number message template.
    Admin can customise it from DXA Control → Processing Template.
    If empty/not set, the original default text is used.
    """
    tpl = bot_settings.get("processing_msg_template", "").strip()
    return tpl if tpl else _DEFAULT_PROCESSING_MSG

def get_country_reward(service, country):
    """Return per-country reward for a service; falls back to global otp_reward."""
    rewards = bot_settings.get("service_country_rewards", {})
    srv_rewards = rewards.get(str(service), {})
    if str(country) in srv_rewards:
        return float(srv_rewards[str(country)])
    return float(bot_settings.get("otp_reward", 0.0))

def set_country_reward(service, country, reward):
    """Set per-country reward for a service."""
    if "service_country_rewards" not in bot_settings:
        bot_settings["service_country_rewards"] = {}
    if str(service) not in bot_settings["service_country_rewards"]:
        bot_settings["service_country_rewards"][str(service)] = {}
    bot_settings["service_country_rewards"][str(service)][str(country)] = float(reward)

def get_money_emoji():
    """Return configured money emoji character."""
    return bot_settings.get("money_emoji_char", "💸")

def get_money_emoji_id():
    """Return configured money emoji premium ID."""
    return bot_settings.get("money_emoji_id", "5460978422111021593")

# Per-number OTP dedup — prevents same OTP being resent within 10 minutes
_otp_sent_cache = {}

def is_otp_duplicate(number, otp):
    """Return True if this OTP was already delivered for this number in the last 10 min."""
    key = str(number).replace("+", "").strip()
    now = time.time()
    cache = _otp_sent_cache.get(key, {})
    # Expire old entries
    for k in [k for k, v in list(cache.items()) if now - v > 600]:
        del cache[k]
    if str(otp) in cache:
        return True
    cache[str(otp)] = now
    _otp_sent_cache[key] = cache
    return False

# Active HTTP sessions for Auto Captcha Panels
panel_sessions = {}


class PanelSessionExpired(Exception):
    """Raised only when the panel really redirects back to its login page."""


class PanelRequestError(Exception):
    """Raised for a temporary HTTP/response problem without deleting the session."""


def _panel_origin(url):
    """Return the scheme + host part used by the panel's Origin header."""
    try:
        parsed = urlparse(str(url))
        if parsed.scheme and parsed.netloc:
            return f"{parsed.scheme}://{parsed.netloc}"
    except Exception:
        pass
    return "/".join(str(url).split("/")[:3])


def _panel_response_is_login_page(response):
    """
    Detect a real login response without matching harmless words such as
    'login' in a dashboard script, menu item, or footer.
    """
    final_url = str(getattr(response, "url", "") or "")
    path = urlparse(final_url).path.lower().rstrip("/")
    if re.search(r"/(?:login|signin|sign-in)(?:\.php)?$", path):
        return True

    body = str(getattr(response, "text", "") or "")
    soup = BeautifulSoup(body[:250000], "html.parser")
    visible_text = soup.get_text(" ", strip=True).lower()
    login_markers = (
        "sign in to your account",
        "please sign in",
        "login required",
        "session expired",
        "you have been logged out",
        "invalid login",
        "invalid username or password",
    )
    # If the response clearly contains authenticated panel content, do not let
    # a harmless footer/script phrase such as "session expired" invalidate it.
    authenticated_markers = (
        "logout",
        "sms reports",
        "smscdrstats",
        "dashboard",
        "cdrs",
    )
    has_authenticated_content = any(marker in visible_text for marker in authenticated_markers)
    if any(marker in visible_text for marker in login_markers) and not has_authenticated_content:
        return True

    # A password form plus a login/sign-in label is a much safer signal than
    # searching the complete HTML for the word "login".
    has_password = bool(soup.find("input", {"type": re.compile(r"password", re.I)}))
    has_login_label = bool(re.search(r"\b(?:log\s*in|sign\s*in)\b", visible_text, re.I))
    return has_password and has_login_label


def _panel_get(session, url, headers=None, timeout=15):
    """GET a panel URL while preserving the session and classifying failures."""
    response = session.get(
        url,
        headers=headers or {},
        allow_redirects=True,
        timeout=timeout,
    )
    if response.status_code in (401, 419):
        raise PanelSessionExpired(f"Panel authentication returned HTTP {response.status_code}")
    if _panel_response_is_login_page(response):
        raise PanelSessionExpired("Panel redirected to login page")
    if response.status_code >= 400:
        raise PanelRequestError(f"Panel returned HTTP {response.status_code}")
    return response

# 🌟 sAjaxSource (AJAX/DataTable) এবং Fallback HTML Parser Helper Function
def fetch_cpt_panel_cdrs(p, session, check_url):
    login_url = p.get("login_url", "").strip()
    res = _panel_get(
        session,
        check_url,
        headers={
            "Referer": login_url or check_url,
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
        },
        timeout=15,
    )
    html_text = res.text
        
    soup = BeautifulSoup(html_text, 'html.parser')
    s_ajax_source = ""
    for script in soup.find_all("script"):
        script_text = script.string or ""
        match = re.search(r'sAjaxSource":\s*"([^"]+)"', script_text)
        if match:
            s_ajax_source = match.group(1)
            break
            
    results = []
    
    n_col_name = p.get("num_col_name", "number").lower()
    m_col_name = p.get("msg_col_name", "message").lower()
    n_idx = int(p.get("num_col_idx", 1)) - 1 if p.get("num_col_idx") else 1
    m_idx = int(p.get("msg_col_idx", 2)) - 1 if p.get("msg_col_idx") else 2

    # ৫.১ যদি sAjaxSource AJAX লিংক পাওয়া যায়
    if s_ajax_source:
        baseUrl = p.get("login_url", "").split("/client")[0].split("/login")[0].strip()
        if not baseUrl.startswith("http"):
            baseUrl = "http://" + baseUrl
            
        full_ajax_url = ""
        if s_ajax_source.startswith("http"):
            full_ajax_url = s_ajax_source
        elif s_ajax_source.startswith("/"):
            full_ajax_url = f"{baseUrl}{s_ajax_source}"
        else:
            last_slash_idx = check_url.rfind("/")
            current_dir = check_url[:last_slash_idx]
            full_ajax_url = f"{current_dir}/{s_ajax_source}"

        if "iDisplayLength" not in full_ajax_url:
            query_params = "sEcho=1&iColumns=7&iDisplayStart=0&iDisplayLength=250&sSearch=&iSortingCols=1&iSortCol_0=0&sSortDir_0=desc"
            divider = "&" if "?" in full_ajax_url else "?"
            full_ajax_url += f"{divider}{query_params}"

        ajax_headers = {
            "Referer": check_url,
            "Origin": _panel_origin(check_url),
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json, text/javascript, */*; q=0.01",
        }
        
        ajax_res = _panel_get(session, full_ajax_url, headers=ajax_headers, timeout=15)
        try:
            data_dict = ajax_res.json()
        except ValueError as exc:
            raise PanelRequestError("Panel AJAX response was not valid JSON") from exc
        if not isinstance(data_dict, dict):
            raise PanelRequestError("Panel AJAX response has an unexpected format")
        rows = data_dict.get("aaData", [])
        for row_val in rows:
            if not isinstance(row_val, list):
                continue
                
            if len(row_val) < max(n_idx, m_idx) + 1:
                continue
                
            num_val = row_val[n_idx] if (0 <= n_idx < len(row_val)) else row_val[2]
            msg_val = row_val[m_idx] if (0 <= m_idx < len(row_val)) else row_val[4]
            
            clean_num = re.sub(r'\D', '', str(num_val))
            if clean_num and 5 <= len(clean_num) <= 18:
                otp = extract_otp_code(msg_val)
                if otp and len(msg_val) > 4:
                    results.append({"number": clean_num, "message": msg_val, "otp": otp})
                    
    else:
        # ৫.২ ডাইরেক্ট HTML টেবিল থেকে রিড করার ব্যাকআপ লজিক
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if not rows: continue
            
            final_n_idx = n_idx
            final_m_idx = m_idx
            
            header_cells = rows[0].find_all(['th', 'td'])
            for i, cell in enumerate(header_cells):
                c_text = cell.get_text(strip=True).lower()
                if n_col_name in c_text: final_n_idx = i
                if m_col_name in c_text: final_m_idx = i

            for row in rows:
                cols = row.find_all(['td', 'th'])
                if all(c.name == 'th' for c in cols): continue
                
                if len(cols) > max(final_n_idx, final_m_idx):
                    num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                    msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)
                    
                    clean_num = re.sub(r'\D', '', num_text)
                    if clean_num and 5 <= len(clean_num) <= 18:
                        otp = extract_otp_code(msg_text)
                        if otp and len(msg_text) > 4:
                            results.append({"number": clean_num, "message": msg_text, "otp": otp})
                            
    return results, html_text

# Track active number sessions to expire them automatically
user_active_sessions = {}
expired_sessions = {}  # 🌟 v2: backup mapping (number→uid) kept 30 min after session expiry

def load_db():
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats, total_assigned_stats, recent_traffic
    global stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers, yehub_assigned_numbers, nexusx_assigned_numbers, numpanel_assigned_numbers, fastx_assigned_numbers, nexaotp_assigned_numbers, xeron_assigned_numbers
    fs_loaded_keys = set()
    if db:
        try:
            doc = db.collection('settings').document('bot_config').get()
            if doc.exists:
                fs_data = doc.to_dict()
                for k in FS_KEYS:
                    if k in fs_data:
                        bot_settings[k] = fs_data[k]
                        fs_loaded_keys.add(k)
                print("✅ Config Loaded from local DB!")
            else:
                fs_data = {k: bot_settings[k] for k in FS_KEYS}
                db.collection('settings').document('bot_config').set(fs_data)
                fs_loaded_keys.update(FS_KEYS)
                print("✅ Local Config Initialized!")
        except Exception as e:
            print(f"❌ Error loading from local DB: {e}")

    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding='utf-8') as f:
                data = json.load(f)
                saved_settings = data.get("bot_settings", {})
                for key, val in saved_settings.items():
                    # Firestore is the primary store for FS_KEYS, but Button
                    # Studio layout/order must also work in local-only mode.
                    # Only use the local copy when Firestore did not provide
                    # that exact key, so a valid Firestore value is not
                    # accidentally overwritten by an older local snapshot.
                    if (key not in FS_KEYS or key in LOCAL_UI_SETTING_KEYS) and key not in fs_loaded_keys:
                        if key == "custom_messages":
                            for m_key, m_val in val.items():
                                bot_settings["custom_messages"][m_key] = m_val
                        else:
                            bot_settings[key] = val
                        
                for m_key, m_val in DEFAULT_CUSTOM_MESSAGES.items():
                    if m_key not in bot_settings["custom_messages"]:
                        bot_settings["custom_messages"][m_key] = m_val
                        
                number_batches = data.get("number_batches", {})
                used_numbers_list = data.get("used_numbers_list", [])
                total_uploaded_stats = data.get("total_uploaded_stats", 0)
                total_assigned_stats = data.get("total_assigned_stats", 0)
                recent_traffic = data.get("recent_traffic", [])
                # ⚡ FIX: Restore processed_otps from DB to prevent OTP re-delivery on restart
                _saved_otps = data.get("processed_otps", [])
                if _saved_otps:
                    processed_otps.update(_saved_otps)
                    print(f"✅ Restored {len(_saved_otps)} processed OTP keys — no re-delivery on restart")

                # ⚡ FIX: assigned_numbers are cleared on startup because user sessions are
                # also reset (in-memory). Stale mappings caused OTPs to reach wrong users.
                stex_assigned_numbers = {}
                voltx_assigned_numbers = {}
                zenex_assigned_numbers = {}
                yehub_assigned_numbers = {}
                nexusx_assigned_numbers = {}
                numpanel_assigned_numbers = {}
                fastx_assigned_numbers = {}
                nexaotp_assigned_numbers = {}
                xeron_assigned_numbers = {}
                print("✅ Assigned-number maps cleared on startup (sessions reset)")

                # Restore manually-tracked numbers into active monitoring
                for _mn in bot_settings.get("numpanel_manual_numbers", []):
                    if _mn not in numpanel_assigned_numbers:
                        numpanel_assigned_numbers[_mn] = {"user": OWNER_ID, "id": "", "manual": True}
                # Migrate old numpanel_services {srv: {country: [ranges]}} → {srv: [countries]}
                for _srv, _val in bot_settings.get("numpanel_services", {}).items():
                    if isinstance(_val, dict):
                        bot_settings["numpanel_services"][_srv] = list(_val.keys())
            print("✅ Local Stock/UI DB Loaded Successfully!")
        except Exception as e:
            print(f"❌ Error loading local DB: {e}")

    # One-time migration: make the new 16-number layout active on existing
    # installations too. After this flag is set, an admin's later template
    # choice is preserved across restarts.
    if not bot_settings.get("otp_layout_v16_migrated", False):
        bot_settings["otp_group_template"] = "16"
        bot_settings["otp_private_template"] = "16"
        bot_settings["otp_layout_v16_migrated"] = True
        save_local_db()
        if db:
            try:
                db.collection("settings").document("bot_config").set({
                    "otp_group_template": "16",
                    "otp_private_template": "16",
                    "otp_layout_v16_migrated": True,
                }, merge=True)
            except Exception:
                pass

def save_local_db():
    local_settings = {k: v for k, v in bot_settings.items() if k not in FS_KEYS}
    # Keep Button Studio layout/order in bot_data.json too. This makes the
    # feature survive restarts even if Firebase is temporarily unavailable.
    for key in LOCAL_UI_SETTING_KEYS:
        if key in bot_settings:
            local_settings[key] = bot_settings[key]
    local_data = {
        "bot_settings": local_settings,
        "number_batches": number_batches,
        "used_numbers_list": used_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "stex_assigned_numbers": stex_assigned_numbers,
        "voltx_assigned_numbers": voltx_assigned_numbers,
        "zenex_assigned_numbers": zenex_assigned_numbers,
        "yehub_assigned_numbers": yehub_assigned_numbers,
        "nexusx_assigned_numbers": nexusx_assigned_numbers,
        "numpanel_assigned_numbers": numpanel_assigned_numbers,
        "fastx_assigned_numbers": fastx_assigned_numbers,
        "nexaotp_assigned_numbers": nexaotp_assigned_numbers,
        "xeron_assigned_numbers": xeron_assigned_numbers,
        # ⚡ FIX: Persist processed OTPs so bot restart doesn't re-deliver old OTPs
        "processed_otps": list(processed_otps)[-5000:],
    }
    try:
        with open(DB_FILE, "w", encoding='utf-8') as f:
            json.dump(local_data, f, indent=4)
    except Exception as e:
        pass

def _sync_fs():
    if not db: return
    fs_data = {k: bot_settings[k] for k in FS_KEYS if k in bot_settings}
    try:
        db.collection('settings').document('bot_config').set(fs_data)
    except: pass

def save_db():
    save_local_db()
    # 🌟 Firestore Save Threading: মেইন বটকে স্লো না করার জন্য ব্যাকগ্রাউন্ডে সেভ হবে
    threading.Thread(target=_sync_fs, daemon=True).start()

BACKUP_VERSION = 1
PRE_RESTORE_BACKUP_FILE = "bot_data_pre_restore_backup.json"

def build_bot_backup():
    """Build a portable JSON snapshot of bot config and local bot data.

    Active number ownership maps are intentionally excluded. Restoring them
    could deliver a later OTP to the wrong user after a restart/restore.
    """
    settings_snapshot = json.loads(
        json.dumps(bot_settings, ensure_ascii=False, default=str)
    )
    return {
        "backup_version": BACKUP_VERSION,
        "created_at": datetime.utcnow().isoformat() + "Z",
        "backup_scope": "bot_settings_and_local_data",
        "bot_settings": settings_snapshot,
        "number_batches": number_batches,
        "used_numbers_list": used_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "processed_otps": list(processed_otps)[-5000:],
    }

def send_bot_backup(chat_id):
    """Send the current bot snapshot to an admin as a JSON document."""
    try:
        backup = build_bot_backup()
        content = json.dumps(backup, ensure_ascii=False, indent=2, default=str).encode("utf-8")
        if len(content) > 20 * 1024 * 1024:
            send_message(chat_id, render_body_text(f"{PEM['no']} Backup is larger than 20 MB and cannot be sent safely."))
            return
        filename = f"bot_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        result = send_document(chat_id, filename, content)
        if result and result.get("ok"):
            send_message(
                chat_id,
                render_body_text(
                    f"{PEM['ok']} <b>Backup downloaded.</b>\n"
                    f"File: <code>{html.escape(filename)}</code>\n\n"
                    "This file contains bot settings and API keys. Keep it private."
                ),
            )
        else:
            send_message(chat_id, render_body_text(f"{PEM['no']} Backup file could not be sent."))
    except Exception as backup_error:
        log_admin_error("send_bot_backup", backup_error)
        send_message(chat_id, render_body_text(f"{PEM['no']} Backup creation failed."))

def restore_bot_backup(chat_id, document):
    """Validate and restore an uploaded JSON backup with a safety snapshot."""
    file_name = str(document.get("file_name", "backup.json"))
    if not file_name.lower().endswith(".json"):
        send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .json backup file."))
        return
    if document.get("file_size", 0) and int(document.get("file_size", 0)) > 20 * 1024 * 1024:
        send_message(chat_id, render_body_text(f"{PEM['no']} Backup file is too large. Maximum size is 20 MB."))
        return

    try:
        file_info = requests.get(
            f"{BASE_URL}/getFile?file_id={document['file_id']}", timeout=20
        ).json()
        file_path = file_info.get("result", {}).get("file_path")
        if not file_path:
            raise ValueError("Telegram file path was not returned")
        response = requests.get(f"{FILE_URL}{file_path}", timeout=30)
        if len(response.content) > 20 * 1024 * 1024:
            raise ValueError("Backup file is larger than 20 MB")
        payload = json.loads(response.content.decode("utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("bot_settings"), dict):
            raise ValueError("Invalid backup structure")
        if payload.get("backup_version") not in (None, 1):
            raise ValueError("Unsupported backup version")
        if not isinstance(payload.get("number_batches", {}), dict):
            raise ValueError("Invalid number_batches")
        if not isinstance(payload.get("used_numbers_list", []), list):
            raise ValueError("Invalid used_numbers_list")

        # Always preserve the pre-restore state locally before applying an
        # uploaded file, so the last working state can be recovered manually.
        safety_backup = build_bot_backup()
        with open(PRE_RESTORE_BACKUP_FILE, "w", encoding="utf-8") as safety_file:
            json.dump(safety_backup, safety_file, ensure_ascii=False, indent=2)

        global number_batches, used_numbers_list, total_uploaded_stats
        global total_assigned_stats, recent_traffic, processed_otps
        global stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers
        global yehub_assigned_numbers, nexusx_assigned_numbers, numpanel_assigned_numbers
        global fastx_assigned_numbers, nexaotp_assigned_numbers, xeron_assigned_numbers
        global user_active_sessions

        # Keep newly introduced defaults that may not exist in an older backup,
        # while allowing the uploaded snapshot to override saved settings.
        merged_settings = dict(bot_settings)
        merged_settings.update(payload["bot_settings"])
        bot_settings.clear()
        bot_settings.update(merged_settings)
        number_batches = payload.get("number_batches", {})
        used_numbers_list = payload.get("used_numbers_list", [])
        total_uploaded_stats = int(payload.get("total_uploaded_stats", 0) or 0)
        total_assigned_stats = int(payload.get("total_assigned_stats", 0) or 0)
        recent_traffic = payload.get("recent_traffic", [])
        processed_otps.clear()
        processed_otps.update(payload.get("processed_otps", [])[-5000:])

        # Do not restore stale active sessions or number ownership mappings.
        for _mapping in (
            stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers,
            yehub_assigned_numbers, nexusx_assigned_numbers, numpanel_assigned_numbers,
            fastx_assigned_numbers, nexaotp_assigned_numbers, xeron_assigned_numbers,
        ):
            _mapping.clear()
        user_active_sessions.clear()
        save_db()

        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        send_message(
            chat_id,
            render_body_text(
                f"{PEM['ok']} <b>Backup restored successfully.</b>\n\n"
                f"Loaded file: <code>{html.escape(file_name)}</code>\n"
                "Active number sessions were cleared safely. The previous state is saved locally as "
                f"<code>{PRE_RESTORE_BACKUP_FILE}</code>."
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Back to System Settings", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}
            ]]},
        )
    except Exception as restore_error:
        log_admin_error("restore_bot_backup", restore_error)
        send_message(
            chat_id,
            render_body_text(f"{PEM['no']} <b>Backup restore failed.</b>\n\nReason: <code>{html.escape(str(restore_error)[:300])}</code>"),
        )

load_db()

user_states = {}
temp_data = {}
user_cooldowns = {}
pending_withdrawals = {}

def _load_pending_withdrawals():
    """🌟 BUG FIX: Load pending withdrawals from Firestore on startup (were RAM-only before)."""
    global pending_withdrawals
    if not db:
        return
    try:
        docs = db.collection('withdrawals').where('status', '==', 'pending').stream()
        for doc in docs:
            d = doc.to_dict()
            pending_withdrawals[doc.id] = {
                "user_id": int(d.get("user_id", 0)),
                "amount":  float(d.get("amount", 0)),
                "method":  d.get("method", ""),
                "number":  d.get("number", ""),
                "full_name": d.get("full_name", "")
            }
    except Exception as _pwe:
        log_admin_error("_load_pending_withdrawals", _pwe)

# ==========================================
# Telegram API & Helpers
# ==========================================
tg_session = requests.Session() # 🌟 Keep-Alive Connection (Makes bot 10x faster)

def api_call(method, payload=None):
    url = f"{BASE_URL}/{method}"
    try:
        # ⚡ ULTRA FAST: Reduced timeout from 65→15s for instant response
        res = tg_session.post(url, json=payload, timeout=15)
        return res.json()
    except Exception as e:
        return {}

_TG_EMOJI_BLOCK_RE = re.compile(r'<tg-emoji emoji-id="(\d+)">(.+?)</tg-emoji>', re.S)

def _known_text_emoji_ids():
    """Premium emoji IDs already proven to render inside message text."""
    ids = set()
    for tpl in (bot_settings.get("otp_templates") or {}).values():
        if not isinstance(tpl, dict):
            continue
        for key in ("group_body", "private_body"):
            ids.update(re.findall(r'emoji-id="(\d+)"', str(tpl.get(key) or "")))
        eid = str(tpl.get("service_emoji_id") or "").strip()
        if eid.isdigit():
            ids.add(eid)
    for info in (bot_settings.get("premium_flags") or {}).values():
        eid = str((info or {}).get("id") or "")
        if eid.isdigit():
            ids.add(eid)
    for value in (PEM or {}).values():
        ids.update(re.findall(r'emoji-id="(\d+)"', str(value)))
    ids.update(str(i) for i in (bot_settings.get("text_safe_emoji_ids") or []) if str(i).isdigit())
    return ids

def _safe_text_emojis(text):
    """Swap custom emoji the bot cannot use in text (e.g. pack logos) for a safe id."""
    fallback = "5233354831984353090"
    for tpl in (bot_settings.get("otp_templates") or {}).values():
        if isinstance(tpl, dict) and str(tpl.get("service_emoji_id") or "").isdigit():
            fallback = str(tpl["service_emoji_id"])
            break
    known = _known_text_emoji_ids()
    known.add(fallback)

    def swap(match):
        eid, char = match.group(1), match.group(2)
        if eid in known:
            return match.group(0)
        return char

    return _TG_EMOJI_BLOCK_RE.sub(swap, text)

def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    text = _strip_nonpremium_emoji(text)
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = _sanitize_markup_emojis(reply_markup)
    result = api_call("sendMessage", payload)
    if isinstance(result, dict) and not result.get("ok") and "DOCUMENT_INVALID" in str(result.get("description", "")):
        payload["text"] = _safe_text_emojis(text)
        print(f"[send_message] DOCUMENT_INVALID → retried with safe emoji (chat={chat_id})")
        result = api_call("sendMessage", payload)
    return result

def send_photo(chat_id, photo_url_or_file_id, caption="", reply_markup=None, parse_mode="HTML"):
    caption = _strip_nonpremium_emoji(caption)
    payload = {"chat_id": chat_id, "photo": photo_url_or_file_id, "caption": caption, "parse_mode": parse_mode}
    if reply_markup: payload["reply_markup"] = _sanitize_markup_emojis(reply_markup)
    return api_call("sendPhoto", payload)

def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    text = _strip_nonpremium_emoji(text)
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = _sanitize_markup_emojis(reply_markup)
    result = api_call("editMessageText", payload)
    if isinstance(result, dict) and not result.get("ok"):
        desc = str(result.get("description", ""))
        if "DOCUMENT_INVALID" in desc:
            payload["text"] = _safe_text_emojis(text)
            result = api_call("editMessageText", payload)
            desc = str((result or {}).get("description", ""))
        if "message is not modified" not in desc and not result.get("ok"):
            print(f"[edit_message] chat={chat_id} msg={message_id} failed: {desc}")
    return result

def _edit_or_send(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    """Edit the message, but send a fresh one when Telegram refuses the edit."""
    result = edit_message(chat_id, message_id, text, reply_markup, parse_mode) if message_id else None
    if isinstance(result, dict) and result.get("ok"):
        return result
    desc = str((result or {}).get("description", "")) if isinstance(result, dict) else ""
    if "message is not modified" in desc:
        return result
    return send_message(chat_id, text, reply_markup, parse_mode)

def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

def answer_callback(callback_id, text="", show_alert=False):
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": _strip_nonpremium_emoji(text), "show_alert": show_alert})

def send_document(chat_id, filename, text_content):
    url = f"{BASE_URL}/sendDocument"
    files = {'document': (filename, text_content)}
    data = {'chat_id': chat_id}
    try:
        return requests.post(url, data=data, files=files, timeout=30).json()
    except:
        return {}

# 🌟 Local User List to completely remove Firebase Read Costs!
all_known_users = set()

def sync_users_list():
    global all_known_users
    try:
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users = set(json.load(f))
        if not all_known_users and db:
            for doc in db.collection('users').select([]).stream():
                all_known_users.add(doc.id)
            with open("users_list.json", "w") as f:
                json.dump(list(all_known_users), f)
    except: pass

threading.Thread(target=sync_users_list, daemon=True).start()

def _save_users_list():
    try:
        with open("users_list.json", "w") as f:
            json.dump(list(all_known_users), f)
    except: pass

def register_user_local(uid):
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)
        # 🌟 Non-blocking background save (Prevents lag)
        threading.Thread(target=_save_users_list, daemon=True).start()

def broadcast_copymessage(from_chat_id, msg_id):
    success = 0
    failed = 0
    users = list(all_known_users)
    
    # 🌟 Dedicated Connection Pool for Broadcast (Fixes Port Exhaustion & Network Lag)
    b_session = requests.Session()
    url = f"{BASE_URL}/copyMessage"
    
    for user_id in users:
        payload = {"chat_id": user_id, "from_chat_id": from_chat_id, "message_id": msg_id}
        try:
            res = b_session.post(url, json=payload, timeout=5).json()
            if res.get("ok"): success += 1
            else: failed += 1
        except:
            failed += 1
        time.sleep(0.035) # Safe speed (28 msgs/sec) to prevent Telegram Ban
        
    send_message(from_chat_id, render_body_text(f"📢 <b>Broadcast Completed!</b>\n✅ Success: {success}\n❌ Failed: {failed}\n👥 Total Sent: {len(users)}"))

_render_cache = {}
_render_cache_lock = threading.Lock()
_RENDER_CACHE_MAX = 500

# Keep Telegram premium emoji tags, but remove raw/unmapped emoji from normal
# message text and keyboard labels.  Premium button icons continue to work
# through icon_custom_emoji_id.
_RAW_EMOJI_RE = re.compile(
    r"[\U0001F1E6-\U0001F1FF\U0001F300-\U0001FAFF"
    r"\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]"
)

def _service_plain_chars():
    """Plain glyphs used as service fallbacks — these must survive emoji stripping."""
    chars = set()
    for info in (bot_settings.get("premium_apps") or {}).values():
        ch = str((info or {}).get("char") or "").strip()
        if ch:
            chars.add(ch)
    return sorted(chars, key=len, reverse=True)

_BODY_KEEP_CHARS = "🟥🟧🟨🟩🟦🟪⬛⬜🔴🟠🟡🟢🔵⚫⚪"

def _strip_nonpremium_emoji(value):
    if value is None:
        return value
    text = str(value)
    protected = {}
    for idx, ch in enumerate(_BODY_KEEP_CHARS):
        if ch and ch in text:
            token = f"\x03{idx}\x04"
            text = text.replace(ch, token)
            protected[token] = ch
    for idx, ch in enumerate(_service_plain_chars()):
        if ch and ch in text:
            token = f"\x01{idx}\x02"
            text = text.replace(ch, token)
            protected[token] = ch
    parts = re.split(r"(<tg-emoji\b[^>]*>.*?</tg-emoji>)", text, flags=re.S)
    for i, part in enumerate(parts):
        if not part.startswith("<tg-emoji"):
            parts[i] = _RAW_EMOJI_RE.sub("", part)
    text = "".join(parts)
    for token, ch in protected.items():
        text = text.replace(token, ch)
    return text

def _sanitize_markup_emojis(markup):
    if isinstance(markup, list):
        return [_sanitize_markup_emojis(item) for item in markup]
    if isinstance(markup, dict):
        result = {}
        for key, value in markup.items():
            if key == "text" and isinstance(value, str):
                result[key] = _strip_nonpremium_emoji(value)
            else:
                result[key] = _sanitize_markup_emojis(value)
        return result
    return markup

def render_start_text(chat_id, first_name=""):
    """Render the /start welcome from custom_messages['start'] with live user stats."""
    c_msg = bot_settings["custom_messages"].get("start", {}) or {}
    txt = c_msg.get("text") or ""
    if not txt:
        return render_body_text(f"{PEM['hi']} Welcome!")
    user = {}
    try:
        user = get_user(chat_id) or {}
    except Exception:
        pass
    txt = (txt
           .replace("{name}", first_name or user.get("first_name") or "User")
           .replace("{id}", str(chat_id))
           .replace("{bal}", f"{float(user.get('balance', 0) or 0):g} {get_currency_sym()}")
           .replace("{otp}", str(user.get("total_otps", 0) or 0))
           .replace("{ref}", str(user.get("total_refers", 0) or 0)))
    return render_body_text(txt)

def render_body_text(text):
    if not text: return str(text)
    _key = str(text)
    # ⚡ Cache hit — instant return (avoids 70+ regex ops per call)
    with _render_cache_lock:
        if _key in _render_cache:
            return _render_cache[_key]
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', _key)
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
            parts[i] = _strip_nonpremium_emoji(parts[i])
    result = "".join(parts)
    with _render_cache_lock:
        if len(_render_cache) >= _RENDER_CACHE_MAX:
            # Evict oldest 100 entries
            for k in list(_render_cache.keys())[:100]:
                del _render_cache[k]
        _render_cache[_key] = result
    return result

# ==========================================
# 🌍 MULTI-LANGUAGE & CURRENCY SYSTEM
# ==========================================
user_languages = {}  # {str(user_id): "en"/"hi"/"bn"/...}

TRANSLATIONS = {
    "en": {"get_number":"GET NUMBER","search_number":"Search Number","traffic":"TRAFFIC","two_fa":"2FA ONLINE","refer":"Refer","withdrawal":"WITHDRAWAL","support":"SUPPORT","select_lang":"🌍 Select Your Language","lang_set":"✅ Language set to English!","welcome":"✅ Welcome! You can now use the bot.","wd_title":"💸 WITHDRAWAL","wd_balance":"💰 Balance","wd_min":"🔐 Minimum","wd_otps":"👋 Total OTPs","wd_refs":"🫂 Total Refers","wd_method":"SELECT METHOD","curr_sym":"TK","curr_rate":1.0},
    "hi": {"get_number":"नंबर लें","search_number":"नंबर खोजें","traffic":"ट्रैफिक","two_fa":"2FA ऑनलाइन","refer":"रेफर","withdrawal":"निकासी","support":"सहायता","select_lang":"🌍 अपनी भाषा चुनें","lang_set":"✅ भाषा हिंदी में सेट हुई!","welcome":"✅ स्वागत! आप अब बॉट उपयोग कर सकते हैं।","wd_title":"💸 निकासी","wd_balance":"💰 बैलेंस","wd_min":"🔐 न्यूनतम","wd_otps":"👋 कुल OTP","wd_refs":"🫂 कुल रेफर","wd_method":"तरीका चुनें","curr_sym":"INR","curr_rate":1.0},
    "bn": {"get_number":"নম্বর নিন","search_number":"নম্বর খুঁজুন","traffic":"ট্রাফিক","two_fa":"2FA অনলাইন","refer":"রেফার","withdrawal":"উইথড্রয়াল","support":"সাপোর্ট","select_lang":"🌍 আপনার ভাষা বেছে নিন","lang_set":"✅ ভাষা বাংলায় সেট হয়েছে!","welcome":"✅ স্বাগতম! আপনি এখন বট ব্যবহার করতে পারবেন।","wd_title":"💸 উইথড্রয়াল","wd_balance":"💰 ব্যালেন্স","wd_min":"🔐 সর্বনিম্ন","wd_otps":"👋 মোট OTP","wd_refs":"🫂 মোট রেফার","wd_method":"পদ্ধতি বেছে নিন","curr_sym":"TK","curr_rate":1.0},
    "ar": {"get_number":"احصل على رقم","search_number":"بحث عن رقم","traffic":"حركة المرور","two_fa":"2FA أونلاين","refer":"إحالة","withdrawal":"سحب","support":"دعم","select_lang":"🌍 اختر لغتك","lang_set":"✅ تم تعيين اللغة إلى العربية!","welcome":"✅ مرحباً! يمكنك الآن استخدام البوت.","wd_title":"💸 سحب","wd_balance":"💰 الرصيد","wd_min":"🔐 الحد الأدنى","wd_otps":"👋 إجمالي OTP","wd_refs":"🫂 إجمالي الإحالات","wd_method":"اختر الطريقة","curr_sym":"SAR","curr_rate":0.035},
    "ur": {"get_number":"نمبر لیں","search_number":"نمبر تلاش کریں","traffic":"ٹریفک","two_fa":"2FA آن لائن","refer":"ریفر","withdrawal":"نکاسی","support":"مدد","select_lang":"🌍 اپنی زبان چنیں","lang_set":"✅ زبان اردو میں سیٹ ہو گئی!","welcome":"✅ خوش آمدید! اب آپ بوٹ استعمال کر سکتے ہیں۔","wd_title":"💸 نکاسی","wd_balance":"💰 بیلنس","wd_min":"🔐 کم از کم","wd_otps":"👋 کل OTP","wd_refs":"🫂 کل ریفر","wd_method":"طریقہ چنیں","curr_sym":"PKR","curr_rate":0.28},
    "tr": {"get_number":"Numara Al","search_number":"Numara Ara","traffic":"Trafik","two_fa":"2FA Online","refer":"Davet Et","withdrawal":"Çekim","support":"Destek","select_lang":"🌍 Dilinizi Seçin","lang_set":"✅ Dil Türkçe olarak ayarlandı!","welcome":"✅ Hoş geldiniz! Artık botu kullanabilirsiniz.","wd_title":"💸 Çekim","wd_balance":"💰 Bakiye","wd_min":"🔐 Minimum","wd_otps":"👋 Toplam OTP","wd_refs":"🫂 Toplam Davet","wd_method":"Yöntem Seç","curr_sym":"TRY","curr_rate":0.32},
    "ru": {"get_number":"Получить номер","search_number":"Поиск номера","traffic":"Трафик","two_fa":"2FA Онлайн","refer":"Реферал","withdrawal":"Вывод","support":"Поддержка","select_lang":"🌍 Выберите язык","lang_set":"✅ Язык установлен: Русский!","welcome":"✅ Добро пожаловать!","wd_title":"💸 Вывод","wd_balance":"💰 Баланс","wd_min":"🔐 Минимум","wd_otps":"👋 Всего OTP","wd_refs":"🫂 Всего рефералов","wd_method":"Выберите метод","curr_sym":"RUB","curr_rate":0.93},
    "es": {"get_number":"Obtener número","search_number":"Buscar número","traffic":"Tráfico","two_fa":"2FA Online","refer":"Referir","withdrawal":"Retiro","support":"Soporte","select_lang":"🌍 Selecciona tu idioma","lang_set":"✅ Idioma configurado en Español!","welcome":"✅ ¡Bienvenido!","wd_title":"💸 Retiro","wd_balance":"💰 Saldo","wd_min":"🔐 Mínimo","wd_otps":"👋 Total OTPs","wd_refs":"🫂 Total Referidos","wd_method":"Seleccionar método","curr_sym":"USD","curr_rate":0.0095},
    "id": {"get_number":"Dapatkan Nomor","search_number":"Cari Nomor","traffic":"Trafik","two_fa":"2FA Online","refer":"Referral","withdrawal":"Tarik Dana","support":"Dukungan","select_lang":"🌍 Pilih Bahasa Anda","lang_set":"✅ Bahasa diatur ke Indonesia!","welcome":"✅ Selamat datang!","wd_title":"💸 Tarik Dana","wd_balance":"💰 Saldo","wd_min":"🔐 Minimum","wd_otps":"👋 Total OTP","wd_refs":"🫂 Total Referral","wd_method":"Pilih Metode","curr_sym":"IDR","curr_rate":155.0},
    "fr": {"get_number":"Obtenir un numéro","search_number":"Rechercher","traffic":"Trafic","two_fa":"2FA Online","refer":"Parrainer","withdrawal":"Retrait","support":"Assistance","select_lang":"🌍 Choisissez votre langue","lang_set":"✅ Langue réglée sur Français!","welcome":"✅ Bienvenue!","wd_title":"💸 Retrait","wd_balance":"💰 Solde","wd_min":"🔐 Minimum","wd_otps":"👋 Total OTPs","wd_refs":"🫂 Total Parrainages","wd_method":"Sélectionner la méthode","curr_sym":"EUR","curr_rate":0.0088}
}
LANG_FLAGS = {"en":"🇬🇧","hi":"🇮🇳","bn":"🇧🇩","ar":"🇸🇦","ur":"🇵🇰","tr":"🇹🇷","ru":"🇷🇺","es":"🇪🇸","id":"🇮🇩","fr":"🇫🇷"}
LANG_NAMES = {"en":"English","hi":"हिंदी","bn":"বাংলা","ar":"العربية","ur":"اردو","tr":"Türkçe","ru":"Русский","es":"Español","id":"Indonesia","fr":"Français"}

def get_user_lang(user_id):
    uid = str(user_id)
    if uid in user_languages: return user_languages[uid]
    lang = bot_settings.get("user_langs", {}).get(uid, "")
    if lang: user_languages[uid] = lang
    return lang

def set_user_lang(user_id, lang_code):
    uid = str(user_id)
    user_languages[uid] = lang_code
    if "user_langs" not in bot_settings: bot_settings["user_langs"] = {}
    bot_settings["user_langs"][uid] = lang_code
    save_db()

def tr(user_id, key, **kwargs):
    lang = get_user_lang(user_id) or "en"
    text = TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, TRANSLATIONS["en"].get(key, key))
    for k, v in kwargs.items(): text = text.replace("{" + k + "}", str(v))
    return text

# ══════════════════════════════════════════════════════════════
# Mapping: old menu_btn_names key → Button Studio bs_key
# Used by get_menu_btn_name() and normalize_menu_text() so that
# btn_studio renames are respected everywhere, not just in main_menu()
# ══════════════════════════════════════════════════════════════
_MENU_OLD_TO_BS = {
    "get_number":    "menu_get_number",
    "search_number": "menu_search",
    "traffic":       "menu_traffic",
    "two_fa":        "menu_2fa",
    "refer":         "menu_refer",
    "withdrawal":    "menu_withdrawal",
    "support":       "menu_support",
    "profile":       "menu_profile",
}
_MENU_DEFAULTS = {
    "get_number":    "GET NUMBER",
    "search_number": "Search Number",
    "traffic":       "TRAFFIC",
    "two_fa":        "2FA ONLINE",
    "refer":         "Refer",
    "withdrawal":    "WITHDRAWAL",
    "support":       "SUPPORT",
    "profile":       "MY PROFILE",
}

# Accept legacy spellings from older saved keyboards, but always persist one
# canonical key.  This prevents a renamed button from being saved under a
# key that main_menu() or normalize_menu_text() does not read.
_MENU_KEY_ALIASES = {
    "2fa": "two_fa",
    "withdraw": "withdrawal",
    "withdrowal": "withdrawal",
}

def canonical_menu_key(key):
    key = str(key or "").strip()
    return _MENU_KEY_ALIASES.get(key, key)

def get_menu_btn_name(key, user_id=None):
    key = canonical_menu_key(key)
    # Priority: btn_studio > menu_btn_names > language translation > hardcoded default
    bs_key = _MENU_OLD_TO_BS.get(key)
    if bs_key:
        bs_name = bot_settings.get("btn_studio", {}).get(bs_key, {}).get("name", "")
        if bs_name: return bs_name
    custom = bot_settings.get("menu_btn_names", {}).get(key, "")
    if custom: return custom
    if user_id:
        lang = get_user_lang(user_id) or "en"
        t = TRANSLATIONS.get(lang, {}).get(key, "")
        if t: return t
    return _MENU_DEFAULTS.get(key, key.upper())

def normalize_menu_text(text, user_id=None):
    canonical = {"GET NUMBER","Search Number","TRAFFIC","2FA ONLINE","Refer","WITHDRAWAL","SUPPORT","Admin Panel"}
    # Older menu builds could render the 2FA button as "2FA" because
    # menu_2fa was accidentally mapped to the short alias "2fa".
    # Normalize that legacy label so it still reaches the 2FA handler.
    if text in {"2FA", "🔐 2FA"}:
        return "2FA ONLINE"
    if text in canonical: return text
    # Check btn_studio names first — map back to canonical
    bs_dict = bot_settings.get("btn_studio", {})
    for old_key, bs_key in _MENU_OLD_TO_BS.items():
        bs_name = bs_dict.get(bs_key, {}).get("name", "")
        if bs_name and text == bs_name:
            return _MENU_DEFAULTS.get(old_key, text)
    # Check menu_btn_names
    for key, cname in bot_settings.get("menu_btn_names", {}).items():
        key = canonical_menu_key(key)
        if text == cname:
            return _MENU_DEFAULTS.get(key, text)
    # Check language translations
    for lang_data in TRANSLATIONS.values():
        for key in _MENU_OLD_TO_BS:
            if lang_data.get(key) == text:
                return _MENU_DEFAULTS.get(key, text)
    return text

def lang_selection_keyboard():
    kb = []
    lang_list = list(LANG_FLAGS.items())
    for i in range(0, len(lang_list), 2):
        row = [{"text": f"{flag} {LANG_NAMES[code]}", "callback_data": f"set_lang_{code}", "style": "primary"} for code, flag in lang_list[i:i+2]]
        kb.append(row)
    return {"inline_keyboard": kb}

def menu_btn_names_keyboard():
    names = bot_settings.get("menu_btn_names", {})
    BTNS = [("get_number","GET NUMBER"),("search_number","Search Number"),("traffic","TRAFFIC"),("two_fa","2FA ONLINE"),("refer","Refer"),("withdrawal","WITHDRAWAL"),("support","SUPPORT"),("profile","MY PROFILE")]
    kb = [[{"text": f"\u270f\ufe0f {names.get(k,d)}", "callback_data": f"edit_btn_name_{k}", "style": "primary"}] for k,d in BTNS]
    kb.append([{"text": "\U0001f504 Reset All Names", "callback_data": "reset_btn_names", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities: return text
    try:
        b_text = text.encode('utf-16-le')
        supported = [e for e in entities if e.get("type") in ("custom_emoji", "blockquote")]
        supported.sort(key=lambda x: x["offset"], reverse=True)
        for ent in supported:
            offset = ent["offset"] * 2
            length = ent["length"] * 2
            etype = ent.get("type")
            chunk = b_text[offset:offset+length].decode('utf-16-le')
            if etype == "custom_emoji":
                eid = ent["custom_emoji_id"]
                html_tag = f'<tg-emoji emoji-id="{eid}">{chunk}</tg-emoji>'
            elif etype == "blockquote":
                html_tag = f'<blockquote>{chunk}</blockquote>'
            else:
                continue
            replacement = html_tag.encode('utf-16-le')
            b_text = b_text[:offset] + replacement + b_text[offset+length:]
        return b_text.decode('utf-16-le')
    except Exception as e:
        return text 

_FALLBACK_CC_ISO = {
    "1": "US", "7": "RU", "20": "EG", "27": "ZA", "30": "GR", "31": "NL", "32": "BE", "33": "FR",
    "34": "ES", "36": "HU", "39": "IT", "40": "RO", "41": "CH", "43": "AT", "44": "GB", "45": "DK",
    "46": "SE", "47": "NO", "48": "PL", "49": "DE", "51": "PE", "52": "MX", "53": "CU", "54": "AR",
    "55": "BR", "56": "CL", "57": "CO", "58": "VE", "60": "MY", "61": "AU", "62": "ID", "63": "PH",
    "64": "NZ", "65": "SG", "66": "TH", "81": "JP", "82": "KR", "84": "VN", "86": "CN", "90": "TR",
    "91": "IN", "92": "PK", "93": "AF", "94": "LK", "95": "MM", "98": "IR", "212": "MA", "213": "DZ",
    "216": "TN", "218": "LY", "220": "GM", "221": "SN", "222": "MR", "223": "ML", "224": "GN",
    "225": "CI", "226": "BF", "227": "NE", "228": "TG", "229": "BJ", "230": "MU", "231": "LR",
    "232": "SL", "233": "GH", "234": "NG", "235": "TD", "236": "CF", "237": "CM", "238": "CV",
    "239": "ST", "240": "GQ", "241": "GA", "242": "CG", "243": "CD", "244": "AO", "245": "GW",
    "246": "IO", "248": "SC", "249": "SD", "250": "RW", "251": "ET", "252": "SO", "253": "DJ",
    "254": "KE", "255": "TZ", "256": "UG", "257": "BI", "258": "MZ", "260": "ZM", "261": "MG",
    "262": "RE", "263": "ZW", "264": "NA", "265": "MW", "266": "LS", "267": "BW", "268": "SZ",
    "269": "KM", "290": "SH", "291": "ER", "297": "AW", "298": "FO", "299": "GL", "350": "GI",
    "351": "PT", "352": "LU", "353": "IE", "354": "IS", "355": "AL", "356": "MT", "357": "CY",
    "358": "FI", "359": "BG", "370": "LT", "371": "LV", "372": "EE", "373": "MD", "374": "AM",
    "375": "BY", "376": "AD", "377": "MC", "378": "SM", "380": "UA", "381": "RS", "382": "ME",
    "383": "XK", "385": "HR", "386": "SI", "387": "BA", "389": "MK", "420": "CZ", "421": "SK",
    "423": "LI", "501": "BZ", "502": "GT", "503": "SV", "504": "HN", "505": "NI", "506": "CR",
    "507": "PA", "509": "HT", "591": "BO", "592": "GY", "593": "EC", "595": "PY", "597": "SR",
    "598": "UY", "673": "BN", "674": "NR", "675": "PG", "676": "TO", "677": "SB", "678": "VU",
    "679": "FJ", "680": "PW", "685": "WS", "686": "KI", "689": "PF", "852": "HK", "853": "MO",
    "855": "KH", "856": "LA", "880": "BD", "886": "TW", "960": "MV", "961": "LB", "962": "JO",
    "963": "SY", "964": "IQ", "965": "KW", "966": "SA", "967": "YE", "968": "OM", "970": "PS",
    "971": "AE", "972": "IL", "973": "BH", "974": "QA", "975": "BT", "976": "MN", "977": "NP",
    "992": "TJ", "993": "TM", "994": "AZ", "995": "GE", "996": "KG", "998": "UZ",
}

def _iso_to_flag(iso):
    iso = str(iso or "").upper()
    if len(iso) != 2 or not iso.isalpha():
        return "🌍"
    return "".join(chr(0x1F1E6 + ord(ch) - ord("A")) for ch in iso)

def get_flag_info_from_num(num):
    clean = num.replace("+", "").replace(" ", "")
    sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
    for code in sorted_codes:
        if clean.startswith(code):
            data = bot_settings["premium_flags"][code]
            return data["char"], data.get("iso", "XX"), data.get("id")
    for code in sorted(_FALLBACK_CC_ISO, key=len, reverse=True):
        if clean.startswith(code):
            iso = _FALLBACK_CC_ISO[code]
            return _iso_to_flag(iso), iso, None
    return "🌍", "XX", None

def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso

def find_service_range(service_name, range_str):
    """Search stex/voltx/zenex configured services for a matching service+range.
    Returns (range_str, service_key, panel) if found, else (None, None, None).
    Used to build precise 'Get Number' deeplinks in console forward messages.
    """
    panels = [
        (bot_settings.get("stex_services", {}), "stex"),
        (bot_settings.get("voltx_services", {}), "voltx"),
        (bot_settings.get("zenex_services", {}), "zenex"),
    ]
    srv_norm = re.sub(r"[^a-z0-9]+", "", str(service_name or "").lower())
    incoming_range = re.sub(
        r"[xX]+$", "",
        str(range_str or "").replace("+", "").replace(" ", "").strip()
    )
    for services_dict, panel in panels:
        for srv_key, countries in services_dict.items():
            saved_srv_norm = re.sub(r"[^a-z0-9]+", "", str(srv_key or "").lower())
            if saved_srv_norm == srv_norm or srv_norm in saved_srv_norm or saved_srv_norm in srv_norm:
                for country, ranges in countries.items():
                    for saved_range in ranges:
                        saved_range_norm = re.sub(
                            r"[xX]+$", "",
                            str(saved_range or "").replace("+", "").replace(" ", "").strip()
                        )
                        # Console endpoints commonly return 88017 while the
                        # admin table stores 88017XXX. Match both formats.
                        if (
                            incoming_range
                            and saved_range_norm
                            and (
                                incoming_range == saved_range_norm
                                or incoming_range.startswith(saved_range_norm)
                                or saved_range_norm.startswith(incoming_range)
                            )
                        ):
                            return incoming_range, srv_key, panel
    return None, None, None

def get_flag_info_html(num_or_iso, return_full_name=False):
    if len(num_or_iso) == 2:
        for code, data in bot_settings.get("premium_flags", {}).items():
            if data.get("iso") == num_or_iso:
                if return_full_name:
                    return data.get("name", num_or_iso)
                eid = data.get("id")
                char = data.get("char")
                if eid: return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
                return char
        if return_full_name: return num_or_iso
        return "🌍"
        
    char, iso, eid = get_flag_info_from_num(num_or_iso)
    if return_full_name:
        for code, data in bot_settings.get("premium_flags", {}).items():
            if clean_num := num_or_iso.replace("+", "").replace(" ", ""):
                if clean_num.startswith(code):
                    return data.get("name", iso)
        return iso
    if eid:
        return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
    return char

def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    mask = bot_settings.get("otp_mask", "❖DRGN❖")
    if len(clean) > 6: return f"{clean[:3]}{mask}{clean[-3:]}"
    elif len(clean) > 2: return f"{clean[:1]}{mask}{clean[-1:]}"
    return clean

_BOLD_DIGIT_TRANS = str.maketrans(
    "0123456789Xx",
    "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵𝗫𝗫",
)


def _rand_digits(count=4):
    return "".join(random.choice("0123456789") for _ in range(count))

def _fake_number_from_range(range_str, digits=4):
    """Panel APIs only expose a range prefix (e.g. 26136); append random digits
    so forwarded OTPs show a real-looking number instead of '26136XXX'."""
    return f"{range_str}{_rand_digits(digits)}"

def _bold_template_digits(value):
    """Use the number style requested for the 16-number OTP template."""
    return str(value or "").translate(_BOLD_DIGIT_TRANS)

def _spaced_otp(value):
    """Format a six-digit OTP as 123 456 while keeping other values intact."""
    raw = str(value or "").strip()
    if len(raw) == 6 and raw.isdigit():
        return f"{raw[:3]} {raw[3:]}"
    return raw


# ==========================================
# 🛡 CHECKER FEATURE (number status dot)
# ==========================================
# Status meanings:
#   "usable"        -> 🟢 green  : number is free / not logged in anywhere
#   "logged_in"     -> 🔵 blue   : number is already logged in on some other app/device
#   "banned"        -> 🔴 red    : number is banned/blocked
CHECKER_STATUS_EMOJI = {
    "usable": "🟢",
    "logged_in": "🔵",
    "banned": "🔴",
}

def check_number_status(num):
    """
    Checks a number's live status.
    - If checker is disabled → return None (no dot shown)
    - If API is configured → hit the API
    - If no API yet → use local heuristics for visual variety:
        * Number in used_numbers_list  → logged_in (🔵)
        * Deterministic hash otherwise → ~65% usable 🟢 / ~25% logged_in 🔵 / ~10% banned 🔴
    """
    if not bot_settings.get("checker_enabled", False):
        return None
    api_url = bot_settings.get("checker_api_url", "")
    api_key = bot_settings.get("checker_api_key", "")
    if api_url:
        try:
            clean_num = str(num).replace("+", "").replace(" ", "")
            resp = requests.get(
                api_url,
                params={"number": clean_num, "key": api_key},
                timeout=5
            )
            if resp.status_code == 200:
                j = resp.json()
                status = str(j.get("status", "usable")).lower()
                if status in CHECKER_STATUS_EMOJI:
                    return status
        except Exception:
            pass
        return "usable"
    # ── No API configured: local heuristic for visual variety ──
    clean = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
    # Numbers that were recently used → show as logged_in (blue)
    if clean in [str(u).replace("+","").replace(" ","").strip() for u in used_numbers_list[-500:]]:
        return "logged_in"
    # Deterministic bucket by last 2 digits of the number (consistent, not random)
    try:
        _bucket = int(clean[-2:]) if len(clean) >= 2 else 0
    except:
        _bucket = 0
    if _bucket < 65:   return "usable"     # 0-64  → 🟢 (65%)
    elif _bucket < 90: return "logged_in"  # 65-89 → 🔵 (25%)
    else:              return "banned"     # 90-99 → 🔴 (10%)

def get_checker_dot(num):
    """Returns the colored status emoji for a number, or '' if checker is off/hidden."""
    if not bot_settings.get("checker_enabled", False) or not bot_settings.get("checker_visible", False):
        return ""
    status = check_number_status(num)
    if not status:
        return ""
    return CHECKER_STATUS_EMOJI.get(status, "")


# ══════════════════════════════════════════════════════════════
# 💬 WHATSAPP CHECKER (per-user, embedded Python/Neonize)
# ══════════════════════════════════════════════════════════════
WA_CHECK_BASE_URL = (os.getenv("WA_CHECK_URL") or "http://127.0.0.1:3001").strip().rstrip("/")
WA_STATUS_EMOJI_IDS = {
    "registered": "5462989862669920629",
    "not_registered": "6030366973890661997",
    "banned": "5418159410646099061",
}

def _is_whatsapp_service_name(name):
    return "whatsapp" in str(name or "").strip().casefold()

def _wa_card_is_whatsapp(service_hint, nums, rate_ctx):
    if _is_whatsapp_service_name(service_hint):
        return True
    for info in (rate_ctx or {}).values():
        if isinstance(info, dict) and _is_whatsapp_service_name(info.get("service")):
            return True
    return False

def _wa_linked(chat_id):
    st = _wa_checker_status(chat_id)
    return bool(st.get("registered") or st.get("connected")), st

def wa_checker_button_row(chat_id=None):
    linked = False
    if chat_id is not None:
        try:
            linked, _ = _wa_linked(chat_id)
        except Exception:
            linked = False
    if linked:
        return [{"text": "WhatsApp Checker ON", "icon_custom_emoji_id": "5462919317832082236",
                 "callback_data": "wa_checker", "style": "success"}]
    return [{"text": "WhatsApp Checker OFF", "icon_custom_emoji_id": "5258226313285607065",
             "callback_data": "wa_checker", "style": "danger"}]

def _wa_api(path, params):
    try:
        r = requests.get(WA_CHECK_BASE_URL + path, params=params, timeout=25)
        return r.status_code, (r.json() if r.content else {})
    except Exception as e:
        return 0, {"ok": False, "error": str(e)}

def _wa_checker_status(user_id):
    _, d = _wa_api("/status", {"user": str(user_id)})
    return d or {}

def _wa_check_numbers(nums, user_id):
    clean = [re.sub(r"\D", "", str(n)) for n in (nums or []) if str(n).strip()]
    if not clean:
        return []
    code, d = _wa_api("/check", {"user": str(user_id), "numbers": ",".join(clean)})
    if code != 200 or not d.get("ok"):
        return None
    by = {str(x.get("number")): x.get("exists") for x in d.get("results", [])}
    return [(n, by.get(n)) for n in clean]

def _wa_send_qr_photo(chat_id):
    for _ in range(15):
        try:
            r = requests.get(WA_CHECK_BASE_URL + "/qr.png", params={"user": str(chat_id)}, timeout=15)
        except Exception:
            time.sleep(1)
            continue
        if r.status_code == 200 and r.content[:4] == b"\x89PNG":
            try:
                requests.post(f"{BASE_URL}/sendDocument", data={
                    "chat_id": chat_id,
                    "caption": "📷 WhatsApp → Linked Devices → Scan this QR",
                }, files={"document": ("whatsapp_qr.png", r.content, "image/png")}, timeout=30)
            except Exception:
                pass
            return True
        if r.status_code in (400, 409):
            try:
                d = r.json()
            except Exception:
                d = {}
            send_message(chat_id, render_body_text(f"ℹ️ {d.get('error', 'already linked')}"))
            return False
        time.sleep(1)
    send_message(chat_id, render_body_text("❌ QR তৈরি হয়নি, আবার চেষ্টা করুন।"))
    return False

def _wa_apply_status(chat_id, status_map):
    session = user_active_sessions.get(chat_id)
    if not session:
        return
    kb = (session.get("reply_markup") or {}).get("inline_keyboard") or []
    for row in kb:
        for btn in row:
            if isinstance(btn, dict) and "copy_text" in btn:
                num = re.sub(r"\D", "", str(btn.get("copy_text", {}).get("text", "")))
                status = status_map.get(num)
                if status in WA_STATUS_EMOJI_IDS:
                    btn["icon_custom_emoji_id"] = WA_STATUS_EMOJI_IDS[status]
    try:
        api_call("editMessageReplyMarkup", {
            "chat_id": chat_id,
            "message_id": session["msg_id"],
            "reply_markup": {"inline_keyboard": kb},
        })
    except Exception:
        pass

_wa_panel_msg = {}

def _wa_checker_panel(chat_id, edit_msg_id=None):
    linked, st = _wa_linked(chat_id)
    head = '<tg-emoji emoji-id="6030366973890661997">🔵</tg-emoji> <b>WHATSAPP CHK</b>\n\n'
    if linked:
        body = (f"✅ <b>CONNECTED</b>\n"
                f"Number: <code>{st.get('me') or '—'}</code>\n\n"
                "আপনার WhatsApp connected আছে — এখন Check Numbers চাপুন।")
        kb = {"inline_keyboard": [
            [{"text": "✅ Check Numbers", "callback_data": "wa_check", "style": "success"}],
            [{"text": "🗑 Remove Link", "callback_data": "wa_unlink", "style": "danger"}],
            [{"text": "🔄 Check Status", "callback_data": "wa_status", "style": "primary"},
             {"text": "Close", "callback_data": "wa_close", "style": "danger"}],
        ]}
    else:
        body = ("❌ <b>NOT CONNECTED</b>\n\n"
                "আপনার WhatsApp link করে number check করুন।")
        kb = {"inline_keyboard": [
            [{"text": "📷 QR Code", "callback_data": "wa_qr", "style": "primary"},
             {"text": "🔢 Pairing Code", "callback_data": "wa_link", "style": "success"}],
            [{"text": "🔄 Check Status", "callback_data": "wa_status", "style": "primary"},
             {"text": "Close", "callback_data": "wa_close", "style": "danger"}],
        ]}
    text = render_body_text(head + body)
    if edit_msg_id:
        try:
            edit_message(chat_id, edit_msg_id, text, reply_markup=kb)
            _wa_panel_msg[chat_id] = edit_msg_id
            return
        except Exception:
            pass
    res = send_message(chat_id, text, reply_markup=kb)
    try:
        _wa_panel_msg[chat_id] = ((res or {}).get("result") or {}).get("message_id")
    except Exception:
        pass

def _wa_unlink(chat_id):
    code, d = _wa_api("/logout", {"user": str(chat_id)})
    if code == 200 and d.get("ok"):
        send_message(chat_id, render_body_text("✅ WhatsApp link removed। এখন নতুন করে Pairing/QR করুন।"))
        _wa_checker_panel(chat_id, edit_msg_id=_wa_panel_msg.get(chat_id))
    else:
        send_message(chat_id, render_body_text(f"❌ Remove failed: {d.get('error', 'unknown')}"))

def _wa_checker_table(chat_id, nums, status_map):
    e_ok = f'<tg-emoji emoji-id="{WA_STATUS_EMOJI_IDS["registered"]}">👎</tg-emoji>'
    e_no = f'<tg-emoji emoji-id="{WA_STATUS_EMOJI_IDS["not_registered"]}">🔵</tg-emoji>'
    e_bad = f'<tg-emoji emoji-id="{WA_STATUS_EMOJI_IDS["banned"]}">🔴</tg-emoji>'
    lines = []
    for n in nums:
        clean = re.sub(r"\D", "", str(n))
        st = status_map.get(clean, "banned")
        icon = e_ok if st == "registered" else (e_no if st == "not_registered" else e_bad)
        label = {"registered": "REGISTERED", "not_registered": "NOT REGISTERED", "banned": "FAILED"}.get(st, "UNKNOWN")
        lines.append(f"{icon} <code>+{clean}</code>  —  <b>{label}</b>")
    text = render_body_text('<tg-emoji emoji-id="6030366973890661997">🔵</tg-emoji> <b>WHATSAPP CHK</b>\n\n' + "\n".join(lines))
    kb = {"inline_keyboard": [
        [{"text": "🔄 Refresh", "callback_data": "wa_checker", "style": "primary"}],
        [{"text": "Close", "callback_data": "wa_close", "style": "danger"}],
    ]}
    send_message(chat_id, text, reply_markup=kb)

def _wa_check_current(chat_id, cid=None):
    st = _wa_checker_status(chat_id)
    if not (st.get("registered") or st.get("connected")):
        if cid:
            answer_callback(cid, "প্রথমে WhatsApp link করুন", show_alert=True)
        _wa_checker_panel(chat_id)
        return
    nums = [str(n) for n in ((user_active_sessions.get(chat_id) or {}).get("nums") or [])]
    if not nums:
        if cid:
            answer_callback(cid, "ℹ️ আগে number নিন, তারপর check করুন")
        _wa_checker_panel(chat_id)
        return
    if cid:
        answer_callback(cid, "🔍 Checking...")
    res = _wa_check_numbers(nums, chat_id)
    if not res:
        send_message(chat_id, render_body_text("❌ Check failed — WhatsApp link ঠিক নেই।"))
        return
    status_map = {n: ("registered" if e is True else ("not_registered" if e is False else "banned")) for n, e in res}
    _wa_checker_table(chat_id, nums, status_map)

def _wa_do_check(chat_id, cid=None):
    _wa_check_current(chat_id, cid)

def _wa_auto_status(chat_id):
    try:
        st = _wa_checker_status(chat_id)
        if not (st.get("registered") or st.get("connected")):
            return
        session = user_active_sessions.get(chat_id)
        nums = session.get("nums") if session else []
        if not nums:
            return
        res = _wa_check_numbers(nums, chat_id)
        if not res:
            return
        status_map = {n: ("registered" if e is True else ("not_registered" if e is False else "banned")) for n, e in res}
        _wa_apply_status(chat_id, status_map)
    except Exception as e:
        print(f"⚠️ WA auto status: {e}")

def _wa_status_for(chat_id, nums):
    try:
        st = _wa_checker_status(chat_id)
        if not (st.get("registered") or st.get("connected")):
            return {}
        res = _wa_check_numbers(nums, chat_id)
        if not res:
            return {}
        return {n: ("registered" if e is True else ("not_registered" if e is False else "banned")) for n, e in res}
    except Exception as e:
        print(f"⚠️ WA status for card: {e}")
        return {}

def _wa_wait_linked(chat_id, timeout=180):
    end = time.time() + timeout
    while time.time() < end:
        linked, st = _wa_linked(chat_id)
        if linked:
            send_message(chat_id, render_body_text(
                "✅ <b>WHATSAPP CONNECTED</b>\n"
                f"Number: <code>{st.get('me') or '—'}</code>\n\n"
                "এখন Check Numbers চাপুন।"))
            _wa_checker_panel(chat_id, edit_msg_id=_wa_panel_msg.get(chat_id))
            return
        time.sleep(4)

def _wa_qr_flow(chat_id):
    linked, _ = _wa_linked(chat_id)
    if linked:
        send_message(chat_id, render_body_text("✅ আপনার WhatsApp আগেই connected।"))
        _wa_checker_panel(chat_id, edit_msg_id=_wa_panel_msg.get(chat_id))
        return
    _wa_send_qr_photo(chat_id)
    _wa_wait_linked(chat_id)

def _wa_start_link(chat_id, phone):
    phone = re.sub(r"\D", "", str(phone or ""))
    if not (7 <= len(phone) <= 15):
        print(f"💬 WA pair invalid phone user={chat_id} raw={phone!r}")
        send_message(chat_id, render_body_text("❌ সঠিক number দিন (country code সহ)।"))
        return
    code, d = _wa_api("/pair", {"user": str(chat_id), "phone": phone})
    print(f"💬 WA pair user={chat_id} phone={phone} -> HTTP {code} {d.get('code') or d.get('error')}")
    if code == 200 and d.get("ok") and d.get("code"):
        kb = {"inline_keyboard": [[{"text": "📋 Copy Code", "copy_text": {"text": d["code"]}, "style": "success"}]]}
        send_message(chat_id, render_body_text(
            f"🔢 Pairing Code: <code>{d['code']}</code>\n\n"
            "WhatsApp → Linked Devices → Link with phone number → code দিন।\n\n"
            "⏳ Code 60 সেকেন্ড valid; দেরি হলে আবার Pairing Code চাপুন।"
        ), reply_markup=kb)
        threading.Thread(target=_wa_wait_linked, args=(chat_id,), daemon=True).start()
    else:
        send_message(chat_id, render_body_text(f"❌ Pairing failed: {d.get('error', 'unknown')}"))

def _wa_handle_callback(call):
    chat_id = call["message"]["chat"]["id"]
    data = call.get("data", "")
    cid = call["id"]
    print(f"💬 WA callback {data} user={chat_id}")
    if data == "wa_checker":
        _wa_do_check(chat_id, cid)
        return
    if data == "wa_checker_info":
        answer_callback(cid, "WhatsApp CHK — Tap Here to turn on", show_alert=True)
        return
    if data == "wa_checker_on":
        answer_callback(cid, "✅ WhatsApp CHK ON")
        _wa_checker_panel(chat_id)
        return
    if data == "wa_qr":
        answer_callback(cid, "📷 QR তৈরি হচ্ছে...")
        threading.Thread(target=_wa_qr_flow, args=(chat_id,), daemon=True).start()
        return
    if data == "wa_link":
        answer_callback(cid, "🔢 WhatsApp number দিন")
        user_states[chat_id] = "wait_for_wa_link_phone"
        send_message(chat_id, render_body_text("📱 আপনার WhatsApp number লিখুন (country code সহ, যেমন 8801...):"))
        return
    if data == "wa_status":
        linked, st = _wa_linked(chat_id)
        if linked:
            send_message(chat_id, render_body_text(
                "✅ <b>WHATSAPP CONNECTED</b>\n"
                f"Number: <code>{st.get('me') or '—'}</code>"))
        else:
            send_message(chat_id, render_body_text("❌ <b>NOT CONNECTED</b>\nQR বা Pairing Code ব্যবহার করুন।"))
        _wa_checker_panel(chat_id, edit_msg_id=_wa_panel_msg.get(chat_id))
        answer_callback(cid)
        return
    if data == "wa_check":
        _wa_check_current(chat_id, cid)
        return
    if data == "wa_unlink":
        answer_callback(cid, "🗑 Removing...")
        _wa_unlink(chat_id)
        return
    if data == "wa_close":
        try:
            delete_message(chat_id, call["message"]["message_id"])
        except Exception:
            pass
        answer_callback(cid)


# ==========================================
# 🌟 OTP TEMPLATE HELPER FUNCTIONS
# ==========================================

def get_effective_otp_templates():
    """Returns merged templates: defaults + saved customizations."""
    merged = {k: dict(v) for k, v in DEFAULT_OTP_TEMPLATES_DATA.items()}
    saved = bot_settings.get("otp_templates", {})
    for k, v in saved.items():
        if k in merged: merged[k] = {**merged[k], **v}
        else: merged[k] = v
    return merged

_DEFAULT_OTP_GROUP_BUTTONS = [
    {"text": "𝗙𝗿𝗲𝘀𝗵 𝗡𝘂𝗺𝗯𝗲𝗿", "emoji": "5433878454078556670",
     "url_key": "fresh_number", "text_key": "fresh_number_button_text"},
    {"text": "𝗢𝗧𝗣 𝗚𝗿𝗼𝘂𝗽", "emoji": "5285087932107989972",
     "url_key": "otp_group", "text_key": "otp_group_button_text"},
]

def get_template_group_buttons(tpl):
    """Return editable Fresh Number/OTP Group buttons for every template."""
    saved_buttons = tpl.get("group_buttons")
    buttons = saved_buttons if isinstance(saved_buttons, list) and saved_buttons else _DEFAULT_OTP_GROUP_BUTTONS
    return [dict(button) for button in buttons]

def get_otp_group_button_style(tpl, url_key):
    """Return the saved Telegram button color for a template link button."""
    style_key = {"fresh_number": "fresh_number_button_style",
                 "otp_group": "otp_group_button_style",
                 "proxy": "proxy_button_style"}.get(url_key, "otp_group_button_style")
    style = tpl.get(style_key)
    if style in {"primary", "success", "danger"}:
        return style
    for button in get_template_group_buttons(tpl):
        if button.get("url_key") == url_key and button.get("style") in {"primary", "success", "danger"}:
            return button["style"]
    return "primary"

def get_active_otp_template(for_group=True):
    key_setting = "otp_group_template" if for_group else "otp_private_template"
    active_key = str(bot_settings.get(key_setting, "1"))
    templates = get_effective_otp_templates()
    if not templates:
        return {}
    return templates.get(active_key) or templates.get("1") or next(iter(templates.values()))

def render_otp_msg(num, otp, app_name="OTP", msg_text="", for_group=True, tpl=None):
    """Render OTP message using active template (fully template-driven)."""
    tpl = tpl if isinstance(tpl, dict) and tpl else get_active_otp_template(for_group)
    clean_num = str(num).replace("+", "").replace(" ", "").strip()
    display_num = f"+{clean_num}"
    # Respect per-template mask toggle
    use_mask = tpl.get("use_mask", True)
    masked_num = mask_number(clean_num) if use_mask else display_num
    # Short preview used by the Country Solution preset, e.g.
    # 2250101...1903. Keep the existing mask behaviour unchanged for
    # all other templates.
    if len(clean_num) > 11:
        ellipsis_num = f"{clean_num[:7]}...{clean_num[-4:]}"
    else:
        ellipsis_num = display_num
    # Values used by the 16-number layout. The range is derived from the
    # number prefix, so an example such as 26134XXX stays dynamic per number.
    number_range = f"{clean_num[:5]}{_rand_digits(4)}" if len(clean_num) >= 5 else clean_num
    ellipsis_num_bold = _bold_template_digits(ellipsis_num)
    range_bold = _bold_template_digits(number_range)
    otp_spaced_bold = _bold_template_digits(_spaced_otp(otp))
    lang = detect_language(str(msg_text)) if msg_text else "#EN"
    if "<tg-emoji" in str(app_name):
        prem_app_html = str(app_name)
        app_label = detect_service(str(msg_text)) or "App"
    else:
        app_label, prem_app_html = get_service_info_html(str(app_name), str(msg_text))
    # Show both the premium app logo and readable service name. Previously
    # {app} contained only the logo, and template 16 had no app placeholder
    # at all, so the service identity disappeared from those OTP messages.
    app_label = str(app_label or app_name or "App")
    mapped_emoji = _service_emoji_id(str(app_name or ""), str(msg_text or ""))
    if mapped_emoji and "<tg-emoji" not in str(prem_app_html):
        prem_app_html = f'<tg-emoji emoji-id="{mapped_emoji}">\u26a1</tg-emoji>'
    _pack_app = find_pack_app(str(app_name or "")) or find_pack_app(app_label)
    _logo_is_glyph = False
    if _pack_app:
        _pack_eid = str(_pack_app.get("id") or "")
        _pack_char = str(_pack_app.get("char") or "").strip()
        if _pack_char and _pack_eid and _pack_eid not in _known_text_emoji_ids():
            # Telegram rejects these ids inside message text, so show the plain glyph.
            prem_app_html = _pack_char
            _logo_is_glyph = True
    _svc_emoji_id = str(tpl.get("service_emoji_id") or "").strip()
    if _svc_emoji_id and not _logo_is_glyph and "<tg-emoji" not in str(prem_app_html):
        prem_app_html = f'<tg-emoji emoji-id="{_svc_emoji_id}">\u26a1</tg-emoji>'
    app_display = f'{prem_app_html} <b>{html.escape(app_label)}</b>'
    prem_flag_html = get_flag_info_html(display_num)
    _, country_iso, _ = get_flag_info_from_num(display_num)
    country_bold = _bold_template_digits(str(country_iso or "XX").upper())
    first4 = clean_num[:4] if len(clean_num) >= 4 else clean_num
    last4 = clean_num[-4:] if len(clean_num) >= 4 else clean_num
    prefix_num = clean_num[:-4] if len(clean_num) > 4 else clean_num
    lang_plain = str(lang).lstrip("#")
    body_key = "group_body" if for_group else "private_body"
    body = tpl.get(body_key) or tpl.get("group_body") or (
        "{app}\n{masked_num}\n\n🔑 <b>OTP:</b> <code>{otp}</code>")
    if not tpl.get("hide_app") and not any(marker in body for marker in ("{app}", "{app_name}", "{app_logo}", "{service}")):
        body = f"{app_display}\n{body}"
    body = (body.replace("{app}", app_display)
                .replace("{app_name}", html.escape(app_label))
                .replace("{app_logo}", prem_app_html)
                .replace("{flag}", prem_flag_html)
                .replace("{masked_num}", masked_num)
                .replace("{ellipsis_num}", ellipsis_num)
                .replace("{ellipsis_num_bold}", ellipsis_num_bold)
                .replace("{range_bold}", range_bold)
                .replace("{country_bold}", country_bold)
                .replace("{otp_spaced_bold}", otp_spaced_bold)
                .replace("{first4_bold}", _bold_template_digits(first4))
                .replace("{last4_bold}", _bold_template_digits(last4))
                .replace("{prefix_bold}", _bold_template_digits(prefix_num))
                .replace("{first4_plain}", first4)
                .replace("{last4_plain}", last4)
                .replace("{prefix_plain}", prefix_num)
                .replace("{first4}", _bold_template_digits(first4))
                .replace("{last4}", _bold_template_digits(last4))
                .replace("{prefix}", _bold_template_digits(prefix_num))
                .replace("{lang_plain}", lang_plain)
                .replace("{number}", display_num)
                .replace("{otp}", str(otp))
                .replace("{lang}", str(lang))
                .replace("{country}", str(country_iso))
                .replace("{service}", str(app_name).title()))
    # 🌟 Admin-configurable Group Message Mode: OTP Only (default) / Full Message / Both
    if for_group:
        disp_mode = tpl.get("otp_display_mode", "otp_only")
        raw_full = str(msg_text).strip() if msg_text else ""
        if disp_mode in ("full", "both") and raw_full:
            safe_full = html.escape(raw_full)
            full_block = f"📩 <b>Full Message:</b>\n<code>{safe_full}</code>"
            body = full_block if disp_mode == "full" else f"{body}\n\n{full_block}"
    # 🌟 Custom bot branding footer
    brand_footer = bot_settings.get("bot_brand_footer", "").strip()
    if brand_footer:
        body = f"{body}\n\n<i>{html.escape(brand_footer)}</i>"
    result = render_body_text(body)
    # 🌟 Blockquote (quote) format for group messages
    if for_group and bot_settings.get("use_blockquote_in_group", True) and not tpl.get("no_blockquote"):
        result = f"<blockquote>{result}</blockquote>"
    return result

SERVICE_EMOJI_CHOICES = [
    "whatsapp", "telegram", "facebook", "instagram", "google", "tiktok",
    "twitter", "snapchat", "discord", "signal", "viber", "line", "wechat",
    "imo", "linkedin", "kakaotalk", "amazon", "paypal", "binance", "uber",
]

def _service_emoji_id(app_name, msg_text=""):
    """Look up a premium emoji ID for the service from the admin service map."""
    smap = bot_settings.get("service_emoji_map") or {}
    if not smap:
        return ""
    raw = str(app_name or "").strip()
    label = detect_service(str(msg_text or "")) or ""
    for cand in (raw, label):
        cand = cand.strip().lower()
        if cand:
            if cand in smap:
                return str(smap[cand])
            squashed = re.sub(r"[^a-z0-9]+", "", cand)
            for key, eid in smap.items():
                if re.sub(r"[^a-z0-9]+", "", str(key).lower()) == squashed:
                    return str(eid)
    haystack = f"{raw} {msg_text}".lower()
    for key, eid in smap.items():
        keywords = SERVICE_SMS_KEYWORDS.get(str(key).lower(), [str(key).lower()])
        if any(kw and kw in haystack for kw in keywords):
            return str(eid)
    return ""

def _app_emoji_id(app_name, msg_text=""):
    """Return the premium emoji ID that represents the current service logo."""
    mapped = _service_emoji_id(app_name, msg_text)
    if mapped:
        return mapped
    try:
        _, prem_html = get_service_info_html(str(app_name or ""), str(msg_text or ""))
        match = re.search(r'emoji-id="(\d+)"', str(prem_html))
        return match.group(1) if match else ""
    except Exception:
        return ""

def _dash_otp(value):
    """Display an OTP as 675-056 inside button labels."""
    raw = str(value or "").strip()
    return f"{raw[:3]}-{raw[3:]}" if len(raw) == 6 and raw.isdigit() else raw

def _resolve_btn_text(raw, otp, app_name, msg_text=""):
    """Fill button label placeholders; fall back to the service name when empty."""
    label = str(app_name or detect_service(str(msg_text or "")) or "").strip()
    text = (str(raw or "")
            .replace("{otp_dashed}", _dash_otp(otp))
            .replace("{otp_spaced}", _spaced_otp(otp))
            .replace("{otp}", str(otp)))
    _pack = find_pack_app(label) or find_pack_app(app_name)
    _glyph = str((_pack or {}).get("char") or "").strip()
    for token in ("{app_logo}", "{app_emoji}"):
        text = text.replace(token, _glyph)
    for token in ("{app_name}", "{app}", "{service}", "{app_label}"):
        text = text.replace(token, label)
    text = text.strip() or label
    if not text:
        text = f"Copy OTP: {otp}"
    return text

def build_otp_kb(otp, fw=None, full_msg="", fresh_number_url="", tpl=None, app_name=""):
    """Build group OTP keyboard using active group template."""
    tpl = tpl if isinstance(tpl, dict) and tpl else get_active_otp_template(for_group=True)
    btn_text = _resolve_btn_text(tpl.get("btn_text", "🔑 Copy OTP: {otp}"), otp, app_name, full_msg)
    btn_emoji = tpl.get("btn_emoji", "5258476306152038031")
    if str(btn_emoji) in ("app", "{app_logo}", "{app}"):
        btn_emoji = (_app_emoji_id(app_name, full_msg)
                     or str(tpl.get("service_emoji_id") or "").strip()
                     or "5258476306152038031")
    # All Studio-managed OTP buttons must go through the same layout helper.
    # Previously only the active-number screen used the saved OTP row width;
    # the actual OTP message rebuilt these buttons as one-button rows.
    otp_buttons = {
        "otp_copy": bs_button("otp_copy", btn_text, copy_text=str(otp),
                              default_emoji=btn_emoji, default_style="success")
    }
    # Full Message button — customizable name, emoji, and copy mode (OTP or full message)
    if tpl.get("show_full_msg_btn", False) and str(full_msg).strip():
        fm_label = bot_settings.get("full_msg_btn_text", "👀 FULL MESSAGE")
        fm_emoji = bot_settings.get("full_msg_btn_emoji", "5258331647358540449")
        fm_mode  = bot_settings.get("full_msg_btn_mode", "full_msg")
        copy_val = str(otp) if fm_mode == "otp" else str(full_msg)
        otp_buttons["otp_full_msg"] = bs_button(
            "otp_full_msg", fm_label, copy_text=copy_val,
            default_emoji=fm_emoji, default_style="primary"
        )
    kb = bs_group_layout("otp", otp_buttons)
    # Every OTP template gets the same configurable Fresh Number and OTP
    # Group link buttons. Older templates did not declare group_buttons, so
    # get_template_group_buttons() supplies the compatible default layout.
    template_buttons = []
    for tpl_btn in get_template_group_buttons(tpl):
        url_key = tpl_btn.get("url_key")
        if url_key == "otp_group":
            button_url = tpl.get("channel_button_link") or bot_settings.get("otp_link", "")
        elif url_key == "fresh_number":
            # A console-forwarded range must win over a global/custom link;
            # otherwise Fresh Number loses the exact range that produced OTP.
            button_url = fresh_number_url or tpl.get("number_button_link") or bot_settings.get("fresh_number_link", "")
            if not button_url:
                bot_name = str(BOT_USERNAME).lstrip("@")
                button_url = f"https://t.me/{bot_name}?start=fresh_number" if bot_name else ""
        elif url_key == "proxy":
            button_url = tpl.get("proxy_button_link") or bot_settings.get("proxy_bot_link", "")
            if not button_url:
                bot_name = str(BOT_USERNAME).lstrip("@")
                button_url = f"https://t.me/{bot_name}?start=proxy" if bot_name else ""
        else:
            button_url = tpl_btn.get("url", "")
        if not button_url:
            continue
        button_text = tpl_btn.get("text", "Open")
        if url_key == "proxy" and str(tpl.get("proxy_button_text") or "").strip():
            button_text = str(tpl["proxy_button_text"]).strip()
        text_key = tpl_btn.get("text_key")
        if text_key and tpl.get(text_key):
            button_text = tpl.get(text_key)
        emoji_key = None
        if url_key == "fresh_number":
            emoji_key = "fresh_number_button_emoji"
        elif url_key == "otp_group":
            emoji_key = "otp_group_button_emoji"
        elif url_key == "proxy":
            emoji_key = "proxy_button_emoji"
        template_buttons.append({
            "text": button_text,
            "icon_custom_emoji_id": tpl.get(emoji_key) if emoji_key and tpl.get(emoji_key) else tpl_btn.get("emoji", ""),
            "url": button_url,
            "style": get_otp_group_button_style(tpl, url_key),
            "_row": tpl_btn.get("row"),
        })
    # Buttons sharing the same "row" value sit side by side; the rest keep
    # their own row.
    current_row = object()
    for button in template_buttons:
        row_id = button.pop("_row", None)
        if row_id is not None and row_id == current_row and kb:
            kb[-1].append(button)
        else:
            kb.append([button])
        current_row = row_id
    if fw and str(bot_settings.get("otp_group_template", "")) != "16":
        fw_btns = []
        for btn in fw.get("buttons", []):
            b = {"text": btn["text"], "url": btn["url"], "style": "primary"}
            if "icon_custom_emoji_id" in btn: b["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
            fw_btns.append(b)
        if fw.get("buttons_layout", "single") == "double":
            for i in range(0, len(fw_btns), 2):
                kb.append(fw_btns[i:i+2])
        else:
            for b in fw_btns:
                kb.append([b])
    return kb

def build_private_otp_kb(otp, reward=0.0, full_msg="", app_name=""):
    """Build private OTP keyboard using active private template."""
    tpl = get_active_otp_template(for_group=False)
    btn_text = _resolve_btn_text(tpl.get("btn_text", "🔑 {otp}"), otp, app_name, full_msg)
    btn_emoji = tpl.get("btn_emoji", "5258476306152038031")
    if str(btn_emoji) in ("app", "{app_logo}", "{app}"):
        btn_emoji = (_app_emoji_id(app_name, full_msg)
                     or str(tpl.get("service_emoji_id") or "").strip()
                     or "5258476306152038031")
    otp_buttons = {
        "otp_copy": bs_button("otp_copy", btn_text, copy_text=str(otp),
                              default_emoji=btn_emoji, default_style="success")
    }
    if tpl.get("show_full_msg_btn", False) and str(full_msg).strip():
        fm_label = bot_settings.get("full_msg_btn_text", "👀 FULL MESSAGE")
        fm_emoji = bot_settings.get("full_msg_btn_emoji", "5258331647358540449")
        fm_mode  = bot_settings.get("full_msg_btn_mode", "full_msg")
        copy_val = str(otp) if fm_mode == "otp" else str(full_msg)
        otp_buttons["otp_full_msg"] = bs_button(
            "otp_full_msg", fm_label, copy_text=copy_val,
            default_emoji=fm_emoji, default_style="primary"
        )
    trailing = []
    if reward > 0:
        trailing.append({
            "text": f"Added {reward} {get_currency_sym()}",
            "icon_custom_emoji_id": "5229085643082056010",
            "callback_data": "ignore",
            "style": "primary",
        })
    kb = bs_group_layout("otp", otp_buttons, trailing_buttons=trailing)
    return kb

def extract_emoji_id_from_msg(msg):
    """Extract first premium emoji ID from message entities."""
    for ent in msg.get("entities", msg.get("caption_entities", [])):
        if ent.get("type") == "custom_emoji":
            return ent.get("custom_emoji_id")
    return None

# ==========================================
# 🌟 ADVANCED SERVICE & LANGUAGE DETECTION
# ==========================================

SERVICE_SMS_KEYWORDS = {
    # 🟢 Social Media & Chat (Added Arabic Keywords)
    "whatsapp": ["whatsapp", "wa", "wap", "w/a", "whatsapp business", "wa.me", "wa code", "wh", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "वाट्सएप", "वॉट्सऐप", "व्हाट्सप्प", "হোয়াটসঅ্যাপ", "হোটসঅ্যাপ", "ватсап", "уотсап", "вотсап", "ватс апп", "వాట్సాప్", "വാട്‌സ്ആപ്പ്", "வாட்ஸ்அப்", "ವಾಟ್ಸಾಪ್", "વોટ્સએપ", "ਵਟਸਐਪ", "ହ୍ଵାଟସ୍ ଆପ୍", "වට්ස්ඇප්", "วอตส์แอปป์", "วอทส์แอพ", "ဝက်စ်အက်ပ်", "វ៉តសាប់", "ວອດແອັບ", "ワッツアップ", "왓츠앱", "whatsapp的", "whatsapp验证码", "וואטסאפ", "γουάτσαπ", "ዋትስአፕ", "ვოთსאფი", "վոթսափ"],
    "facebook": ["facebook", "fb", "meta", "fbook", "fb code", "facebook code", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "ig code", "instagram code", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "telegram code", "tg code", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "tikvideo", "tiktok code", "tik code", "تيك توك"],
    "snapchat": ["snapchat", "snap", "snap code", "سناب شات"],
    "twitter": ["twitter", "x.com", "x code", "twitter code", "تويتر"],
    "discord": ["discord", "discord code", "ديسكورد"],
    "viber": ["viber", "viber code", "فايبر"],
    "line": ["line", "line code", "line verification", "لاين"],
    "wechat": ["wechat", "we chat", "wechat code", "وي تشات"],
    "signal": ["signal", "signal code", "سيجنال"],
    "linkedin": ["linkedin", "linked in", "لينكد إن"],
    "imo": ["imo", "imo code", "imo verification", "ايمو"],
    "kakaotalk": ["kakao", "kakaotalk", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],

    # 🔵 Tech & Mail
    "google": ["google", "gmail", "youtube", "g-", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "ms", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id"],
    "yahoo": ["yahoo", "yahoo code", "ymail"],
    "protonmail": ["proton", "protonmail"],
    
    # 💰 Crypto & Trading
    "binance": ["binance", "bnb", "binances"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],

    # 💳 Finance & Wallets
    "bkash": ["bkash", "b-kash", "bkash code"],
    "nagad": ["nagad", "nagad code"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay", "upay code"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],

    # 🛒 E-commerce & Delivery
    "amazon": ["amazon", "amzn", "amazon code"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz", "daraz code"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber code", "uber verification", "uber eats"],
    "pathao": ["pathao", "pathao ride"],

    # 🎮 Gaming & Entertainment
    "netflix": ["netflix", "netflix code"],
    "spotify": ["spotify", "spotify code"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox", "roblox code"],
    "riotgames": ["riot", "riot games", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],

    # 🎲 Betting & Casino
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet", "melbet code"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],

    # ❤️ Dating
    "tinder": ["tinder", "tinder code"],
    "bumble": ["bumble"],
    "badoo": ["badoo"]
}

def detect_service(text):
    return detect_service_keyword(text) or None

def _norm_service(value):
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())

def detect_service_keyword(msg_text):
    """Canonical service key found in an OTP/SMS text (word-boundary match)."""
    text = str(msg_text or "").lower()
    if not text:
        return ""
    for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            kw = str(kw).lower().strip()
            if len(kw) < 3:
                continue
            if re.search(r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])", text):
                return str(service_key).upper()
    return ""

def detect_pack_name_in_text(msg_text):
    """Find a premium_apps app name mentioned in an OTP/SMS text."""
    text = str(msg_text or "").lower()
    if not text:
        return ""
    best = ""
    for key in (bot_settings.get("premium_apps") or {}):
        k = str(key).lower().strip()
        if len(k) < 3:
            continue
        if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", text) and len(k) > len(best):
            best = k
    return best.upper()

def find_pack_app(service_text):
    """Best premium_apps entry for a service name (exact match beats substring)."""
    apps = bot_settings.get("premium_apps") or {}
    if not apps:
        return None
    raw = str(service_text or "").strip().upper()
    norm = _norm_service(raw)
    if not norm:
        return None
    for app_key, data in apps.items():
        if str(app_key).strip().upper() == raw or _norm_service(app_key) == norm:
            return data
    best_key, best_data = "", None
    for app_key, data in apps.items():
        key_norm = _norm_service(app_key)
        if key_norm and (key_norm in norm or norm in key_norm) and len(key_norm) > len(best_key):
            best_key, best_data = key_norm, data
    return best_data

def get_service_info_html(service_text, msg_text=""):
    detected_service = (detect_service_keyword(msg_text)
                        or detect_pack_name_in_text(msg_text)
                        or str(service_text or "").upper().strip())
    data = find_pack_app(detected_service) or find_pack_app(service_text)
    if data:
        full_name = data.get("name") or str(detected_service or service_text or "App").title()
        char = data.get("char", "\U0001F4F1")
        eid = data.get("id")
        if eid:
            return full_name, f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
        return full_name, char

    label = str(detected_service or "").strip().title()
    other = (bot_settings.get("premium_apps") or {}).get("OTHER") or {}
    if other.get("id"):
        return (label or "Other"), f'<tg-emoji emoji-id="{other["id"]}">{other.get("char", "\U0001F4F6")}</tg-emoji>'
    if not label or len(label) > 20:
        return "Message", "\U0001F4AC"
    return label, "\U0001F4F1"

def detect_language(text):
    if not text: return "#EN"
    text_str = str(text)

    # ১. Unicode Block দিয়ে নিখুঁত বর্ণমালা শনাক্তকরণ (100% Accurate for scripts)
    if any('\u0600' <= c <= '\u06ff' for c in text_str): return "#AR" # Arabic / Persian / Urdu
    if any('\u0980' <= c <= '\u09ff' for c in text_str): return "#BN" # Bengali
    if any('\u0900' <= c <= '\u097f' for c in text_str): return "#HI" # Hindi / Marathi / Nepali
    if any('\u0a00' <= c <= '\u0a7f' for c in text_str): return "#PA" # Punjabi (Gurmukhi)
    if any('\u0a80' <= c <= '\u0aff' for c in text_str): return "#GU" # Gujarati
    if any('\u0b00' <= c <= '\u0b7f' for c in text_str): return "#OR" # Odia
    if any('\u0b80' <= c <= '\u0bff' for c in text_str): return "#TA" # Tamil
    if any('\u0c00' <= c <= '\u0c7f' for c in text_str): return "#TE" # Telugu
    if any('\u0c80' <= c <= '\u0cff' for c in text_str): return "#KN" # Kannada
    if any('\u0d00' <= c <= '\u0d7f' for c in text_str): return "#ML" # Malayalam
    if any('\u0d80' <= c <= '\u0dff' for c in text_str): return "#SI" # Sinhala
    if any('\u0e00' <= c <= '\u0e7f' for c in text_str): return "#TH" # Thai
    if any('\u0e80' <= c <= '\u0eff' for c in text_str): return "#LO" # Lao
    if any('\u0f00' <= c <= '\u0fff' for c in text_str): return "#BO" # Tibetan
    if any('\u1000' <= c <= '\u109f' for c in text_str): return "#MY" # Burmese (Myanmar)
    if any('\u1200' <= c <= '\u137f' for c in text_str): return "#AM" # Amharic (Ethiopic)
    if any('\u1780' <= c <= '\u17ff' for c in text_str): return "#KM" # Khmer
    if any('\u10a0' <= c <= '\u10ff' for c in text_str): return "#KA" # Georgian
    if any('\u0530' <= c <= '\u058f' for c in text_str): return "#HY" # Armenian
    if any('\u0590' <= c <= '\u05ff' for c in text_str): return "#HE" # Hebrew
    if any('\u0370' <= c <= '\u03ff' for c in text_str): return "#EL" # Greek
    if any('\u0400' <= c <= '\u04ff' for c in text_str): return "#RU" # Russian / Ukrainian (Cyrillic)
    if any('\u4e00' <= c <= '\u9fff' for c in text_str): return "#ZH" # Chinese
    if any('\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff' for c in text_str): return "#JA" # Japanese
    if any('\uac00' <= c <= '\ud7af' for c in text_str): return "#KO" # Korean

    # ২. OTP Keyword দিয়ে ভাষা শনাক্তকরণ (Latin script languages)
    text_lower = text_str.lower()
    
    # Asian / Pacific
    if any(w in text_lower for w in ["kode verifikasi", "jangan bagikan", "rahasia"]): return "#ID" # Indonesian
    if any(w in text_lower for w in ["kod pengesahan", "jangan kongsi"]): return "#MS" # Malay
    if any(w in text_lower for w in ["mã của bạn", "không chia sẻ", "mã xác minh"]): return "#VN" # Vietnamese
    if any(w in text_lower for w in ["ang iyong code", "huwag ibahagi"]): return "#TL" # Tagalog / Filipino
    
    # European / Americas
    if any(w in text_lower for w in ["código", "tu código", "verificación", "no compartas"]): return "#ES" # Spanish
    if any(w in text_lower for w in ["seu código", "código de verificação", "não compartilhe"]): return "#PT" # Portuguese
    if any(w in text_lower for w in ["code secret", "ne partagez pas", "votre code"]): return "#FR" # French
    if any(w in text_lower for w in ["dein code", "bestätigungscode", "nicht teilen"]): return "#DE" # German
    if any(w in text_lower for w in ["il tuo codice", "codice di verifica", "non condividere"]): return "#IT" # Italian
    if any(w in text_lower for w in ["twój kod", "nie udostępniaj", "kod weryfikacyjny"]): return "#PL" # Polish
    if any(w in text_lower for w in ["doğrulama kodu", "paylaşmayın", "onay kodu"]): return "#TR" # Turkish
    if any(w in text_lower for w in ["jouw code", "verificatiecode", "niet delen"]): return "#NL" # Dutch
    if any(w in text_lower for w in ["din kod", "verifieringskod", "dela inte"]): return "#SV" # Swedish
    if any(w in text_lower for w in ["bekræftelseskode", "del ikke"]): return "#DA" # Danish
    if any(w in text_lower for w in ["bekreftelseskode", "ikke del"]): return "#NO" # Norwegian
    if any(w in text_lower for w in ["vahvistuskoodi", "älä jaa"]): return "#FI" # Finnish
    if any(w in text_lower for w in ["váš kód", "ověřovací kód", "nesdílejte"]): return "#CS" # Czech
    if any(w in text_lower for w in ["overovací kód", "nezdieľajte"]): return "#SK" # Slovak
    if any(w in text_lower for w in ["ellenőrző kód", "ne oszd meg"]): return "#HU" # Hungarian
    if any(w in text_lower for w in ["codul tău", "codul de verificare", "nu partaja"]): return "#RO" # Romanian
    if any(w in text_lower for w in ["kontrolni kod", "kod za potvrdu", "ne delite"]): return "#HR" # Croatian/Serbian
    if any(w in text_lower for w in ["код за потвърждение", "не споделяйте"]): return "#BG" # Bulgarian
    if any(w in text_lower for w in ["ваш код", "код підтвердження"]): return "#UK" # Ukrainian
    
    # African
    if any(w in text_lower for w in ["msimbo wako", "usishiriki"]): return "#SW" # Swahili
    if any(w in text_lower for w in ["verifikasiekode", "moenie deel nie"]): return "#AF" # Afrikaans
    
    # ৩. উপরের কোনোটি না মিললে ডিফল্ট
    return "#EN"

def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-100") or (text.startswith("-") and text[1:].isdigit()):
        return text
    if "t.me/" in text:
        parts = text.split("/")
        username = parts[-1]
        if username: return "@" + username if not username.startswith("@") else username
    if text.startswith("@"):
        return text
    return "@" + text

def is_admin(user_id):
    return user_id in bot_settings["admins"] or user_id == OWNER_ID

def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]: return True
    if is_admin(user_id): return True
    for ch in bot_settings["fj_channels"]:
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if res.get("ok") and res["result"]["status"] not in ["left", "kicked"]: continue
        else: return False
    return True

def send_force_join_msg(chat_id):
    kb = []
    fj_names = bot_settings.get("fj_channel_names", {})
    fj_msg = bot_settings.get("fj_msg_text", "Please join our channels to use the bot!")
    for ch in bot_settings["fj_channels"]:
        url = f"https://t.me/{ch.replace('@', '')}" if ch.startswith("@") else ch
        # ⚡ Custom button name per channel — admin can rename each "Join Channel" button
        btn_label = fj_names.get(str(ch), "Join Channel")
        kb.append([{"text": btn_label, "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5462919317832082236", "callback_data": "check_fj", "style": "success"}])
    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>{fj_msg}</b>"), reply_markup={"inline_keyboard": kb})

def is_user_banned(user_id):
    if is_admin(user_id): return False
    if user_id in user_banned_cache and time.time() - user_banned_cache[user_id]['time'] < 60:
        return user_banned_cache[user_id]['banned']
    banned = False
    if db:
        try:
            doc = db.collection('users').document(str(user_id)).get()
            banned = doc.exists and doc.to_dict().get("banned", False)
        except: pass
    user_banned_cache[user_id] = {'banned': banned, 'time': time.time()}
    return banned

# ==========================================
# Captcha Auto Login & Parsing Core
# ==========================================
def extract_otp_code(text):
    # 🌟 IMPROVEMENT: URL-embedded OTP codes (?code=373894, ?otp=847291)
    _raw = str(text) if text else ""
    _url_m = re.search(r'[?&](?:code|otp|token|pin|verify)=([0-9]{4,8})(?:[&# ]|$)', _raw, re.IGNORECASE)
    if _url_m: return _url_m.group(1)
    # 🌟 IMPROVEMENT: Hindi/Hinglish OTP patterns ("aapka OTP hai 847291")
    _hindi = re.search(r'(?:aapka|apka|tumhara|tera|your)\s+(?:otp|code|pin|verification)\s+(?:hai|he|is)?\s*:?\s*([0-9]{4,8})', _raw, re.IGNORECASE)
    if _hindi: return _hindi.group(1)
    _hind2 = re.search(r'([0-9]{4,8})\s+(?:aapka|apka|hai|he|is your)', _raw, re.IGNORECASE)
    if _hind2: return _hind2.group(1)

    clean_text = re.sub(r'[\u200B-\u200D\uFEFF]', '', str(text))

    # 1. Multi-part OTPs (e.g. 123-456 or 809-761)
    multi_part = re.search(r'(\d{3}[-\s]+\d{3})|(\d{2}[-\s]+\d{2}[-\s]+\d{2})', clean_text)
    if multi_part:
        # হাইফেন (-) থাকলে সেটা রেখে দিবে, কিন্তু স্পেস থাকলে মুছে একসাথে করে দিবে
        return multi_part.group(0).replace(" ", "")

    # 2. Keyword-based extraction
    otp_keywords = ['code', 'is', 'otp', 'pin', 'verification', 'auth', 'কোড', 'رمز', 'your code']
    keywords_pattern = '|'.join(otp_keywords)
    keyword_match = re.search(rf'(?:{keywords_pattern})\s*(?:is|:|-|=)?\s*([a-z0-9]{{4,10}})', clean_text, re.I)
    if keyword_match and keyword_match.group(1).isdigit():
        return keyword_match.group(1)
        
    keyword_match_rev = re.search(rf'([a-z0-9]{{4,10}})\s*(?:is your|is the|কোড)', clean_text, re.I)
    if keyword_match_rev and keyword_match_rev.group(1).isdigit():
        return keyword_match_rev.group(1)

    # 3. Google OTP
    g_match = re.search(r'G-(\d{6})', clean_text, re.IGNORECASE)
    if g_match: return g_match.group(1)

    # 4. Digit sequences fallback
    digit_matches = re.findall(r'(?<!\d)\d{4,8}(?!\d)', clean_text)
    if digit_matches: return digit_matches[0]

    return None

def parse_panel_response(response_text, p_config=None):
    results = []
    p_type = p_config.get("type", "API Panel") if p_config else "API Panel"
    
    n_col_name = p_config.get("num_col_name", "number").lower() if p_config else "number"
    m_col_name = p_config.get("msg_col_name", "message").lower() if p_config else "message"
    n_idx = int(p_config.get("num_col_idx", 1)) - 1 if p_config and p_config.get("num_col_idx") else 1
    m_idx = int(p_config.get("msg_col_idx", 2)) - 1 if p_config and p_config.get("msg_col_idx") else 2

    if p_type == "Auto Captcha Panel":
        try:
            soup = BeautifulSoup(response_text, 'html.parser')
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                if not rows: continue
                
                # 🌟 Option 1 + Smart HTML Detection: কলামের নাম ও ব্যবহারকারীর দেওয়া সিরিয়াল দিয়ে সঠিক পজিশন বের করা
                final_n_idx = n_idx
                final_m_idx = m_idx
                
                # প্রথম রো (Header) চেক করে কলামের আসল সিরিয়াল মিলিয়ে নেওয়া
                header_cells = rows[0].find_all(['th', 'td'])
                for i, cell in enumerate(header_cells):
                    c_text = cell.get_text(strip=True).lower()
                    if n_col_name in c_text: final_n_idx = i
                    if m_col_name in c_text: final_m_idx = i

                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    
                    # হেডার রো (যেখানে সব th থাকে) সেগুলো থেকে ডাটা নিবে না
                    if all(c.name == 'th' for c in cols): continue
                    
                    if len(cols) > max(final_n_idx, final_m_idx):
                        # HTML টেবিল থেকে টেক্সট বের করা
                        num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                        msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)
                        
                        clean_num = re.sub(r'\D', '', num_text)
                        
                        # নাম্বারটা আসলেই ৫-১৮ ডিজিটের কিনা তা নিশ্চিত করা (যাতে উল্টাপাল্টা টেক্সট না আসে)
                        if clean_num and 5 <= len(clean_num) <= 18:
                            otp = extract_otp_code(msg_text)
                            if otp and len(msg_text) > 4:
                                results.append({"number": clean_num, "message": msg_text, "otp": otp})
        except Exception as e:
            pass
    else:
        try:
            data = json.loads(response_text)
            temp_results = []
            
            def process_item(item):
                pot_nums_list = []
                pot_msg = None
                values = []
                
                if isinstance(item, dict):
                    # ১. প্রথমে পরিচিত JSON Key (যেমন: num, phone, sms) দিয়ে খোঁজার চেষ্টা
                    lower_keys = {str(k).lower(): v for k, v in item.items()}
                    for k in ["number", "num", "phone", "msisdn", "sender"]:
                        if k in lower_keys:
                            clean_val = re.sub(r'\D', '', str(lower_keys[k]))
                            if 5 <= len(clean_val) <= 18:
                                if clean_val not in pot_nums_list: pot_nums_list.append(clean_val)
                    for k in ["message", "msg", "sms", "content", "text"]:
                        if k in lower_keys:
                            val = str(lower_keys[k])
                            if len(val) > 4:
                                pot_msg = val
                                break
                    values = list(item.values())
                elif isinstance(item, list):
                    values = item

                # ২. যদি Key দিয়ে না পাওয়া যায়, তবে Smart Blind Scan (সব ভ্যালু চেক করবে)
                for v in values:
                    if isinstance(v, (dict, list)) or v is None: continue
                    v_str = str(v).strip()
                    
                    # Number Detection: 7 থেকে 18 ডিজিট
                    clean_v = re.sub(r'\D', '', v_str)
                    if 7 <= len(clean_v) <= 18 and not re.search(r'[a-zA-Z]', v_str):
                        # Date/Time/IP এড়ানোর লজিক
                        if not re.search(r'\d{4}[-/]\d{2}[-/]\d{2}', v_str) and not re.search(r'\d{2}:\d{2}:\d{2}', v_str) and "." not in v_str:
                            if clean_v not in pot_nums_list:
                                pot_nums_list.append(clean_v)
                    
                    # Message Detection: 5 অক্ষরের বেশি এবং শুধু সংখ্যা নয়
                    if len(v_str) > 4 and not v_str.isdigit():
                        if extract_otp_code(v_str):
                            if pot_msg is None or len(v_str) > len(pot_msg):
                                pot_msg = v_str
                                
                # 🌟 ৩. Multiple Numbers Logic (User Priority > Second Number > First Number)
                pot_num = None
                if pot_nums_list:
                    matched_user_num = None
                    for n in pot_nums_list:
                        # চেক করবে ইউজারের অ্যাসাইন করা নাম্বারের তালিকায় এই নাম্বারটি আছে কি না
                        if n in stex_assigned_numbers or any(n in str(key) for key in stex_assigned_numbers.keys()):
                            matched_user_num = n
                            break
                    
                    if matched_user_num:
                        pot_num = matched_user_num
                    elif len(pot_nums_list) >= 2:
                        pot_num = pot_nums_list[1] # ইউজারের কাছে না থাকলে সরাসরি দ্বিতীয় নাম্বারটি নেবে
                    else:
                        pot_num = pot_nums_list[0]
                            
                if pot_num and pot_msg:
                    otp = extract_otp_code(pot_msg)
                    if otp:
                        temp_results.append({"number": pot_num, "message": pot_msg, "otp": otp})
                        
            def traverse_json(node):
                if isinstance(node, list):
                    if len(node) > 0 and not isinstance(node[0], (dict, list)):
                        # It's a flat list representing one record
                        process_item(node)
                    for child in node:
                        if isinstance(child, (dict, list)):
                            traverse_json(child)
                elif isinstance(node, dict):
                    process_item(node)
                    for val in node.values():
                        if isinstance(val, (dict, list)):
                            traverse_json(val)

            traverse_json(data)
            
            # Remove duplicates
            seen = set()
            for r in temp_results:
                uid = f"{r['number']}_{r['otp']}"
                if uid not in seen:
                    seen.add(uid)
                    results.append(r)
        except: pass
        
    return results

# 🌟 Advanced Automated Background Captcha Solver 🌟
def attempt_auto_login(p, idx):
    login_url = p.get("login_url", "").strip()
    if not login_url.startswith("http"):
        login_url = "http://" + login_url
        
    if not login_url.lower().endswith('/login') and not login_url.lower().endswith('.php'):
        login_url = f"{login_url.rstrip('/')}/login"
        
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    })
    
    try:
        res = session.get(login_url, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        all_text = res.text
        
        # 1. SOLVE CAPTCHA (Exact bot 3.py logic)
        captcha_match = re.search(r'(\d+\s*[\+\-\*]\s*\d+)\s*[=\?:]', all_text)
        if not captcha_match:
            captcha_match = re.search(r'what is\s*(\d+\s*[\+\-\*]\s*\d+)', all_text, re.I)
        if not captcha_match:
            elements = soup.find_all(["label", "div", "span", "p", "strong"])
            for el in elements:
                txt = el.get_text(separator=" ", strip=True)
                if any(op in txt for op in ["+", "-", "*"]):
                    m = re.search(r'(\d+\s*[\+\-\*]\s*\d+)', txt)
                    if m:
                        captcha_match = m
                        break
                        
        captcha_text = captcha_match.group(1) if captcha_match else "0 + 0"
        answer = "0"
        m2 = re.search(r'(\d+)\s*([\+\-\*])\s*(\d+)', captcha_text)
        if m2:
            a, op, b = int(m2.group(1)), m2.group(2), int(m2.group(3))
            if op == '+': answer = str(a + b)
            elif op == '-': answer = str(a - b)
            elif op == '*': answer = str(a * b)

        # 2. FIND FORM
        form = soup.find("form")
        if not form:
            p["login_status"] = "❌ No login form found"
            return False
            
        action = form.get("action")
        from urllib.parse import urljoin
        post_url = urljoin(login_url, action) if action else login_url

        form_data = {}
        for hidden in form.find_all("input", type="hidden"):
            name = hidden.get("name")
            if name: form_data[name] = hidden.get("value") or ""
        
        user_input = form.find("input", {"name": re.compile(r"user|email|id", re.I)}) or \
                     form.find("input", {"type": "text", "placeholder": re.compile(r"user|email", re.I)}) or \
                     form.find("input", {"type": "text"})
                     
        pass_input = form.find("input", {"name": re.compile(r"pass", re.I)}) or \
                     form.find("input", {"type": "password"})
                     
        captcha_input = form.find("input", {"placeholder": re.compile(r"answer|ans|code|verification|value|captcha", re.I)}) or \
                        form.find("input", {"name": re.compile(r"ans|captcha|ver|code", re.I)})
        
        user_field = user_input.get("name") if user_input else "username"
        pass_field = pass_input.get("name") if pass_input else "password"
        captcha_field = captcha_input.get("name") if captcha_input else "answer"

        form_data[user_field] = p.get("username", "")
        form_data[pass_field] = p.get("password", "")
        if captcha_field:
            form_data[captcha_field] = answer

        # 3. SUBMIT
        # Some Auto Captcha panels reject direct form posts with 403 unless
        # the request carries the same browser-style security headers as the
        # login page.
        session.headers.update({
            "Referer": login_url,
            "Origin": _panel_origin(login_url),
        })
        login_req = session.post(post_url, data=form_data, allow_redirects=True, timeout=15)
        
        # 4. VERIFY (Exact bot 3.py check logic)
        msg_link = p.get("msg_link", "").strip()
        if not msg_link.startswith("http") and msg_link != "":
            msg_link = "http://" + msg_link
            
        check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"
        
        check_res = session.get(
            check_url,
            headers={
                "Referer": login_req.url or login_url,
                "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
            },
            allow_redirects=True,
            timeout=10,
        )
        
        login_req_text = login_req.text.lower()
        check_text = check_res.text.lower()
        login_verified = (
            login_req.status_code < 400
            and check_res.status_code < 400
            and not _panel_response_is_login_page(login_req)
            and not _panel_response_is_login_page(check_res)
            and (
                "logout" in login_req_text
                or "logout" in check_text
                or "sms reports" in check_text
                or "dashboard" in check_text
                or "cdrs" in check_text
            )
        )
        if login_verified:
            panel_sessions[idx] = session
            p["login_status"] = "✅ Active & Fetching"
            return True
        else:
            # এখানে ফেইল হলে অংক কী পেয়েছিল তা দেখা যাবে
            p["login_status"] = f"❌ Login Failed (Math: {captcha_text} = {answer})"
            return False
            
    except Exception as e:
        p["login_status"] = f"❌ Error: {str(e)[:20]}"
        
    return False

def panel_monitor_thread():
    global processed_otps, recent_traffic, panel_sessions
    while True:
        try:
            for idx, p in enumerate(bot_settings.get("panels", [])):
                if p.get("status") == "ON":
                    
                    if p.get("type") == "Auto Captcha Panel":
                        sess = panel_sessions.get(idx)
                        
                        if not sess:
                            now = time.time()
                            if now - p.get("last_login_attempt", 0) < 300:  # ✅ FIX: 5min cooldown — prevents captcha spam loop
                                continue 
                            p["last_login_attempt"] = now
                            
                            success = attempt_auto_login(p, idx)
                            save_db() # Save login status text to show in settings
                            if not success:
                                continue 
                            sess = panel_sessions.get(idx)
                            
                        try:
                            # 🌟 auto sessions with sAjaxSource and Fallback HTML Parser
                            # 🌟 BUG FIX: auto-detect /agent/ vs /client/ path (smshadi.net fix)
                            _cpt_url = p.get("msg_link", "").strip()
                            if not _cpt_url:
                                _cbase = p.get("login_url", "").split("/login")[0].strip()
                                if not _cbase.startswith("http"): _cbase = "http://" + _cbase
                                _cpt_url = f"{_cbase}/client/SMSCDRStats"
                            _cpt_urls = [_cpt_url]
                            if "/client/" in _cpt_url:
                                _cpt_urls.append(_cpt_url.replace("/client/", "/agent/"))
                            elif "/agent/" in _cpt_url:
                                _cpt_urls.append(_cpt_url.replace("/agent/", "/client/"))
                            parsed_data, res_text = [], ""
                            _session_errors = []
                            for _cu in _cpt_urls:
                                try:
                                    parsed_data, res_text = fetch_cpt_panel_cdrs(p, sess, _cu)
                                    if parsed_data:
                                        if _cu != p.get("msg_link", ""):
                                            p["msg_link"] = _cu
                                            save_db()
                                        break
                                except PanelSessionExpired as _ce:
                                    # One role path can redirect to login while
                                    # the alternate /agent/ or /client/ path is
                                    # still valid for the same session.
                                    _session_errors.append(_ce)
                                    continue
                                except Exception as _ce:
                                    continue
                            if not parsed_data and _session_errors and len(_session_errors) == len(_cpt_urls):
                                raise _session_errors[-1]
                            p["login_status"] = "✅ Active & Fetching"
                        except PanelSessionExpired:
                            p["login_status"] = "❌ Session Expired (Retrying...)"
                            if idx in panel_sessions: del panel_sessions[idx]
                            # Allow the next loop to re-authenticate immediately
                            # instead of waiting through the normal first-login cooldown.
                            p["last_login_attempt"] = 0
                            save_db()
                            continue
                        except Exception as e:
                            # A 403/500/bad AJAX response is not proof that the
                            # cookie expired. Keep the session and retry polling.
                            p["login_status"] = f"⚠️ Panel fetch error (session kept): {str(e)[:45]}"
                            log_admin_error(f"Panel fetch {p.get('name', idx)}", e)
                            save_db()
                            continue

                    elif p.get("type") == "Web Login Panel":
                        # 🌟 NEW: Web Login Panel — email/password login, no captcha
                        _wlogin = p.get("login_url", "").strip()
                        _wemail = p.get("email", "").strip()
                        _wpass  = p.get("password", "").strip()
                        if not _wlogin or not _wemail or not _wpass: continue
                        _wsess = panel_sessions.get(idx)
                        if not _wsess:
                            _wnow = time.time()
                            if _wnow - p.get("last_login_attempt", 0) < 120: continue
                            p["last_login_attempt"] = _wnow
                            try:
                                _wsess = requests.Session()
                                _wsess.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                                _wlr = _wsess.get(_wlogin, timeout=15)
                                _wsoup = BeautifulSoup(_wlr.text, "html.parser")
                                _wform = _wsoup.find("form")
                                _wpdata = {}
                                if _wform:
                                    for _wi in _wform.find_all("input"):
                                        _wn, _wv = _wi.get("name", ""), _wi.get("value", "")
                                        if _wn: _wpdata[_wn] = _wv
                                for _wk in list(_wpdata.keys()):
                                    if any(x in _wk.lower() for x in ["email", "user", "login"]): _wpdata[_wk] = _wemail
                                    elif any(x in _wk.lower() for x in ["pass", "pwd"]): _wpdata[_wk] = _wpass
                                _wact = (_wform.get("action", _wlogin) if _wform else _wlogin)
                                if not str(_wact).startswith("http"):
                                    _wact = _wlogin.rsplit("/", 1)[0] + "/" + str(_wact).lstrip("/")
                                _wpost = _wsess.post(_wact, data=_wpdata, timeout=15, allow_redirects=True)
                                if "logout" in _wpost.text.lower() or "dashboard" in _wpost.text.lower():
                                    panel_sessions[idx] = _wsess
                                    p["login_status"] = "✅ Active (Web Login)"
                                    save_db()
                                else:
                                    p["login_status"] = "❌ Web Login Failed (check credentials)"
                                    save_db(); continue
                            except Exception as _we:
                                log_admin_error(f"WebPanel login {p.get('name','?')}", _we, critical=True)
                                p["login_status"] = f"❌ Error: {str(_we)[:60]}"
                                save_db(); continue
                        try:
                            _wsms = p.get("sms_url", "").strip()
                            if not _wsms:
                                _wbase = _wlogin.rsplit("/login", 1)[0] if "/login" in _wlogin else _wlogin.rsplit("/", 1)[0]
                                for _wcp in ["/sms", "/cdr", "/dashboard", "/inbox", "/messages", "/client/SMSCDRStats", "/agent/SMSCDRStats"]:
                                    try:
                                        _wcr = _wsess.get(f"{_wbase}{_wcp}", timeout=10)
                                        if _wcr.status_code == 200 and len(_wcr.text) > 500:
                                            _wsms = f"{_wbase}{_wcp}"; p["sms_url"] = _wsms; save_db(); break
                                    except: continue
                            if not _wsms: continue
                            parsed_data, _ = fetch_cpt_panel_cdrs(p, _wsess, _wsms)
                            p["login_status"] = "✅ Active (Web Login)"
                            save_db()
                        except PanelSessionExpired:
                            log_admin_error(f"WebPanel session expired {p.get('name','?')}", "Panel redirected to login")
                            if idx in panel_sessions: del panel_sessions[idx]
                            p["last_login_attempt"] = 0
                            p["login_status"] = "❌ Session Expired (Retrying...)"
                            save_db(); continue
                        except Exception as _we3:
                            log_admin_error(f"WebPanel poll {p.get('name','?')}", _we3, critical=True)
                            save_db(); continue

                    elif p.get("api_url") or p.get("full_api_url"): 
                        full_url = p.get("full_api_url", "").strip()
                        url = p.get("api_url", "").strip()
                        token = p.get("token", "").strip()
                        if not full_url and not url: continue
                        
                        urls_to_try = []
                        if full_url:
                            urls_to_try.append(full_url)
                        else:
                            if "{token}" in url or "{key}" in url:
                                urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                            elif "token=" in url or "key=" in url:
                                urls_to_try.append(url)
                            else:
                                sep = '&' if '?' in url else '?'
                                urls_to_try.append(f"{url}{sep}token={token}")
                                urls_to_try.append(f"{url}{sep}key={token}&start=0")
                                urls_to_try.append(f"{url}{sep}key={token}")
                            
                        parsed_data = []
                        # 🌟 Browser Bypass (403 Forbidden Fix)
                        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                        for try_url in urls_to_try:
                            try:
                                res = requests.get(try_url, headers=headers, timeout=10)
                                parsed_data = parse_panel_response(res.text, p)
                                if parsed_data:
                                    if not full_url and try_url != url and token:
                                        p["api_url"] = try_url.replace(token, "{token}")
                                        save_db()
                                    break
                            except: continue
                        if not parsed_data: continue
                    else:
                        continue
                    
                    if p.get("type") != "Auto Captcha Panel":
                        limit = p.get("records", 0)
                        if limit > 0: parsed_data = parsed_data[:limit]
                        
                    for item in parsed_data:
                        num = item["number"]
                        otp = item["otp"]
                        msg_text = item["message"]
                        # Clean OTP: if panel returned full SMS/long string, extract numeric
                        if otp and not re.match(r"^\d{4,8}$", str(otp).strip()):
                            _ex = extract_otp_code(msg_text)
                            if _ex: otp = _ex
                        unique_id = f"{num}_{otp}"
                        
                        if unique_id not in processed_otps and not is_otp_duplicate(num, otp):
                            with _otp_dedup_lock:
                                if unique_id in processed_otps: pass  # double-check under lock
                                else:
                                    processed_otps.add(unique_id)
                                    if len(processed_otps) > 5000:
                                        processed_otps.difference_update(list(processed_otps)[:2500])
                                 
                            char, iso = get_flag_and_code(num)
                            app_full_name, prem_app_html = get_service_info_html(
                                p.get("service") or p.get("app") or "", msg_text)
                            current_time = time.time()
                            
                            recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": num,
                                "time": current_time
                            })
                            # 🌟 v2: update panel health timestamp
                            try:
                                _pname = p.get("name","")
                                if _pname: bot_settings.setdefault("panel_last_otp_time",{})[_pname] = current_time
                            except: pass
                            # 🌟 শুধু লোকাল ফাইলে সেভ করবে, Firestore এ অহেতুক Write করবে না!
                            save_local_db()
                                 
                            display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                            masked = mask_number(display_num)
                            lang = detect_language(msg_text)
                            
                            display_msg = render_otp_msg(num, otp, app_full_name, msg_text, for_group=True)
                            for fw in bot_settings.get("fw_groups", []):
                                send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=app_full_name)})
                            owners = []
                            clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                            # ✅ F1 INSTANT: O(1) map lookup — zero-delay private OTP delivery
                            _fast_ow = number_to_owner_map.get(clean_api_num)
                            if _fast_ow: owners.append(_fast_ow)
                            
                            # 🌟 ALGORITHM FIX: সরাসরি Active Sessions থেকে মালিক খোঁজা 
                            # (কারণ Local Stock থেকে নাম্বার Assign হওয়ার সাথে সাথে ডিলিট হয়ে যায়)
                            if not owners:
                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owners.append(uid)
                                            break
                                        
                            # Backup: check ALL assigned_numbers dicts so OTP reaches correct user
                            if not owners:
                                _all_assigned_maps = [
                                    stex_assigned_numbers, voltx_assigned_numbers,
                                    zenex_assigned_numbers, yehub_assigned_numbers,
                                    nexusx_assigned_numbers, fastx_assigned_numbers,
                                    nexaotp_assigned_numbers, xeron_assigned_numbers,
                                    numpanel_assigned_numbers,

                                ]
                                for _amap in _all_assigned_maps:
                                    for _an, _ao in _amap.items():
                                        _clean_an = str(_an).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        _ao_uid = _ao if isinstance(_ao, int) else (_ao.get("user") if isinstance(_ao, dict) else None)
                                        if not _ao_uid: continue
                                        if _clean_an == clean_api_num or (len(_clean_an) >= 8 and _clean_an.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(_clean_an[-8:])):
                                            owners.append(_ao_uid)
                                            break
                                    if owners: break
                                        
                            owners = list(set(owners)) 
                            for owner_id in owners:
                                # 🌟 Use active private OTP template (respects user's template selection)
                                reward = float(bot_settings.get("otp_reward", 0.0))
                                if reward > 0:
                                    update_balance(owner_id, reward)
                                send_message(owner_id, render_otp_msg(num, otp, app_full_name, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=app_full_name)})
                                if db:
                                    try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                    except: pass
        except Exception as e:
            pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s for faster OTP detection

# ==========================================
# Firebase User Management
# ==========================================
# 🌟 Local User Cache: বারবার Firestore থেকে Read করা বন্ধ করবে!
user_cache = {}

def get_user(user_id):
    if user_id in user_cache: return user_cache[user_id]
    if not db: return {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0}
    
    doc_ref = db.collection('users').document(str(user_id))
    doc = doc_ref.get()
    if doc.exists: 
        data = doc.to_dict()
        if "total_otps" not in data: data["total_otps"] = 0
        if "banned" not in data: data["banned"] = False
        if "verified" not in data: data["verified"] = False
        user_cache[user_id] = data
        return data
    else:
        new_user = {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0, "banned": False, "verified": False}
        doc_ref.set(new_user)
        user_cache[user_id] = new_user
        return new_user

def update_balance(user_id, amount):
    if user_id in user_cache:
        user_cache[user_id]["balance"] = user_cache[user_id].get("balance", 0.0) + float(amount)
    if not db: return
    try:
        doc_ref = db.collection('users').document(str(user_id))
        # 🌟 No more .get() before update! Saves 1 Read Cost instantly!
        doc_ref.set({"user_id": user_id, "balance": firestore.Increment(float(amount))}, merge=True)
    except: pass

def process_pending_referral(new_user_id):
    """Pay and count a referral exactly once, then refresh the inviter cache."""
    if not db:
        return False
    ref_message = None
    inviter_id = None
    reward = 0.0
    try:
        with _referral_lock:
            new_user_ref = db.collection("users").document(str(new_user_id))
            doc = new_user_ref.get()
            if not doc.exists:
                return False
            user_data = doc.to_dict() or {}
            inviter_raw = user_data.get("referred_by")
            if not inviter_raw or user_data.get("ref_paid"):
                return False
            try:
                inviter_id = int(inviter_raw)
            except (TypeError, ValueError):
                return False
            if inviter_id == int(new_user_id):
                return False

            # Mark first while holding the process lock so /start and check_fj
            # cannot pay the same referral twice in this bot process.
            new_user_ref.set({"ref_paid": True}, merge=True)
            reward = float(bot_settings.get("refer_reward", 0.2))
            update_balance(inviter_id, reward)
            inviter_ref = db.collection("users").document(str(inviter_id))
            inviter_ref.set(
                {"user_id": inviter_id, "total_refers": firestore.Increment(1)},
                merge=True,
            )

            # get_user() is cached for low Firestore read cost. Keep the
            # displayed referral total in sync immediately after Increment.
            inviter_cache = user_cache.get(inviter_id)
            if inviter_cache is not None:
                try:
                    inviter_cache["total_refers"] = int(inviter_cache.get("total_refers", 0)) + 1
                except (TypeError, ValueError):
                    inviter_cache["total_refers"] = 1

            ref_message = (
                f"{PEM['gift']} <b>New Referral!</b>\n"
                f"------------------\n"
                f"🔥 <b>You Received {reward} {get_currency_sym()}</b>\n"
                f"------------------\n"
                f"{PEM['user']} <b>From User ID:</b> <code>{new_user_id}</code>"
            )
        if ref_message:
            send_message(inviter_id, render_body_text(ref_message))
        return True
    except Exception as referral_error:
        log_admin_error("process_pending_referral", referral_error)
        return False

def add_referral(inviter_id, new_user_id):
    if not db:
        return False
    try:
        new_user_ref = db.collection("users").document(str(new_user_id))
        if new_user_ref.get().exists:
            return False
        get_user(new_user_id)
        new_user_ref.set(
            {"referred_by": int(inviter_id), "ref_paid": False},
            merge=True,
        )
        return process_pending_referral(new_user_id)
    except Exception as referral_error:
        log_admin_error("add_referral", referral_error)
        return False

# Load persisted pending withdrawals on startup
_load_pending_withdrawals()

# ==========================================
# UI Keyboards & Menu Builders
# ==========================================
def get_cancel_kb():
    return {"inline_keyboard": [[bs_button(
        "btn_cancel", "Cancel", callback_data="cancel_state",
        default_emoji="5267490665117275176", default_style="danger"
    )]]}

def main_menu(user_id):
    hidden = bot_settings.get("hidden_buttons", [])
    def _s(k): return k not in hidden
    # ══════════════════════════════════════════════════════════
    # FIX: Unified button property getter
    # Priority: Button Studio override > old button_emojis/menu_btn_names > language > registry default
    # Before this fix, main_menu() used button_emojis/menu_btn_names dicts and
    # hardcoded style strings — completely ignoring btn_studio changes.
    # ══════════════════════════════════════════════════════════
    _OLD_TO_BS = {
        "get_number":   "menu_get_number",
        "search_number":"menu_search",
        "traffic":      "menu_traffic",
        "two_fa":       "menu_2fa",
        "refer":        "menu_refer",
        "withdrawal":   "menu_withdrawal",
        "support":      "menu_support",
        "profile":      "menu_profile",
    }
    def _btn(old_key):
        bs_key = _OLD_TO_BS.get(old_key, f"menu_{old_key}")
        bs_ov  = bot_settings.get("btn_studio", {}).get(bs_key, {})
        reg    = _BS_REGISTRY.get(bs_key, ("BUTTON", "5258476306152038031", "primary"))
        # Name: Button Studio > old menu_btn_names > language translation > registry default
        name  = (bs_ov.get("name")
                 or bot_settings.get("menu_btn_names", {}).get(old_key)
                 or get_menu_btn_name(old_key, user_id)
                 or reg[0])
        # Emoji: Button Studio > old button_emojis > registry default
        # Keep reading the old "2fa" storage key for settings saved by
        # versions that used the alias, while writing/using "two_fa" now.
        legacy_emoji = (
            bot_settings.get("button_emojis", {}).get("2fa", "")
            if old_key == "two_fa" else ""
        )
        emoji = (bs_ov.get("emoji")
                 or bot_settings.get("button_emojis", {}).get(old_key)
                 or legacy_emoji
                 or reg[1])
        # Style: Button Studio > registry default  (was hardcoded before — now dynamic)
        style = bs_ov.get("style") or reg[2]
        return name, emoji, style
    # Do not hard-code the menu rows. Button Studio stores a canonical
    # bs_key order (for Move Up/Down) and a per-row setting (1/2/3).
    # The old implementation ignored both settings, so the studio appeared
    # to save successfully while the user's real menu never changed.
    kb = []
    bs_to_old = {bs_key: old_key for old_key, bs_key in _OLD_TO_BS.items()}
    menu_buttons = []
    for bs_key in _bs_group_keys("menu"):
        old_key = bs_to_old.get(bs_key)
        if not old_key or not _s(old_key):
            continue
        _n, _e, _st = _btn(old_key)
        menu_buttons.append({"text": _n, "icon_custom_emoji_id": _e, "style": _st})

    # Use the same layout helper as every other Button Studio group.
    # This keeps menu ordering and row width behaviour identical across
    # reply keyboards and inline keyboards.
    kb.extend(bs_group_layout("menu", {
        bs_key: button
        for bs_key, button in zip(
            [k for k in _bs_group_keys("menu")
             if bs_to_old.get(k) and _s(bs_to_old[k])],
            menu_buttons
        )
    }))

    if is_admin(user_id):
        kb.append([{"text": "Admin Panel", "icon_custom_emoji_id": "5258216851472654189", "style": "danger"}])
    return {"keyboard": kb, "resize_keyboard": True}

def _html_escape_text(value):
    return str(value or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def _short_raw_preview(value, limit=280):
    """Truncate template source without leaving a half-written tag behind."""
    text = str(value or "")
    if len(text) > limit:
        cut = text[:limit]
        if cut.rfind("<") > cut.rfind(">"):
            cut = cut[:cut.rfind("<")]
        text = cut.rstrip() + " \u2026"
    return _html_escape_text(text)

def otp_template_details_text(tpl_key):
    """Build the template detail screen (rendered preview + escaped raw body)."""
    tpl = get_effective_otp_templates().get(str(tpl_key), {})
    name = tpl.get("name", f"Template {tpl_key}")
    ag = str(bot_settings.get("otp_group_template", "1"))
    ap = str(bot_settings.get("otp_private_template", "1"))
    gm = "\u2705 Active" if str(tpl_key) == ag else "\u25cb"
    pm = "\u2705 Active" if str(tpl_key) == ap else "\u25cb"
    btn = str(tpl.get("btn_text", "N/A"))
    preview = render_otp_msg("249127250692", "675056", "WhatsApp",
                             "Your WhatsApp code is 675056", True, tpl=tpl)
    return render_body_text(
        f"\U0001F4CB <b>{name}</b>\n"
        f"Group: {gm} | Private: {pm}\n"
        f"\U0001F511 Btn: {_html_escape_text(btn)}\n"
        f"Emoji ID: <code>{_html_escape_text(tpl.get('btn_emoji', ''))}</code>\n\n"
        f"<b>Live preview:</b>\n{preview}\n\n"
        f"<b>Raw body:</b>\n<pre>{_short_raw_preview(tpl.get('group_body', ''))}</pre>"
    )

_OTP_TEMPLATE_MANAGER_ALIASES = {
    "otp_templates", "otp_template", "otp_manager", "otp_tpl_menu", "otp_tpl_list",
    "manage_otp_templates", "manage_otp_template", "manage_otp_tpl", "otp_templates_menu",
}

def open_otp_template_manager(chat_id, msg_id=None):
    """Open the OTP Template Manager; fall back to a new message when editing fails."""
    templates = get_effective_otp_templates()
    ag = str(bot_settings.get("otp_group_template", "1"))
    ap = str(bot_settings.get("otp_private_template", "1"))
    tg = templates.get(ag, {}).get("name", f"Template {ag}")
    tp = templates.get(ap, {}).get("name", f"Template {ap}")
    mask = bot_settings.get("otp_mask", "\u2756DRGN\u2756")
    txt = render_body_text(
        f"\U0001F4CB <b>OTP Template Manager</b>\n\n"
        f"\U0001F7E2 Group: <b>{tg}</b>\n"
        f"\U0001F535 Private: <b>{tp}</b>\n"
        f"\U0001F511 Mask: <code>{mask}</code>\n\n"
        f"Select a template to configure it:"
    )
    _edit_or_send(chat_id, msg_id, txt, reply_markup=otp_templates_keyboard())
    return True

def otp_templates_keyboard():
    templates = get_effective_otp_templates()
    active_g = str(bot_settings.get("otp_group_template", "1"))
    active_p = str(bot_settings.get("otp_private_template", "1"))
    kb = []
    for key in sorted(templates.keys(), key=lambda x: int(x) if x.isdigit() else 999):
        tpl = templates[key]
        name = tpl.get("name", f"Template {key}")
        marks = ("✅G" if key == active_g else "○G") + " " + ("✅P" if key == active_p else "○P")
        style = "success" if (key == active_g or key == active_p) else "primary"
        kb.append([{"text": f"{marks} {name}", "callback_data": f"otp_tpl_view_{key}", "style": style}])
    kb.append([{"text": "➕ Add Custom Template", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "otp_tpl_add_custom", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def otp_template_view_keyboard(tpl_key):
    active_g = str(bot_settings.get("otp_group_template", "1"))
    active_p = str(bot_settings.get("otp_private_template", "1"))
    is_custom = str(tpl_key) not in DEFAULT_OTP_TEMPLATES_DATA
    tpl = get_effective_otp_templates().get(str(tpl_key), {})
    use_mask = tpl.get("use_mask", True)
    show_fm  = tpl.get("show_full_msg_btn", False)
    is_active = (str(tpl_key) == active_g and str(tpl_key) == active_p)
    kb = []
    if is_active:
        kb.append([{"text": "🟢 Active Template (Group + Private)", "callback_data": "ignore", "style": "primary"}])
    else:
        kb.append([{"text": "✅ Set Active (Group + Private)", "icon_custom_emoji_id": "5431757002227326599", "callback_data": f"otp_tpl_set_both_{tpl_key}", "style": "success"}])
    kb.append([{"text": "👁 Demo Pathao (Live)", "icon_custom_emoji_id": "5258476306152038031", "callback_data": f"otp_tpl_demo_{tpl_key}", "style": "success"}])
    kb.append([{"text": "✏️ Edit Group Body", "callback_data": f"otp_tpl_eg_{tpl_key}", "style": "primary"},
               {"text": "✏️ Edit Private Body", "callback_data": f"otp_tpl_ep_{tpl_key}", "style": "primary"}])
    kb.append([{"text": "✏️ Edit Btn Text", "callback_data": f"otp_tpl_ebt_{tpl_key}", "style": "primary"},
               {"text": "✏️ Edit Btn Emoji", "callback_data": f"otp_tpl_ebe_{tpl_key}", "style": "primary"}])
    # The Fresh Number and OTP Group buttons are available for every
    # template, including the original 1–15 built-ins and new custom ones.
    kb.append([
        {"text": "🔗 Edit Number Link", "callback_data": f"otp_tpl_enl_{tpl_key}", "style": "primary"},
        {"text": "🔗 Edit Channel Link", "callback_data": f"otp_tpl_ecl_{tpl_key}", "style": "primary"},
    ])
    proxy_link = tpl.get("proxy_button_link") or bot_settings.get("proxy_bot_link", "")
    kb.append([
        {"text": "🔗 Edit Proxy Link", "callback_data": f"otp_tpl_epl_{tpl_key}",
         "style": "success" if proxy_link else "primary"},
        {"text": "✏️ Edit Proxy Name", "callback_data": f"otp_tpl_ept_{tpl_key}", "style": "primary"},
    ])
    kb.append([
        {"text": "✏️ Edit Fresh Name", "callback_data": f"otp_tpl_ent_{tpl_key}", "style": "primary"},
        {"text": "✏️ Edit OTP Group Name", "callback_data": f"otp_tpl_egt_{tpl_key}", "style": "primary"},
    ])
    kb.append([
        {"text": "🎨 Fresh Emoji", "callback_data": f"otp_tpl_ene_{tpl_key}", "style": "primary"},
        {"text": "🎨 OTP Group Emoji", "callback_data": f"otp_tpl_ege_{tpl_key}", "style": "primary"},
    ])
    fresh_style = get_otp_group_button_style(tpl, "fresh_number")
    group_style = get_otp_group_button_style(tpl, "otp_group")
    style_label = {"primary": "🔵 Blue", "success": "🟢 Green", "danger": "🔴 Red"}
    kb.append([
        {"text": f"Fresh Color: {style_label[fresh_style]}",
         "callback_data": f"otp_tpl_cycle_btn_style_{tpl_key}_fresh", "style": fresh_style},
        {"text": f"Group Color: {style_label[group_style]}",
         "callback_data": f"otp_tpl_cycle_btn_style_{tpl_key}_group", "style": group_style},
    ])
    if len(get_template_group_buttons(tpl)) > 1:
        kb.append([
            {"text": "⬆️ Fresh Up", "callback_data": f"otp_tpl_move_up_{tpl_key}_fresh", "style": "primary"},
            {"text": "⬇️ Fresh Down", "callback_data": f"otp_tpl_move_down_{tpl_key}_fresh", "style": "primary"},
        ])
        kb.append([
            {"text": "⬆️ OTP Group Up", "callback_data": f"otp_tpl_move_up_{tpl_key}_group", "style": "primary"},
            {"text": "⬇️ OTP Group Down", "callback_data": f"otp_tpl_move_down_{tpl_key}_group", "style": "primary"},
        ])
    mask_lbl   = "🔒 Mask: ON" if use_mask else "🔓 Mask: OFF"
    mask_style = "success" if use_mask else "danger"
    fm_lbl     = "👀 Full Msg Btn: ON" if show_fm else "👁 Full Msg Btn: OFF"
    fm_style   = "success" if show_fm else "primary"
    kb.append([{"text": mask_lbl, "callback_data": f"otp_tpl_toggle_mask_{tpl_key}", "style": mask_style},
               {"text": fm_lbl, "callback_data": f"otp_tpl_toggle_fullmsg_{tpl_key}", "style": fm_style}])
    disp_mode = tpl.get("otp_display_mode", "otp_only")
    disp_labels = {"otp_only": "🔑 Group Msg: OTP ONLY", "full": "📩 Group Msg: FULL MESSAGE", "both": "🔀 Group Msg: BOTH"}
    kb.append([{"text": disp_labels.get(disp_mode, disp_labels["otp_only"]), "callback_data": f"otp_tpl_cycle_dispmode_{tpl_key}", "style": "primary"}])
    if is_custom:
        kb.append([{"text": "🗑 Delete Template", "callback_data": f"otp_tpl_del_{tpl_key}", "style": "danger"}])
    kb.append([{"text": "Back to Templates", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_templates", "style": "danger"}])
    return {"inline_keyboard": kb}

def btn_visibility_keyboard():
    BTNS = [("get_number","GET NUMBER"),("search_number","Search Number"),("traffic","TRAFFIC"),("two_fa","2FA ONLINE"),("refer","Refer"),("withdrawal","WITHDRAWAL"),("support","SUPPORT"),("profile","MY PROFILE")]
    hidden = bot_settings.get("hidden_buttons", [])
    kb = [[{"text": f"{'🔴 HIDDEN' if k in hidden else '🟢 VISIBLE'}: {lbl}", "callback_data": f"toggle_menu_btn_{k}", "style": "danger" if k in hidden else "success"}] for k, lbl in BTNS]
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def btn_emojis_keyboard():
    BTNS = [("get_number","GET NUMBER","5258331647358540449"),("search_number","Search Number","5463273785777988426"),("traffic","TRAFFIC","5429184896637607413"),("two_fa","2FA ONLINE","5267421176841398765"),("refer","Refer","5229085643082056010"),("withdrawal","WITHDRAWAL","5258105663359294787"),("support","SUPPORT","5258513401784573443"),("profile","MY PROFILE","5258362837411045098")]
    emojis = bot_settings.get("button_emojis", {})
    kb = [[{"text": f"✏️ {lbl}", "icon_custom_emoji_id": emojis.get(k, d), "callback_data": f"change_menu_btn_emoji_{k}", "style": "primary"}] for k, lbl, d in BTNS]
    kb.append([{"text": "🔄 Reset All to Default", "callback_data": "reset_btn_emojis", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def get_admin_text():
    users_count = len(all_known_users)
    total_files = len(number_batches)
    available_nums = sum(len(b["numbers"]) for b in number_batches.values())
    active_panels = sum(1 for p in bot_settings.get("panels", []) if p.get("status") == "ON")
    total_panels = len(bot_settings.get("panels", []))

    BAR_LEN = 10
    total_ref = max(total_uploaded_stats, available_nums, 1)
    pct = round(available_nums / total_ref * 100)
    filled = max(0, min(round(pct / 100 * BAR_LEN), BAR_LEN))

    if pct > 60:
        bar_char, level_text = "🟩", "HIGH"
    elif pct > 25:
        bar_char, level_text = "🟨", "MED"
    elif pct > 0:
        bar_char, level_text = "🟥", "LOW"
    else:
        bar_char, level_text = "⬜", "EMPTY"

    bar = bar_char * filled + "⬜" * (BAR_LEN - filled)

    txt = (
        "<code>╭────────────────────────╮\n"
        "│   ADMIN DASHBOARD      │\n"
        "╰────────────────────────╯</code>\n"
        f"{PEM['user']} USERS          <b>{users_count}</b>\n"
        f"{PEM['file']} BATCH FILES    <b>{total_files}</b>\n"
        f"{PEM['upload']} UPLOADED       <b>{total_uploaded_stats}</b>\n"
        f"{PEM['num']} ASSIGNED       <b>{total_assigned_stats}</b>\n"
        f"{PEM['gear']} PANELS ON      <b>{active_panels}/{total_panels}</b>\n"
        f"{bar}  <b>{pct}%</b> {level_text}\n"
        f"<b>{available_nums}</b> numbers available"
    )
    return render_body_text(txt)

def admin_panel_keyboard():
    adm_studio_buttons = {
        "adm_leaderboard": bs_button(
            "adm_leaderboard", "🏆 LEADER BOARD SYSTEM",
            callback_data="lb_main", default_style="success"
        ),
        "adm_upload": bs_button(
            "adm_upload", "📂 Upload Number", callback_data="upload_num",
            default_emoji="5431757002227326599", default_style="primary"
        ),
        "adm_broadcast": bs_button(
            "adm_broadcast", "📢 Broadcast", callback_data="broadcast_msg",
            default_emoji="5789428375261023681", default_style="success"
        ),
        "adm_system": bs_button(
            "adm_system", "⚙️ System", callback_data="system_settings",
            default_emoji="5258216851472654189", default_style="success"
        ),
        "adm_delete_files": bs_button(
            "adm_delete_files", "🗑 Delete files",
            callback_data="delete_files", default_style="danger"
        ),
        "adm_used_number": bs_button(
            "adm_used_number", "✅ Used number",
            callback_data="show_used", default_style="success"
        ),
        "adm_unused_number": bs_button(
            "adm_unused_number", "📦 Unused number",
            callback_data="show_unused", default_style="success"
        ),
        "adm_close": bs_button(
            "adm_close", "🚫 Close", callback_data="close_msg",
            default_emoji="5258226313285607065", default_style="danger"
        ),
    }
    # Every Admin Panel button is now managed by the Admin group layout.
    return {"inline_keyboard": bs_group_layout("adm", adm_studio_buttons)}

def system_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "StexSMS Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "stex_control", "style": "success"},
         {"text": "Voltx Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "voltx_control", "style": "primary"}],
        [{"text": "Zenex Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "zenex_control", "style": "success"},
         {"text": "YEHUB Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "yehub_control", "style": "primary"}],
        [{"text": "NEXUS2.0 Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "nexusx_control", "style": "success"},
         {"text": "NumPanel Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "numpanel_control", "style": "primary"}],
        [{"text": "FASTXOTP Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "fastx_control", "style": "success"},
         {"text": "Nexa OTP Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "nexaotp_control", "style": "primary"}],
        [{"text": "MINO SMS Control", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "xeron_control", "style": "success"},
         {"text": "💰 Currency", "icon_custom_emoji_id": "5212965153351416198", "callback_data": "manage_currency", "style": "success"}],
        [{"text": "Force Join System", "icon_custom_emoji_id": "5260730055880876557", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5258513401784573443", "callback_data": "manage_admins", "style": "danger"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5285087932107989972", "callback_data": "manage_otp_groups", "style": "danger"},
         {"text": "User Management", "icon_custom_emoji_id": "5258362837411045098", "callback_data": "user_management", "style": "primary"}], 
        [{"text": "Panel MANAGEMENT", "icon_custom_emoji_id": "5429151133899695790", "callback_data": "manage_panels", "style": "danger"},
         {"text": "🔔 Panel Health", "icon_custom_emoji_id": "5462950031143216831", "callback_data": "panel_health_settings", "style": "success"}],
        [{"text": f'🐉 {bot_settings.get("dxa_label", "Dragon")} Control', "icon_custom_emoji_id": "5258508428212445001", "callback_data": "dxa_control", "style": "primary"},
         {"text": "Premium Emoji", "icon_custom_emoji_id": "5258185631355378853", "callback_data": "manage_emojis", "style": "success"}],
        [{"text": "Menu Design", "icon_custom_emoji_id": "5258450450448915742", "callback_data": "menu_design_list", "style": "primary"},
         {"text": "Test", "icon_custom_emoji_id": "5463245043856844354", "callback_data": "test_message_flow", "style": "primary"}], 
        [{"text": "🔔 Subscriptions", "icon_custom_emoji_id": "5460978422111021593", "callback_data": "manage_subscriptions", "style": "success"},
         {"text": "🔧 Maintenance", "icon_custom_emoji_id": "5462935376714802451", "callback_data": "manage_maintenance", "style": "danger"}],
        [{"text": "🛡 Checker Settings", "icon_custom_emoji_id": "5258185631355378853", "callback_data": "checker_settings", "style": "primary"}],
        # ── OTP / Mask ──────────────────────────────────────────────────
        [{"text": "📋 OTP Templates", "icon_custom_emoji_id": "5258476306152038031", "callback_data": "manage_otp_templates", "style": "success"},
         {"text": "🔐 Change Mask", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "change_otp_mask", "style": "primary"}],
        # ── Language / Visibility ───────────────────────────────────────
        [{"text": "🌍 Language", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "manage_lang_settings", "style": "primary"},
         {"text": "👁 Menu Buttons", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "manage_btn_visibility", "style": "danger"}],
        # ── Broadcast / Full Msg ────────────────────────────────────────
        [{"text": "💬 Full Msg Button", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_full_msg_btn", "style": "primary"},
         {"text": "📢 Upload BC Template", "callback_data": "edit_num_bc_template", "style": "success"}],
        # ── Panel Toggles ───────────────────────────────────────────────
        [{"text": "🧪 Test All Panels", "icon_custom_emoji_id": "5462919317832082236", "callback_data": "test_all_panels", "style": "primary"},
         {"text": "🤖 Bot Branding", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "manage_bot_brand", "style": "success"}],
        # ── Button Studio / Blacklist ───────────────────────────────────
        [{"text": "🎨 Button Studio", "icon_custom_emoji_id": "5258450450448915742", "callback_data": "btn_studio_main", "style": "success"},
         bs_button("adm_blacklist", "🚫 Number Blacklist", callback_data="manage_blacklist",
                   default_emoji="5258226313285607065", default_style="danger")],
        # ── Backup / Restore ───────────────────────────────────────────
        [{"text": "Backup & Restore", "icon_custom_emoji_id": "5257965810634202885", "callback_data": "backup_control", "style": "success"}],
        # ── Daily Report (3 controls in 2 rows) ────────────────────────
        [{"text": f"⏰ Report Time: {bot_settings.get('daily_report_hour',0):02d}:{bot_settings.get('daily_report_minute',0):02d}", "callback_data": "set_report_time", "style": "primary"},
         {"text": f"🔁 Every: {bot_settings.get('report_interval_hours',4)}h", "callback_data": "set_report_interval", "style": "primary"},
         {"text": f"{'📊 Report: ON ✅' if bot_settings.get('daily_report_on', True) else '📊 Report: OFF ❌'}", "callback_data": "toggle_daily_report", "style": "success" if bot_settings.get("daily_report_on", True) else "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
    ]}

def checker_settings_keyboard():
    en = "ON ✅" if bot_settings.get("checker_enabled", False) else "OFF ❌"
    vis = "ON ✅" if bot_settings.get("checker_visible", False) else "OFF ❌"
    api_set = "✅ Set" if bot_settings.get("checker_api_url") else "❌ Not Set"
    return {"inline_keyboard": [
        [{"text": f"Checker: {en}", "callback_data": "checker_toggle_enabled", "style": "success" if bot_settings.get("checker_enabled") else "danger"}],
        [{"text": f"Show Status Dot: {vis}", "callback_data": "checker_toggle_visible", "style": "success" if bot_settings.get("checker_visible") else "danger"}],
        [{"text": f"Set Checker API URL: {api_set}", "callback_data": "checker_set_api_url", "style": "primary"}],
        [{"text": "Set Checker API Key", "callback_data": "checker_set_api_key", "style": "primary"}],
        [{"text": "🟢 Usable  🔵 Logged In Elsewhere  🔴 Banned", "callback_data": "dummy_alert", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
    ]}

def get_user_management_text():
    # 🌟 Fast & Free User Management Stats!
    total = len(all_known_users)
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txt = f"""➖➖➖➖➖➖➖➖
《 👋 USER VIEW 》
➖➖➖➖➖➖➖➖
📊 LIVE STATISTICS:
➖➖➖➖➖➖➖➖
🫂 TOTAL USERS: {total}
✅ VERIFIED USERS: (Hidden to save DB Cost)
🚫 BANNED USERS: (Hidden to save DB Cost)
➖➖➖➖➖➖➖➖
⌛ UPDATED: {now_str}"""
    return render_body_text(txt)

def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5212965153351416198", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Ban/Unban User", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "um_ban_unban", "style": "danger"}],
        [{"text": "User Profile", "icon_custom_emoji_id": "5258362837411045098", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit GET NUMBER", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "md_edit_get_number", "style": "success"},
         {"text": "Edit Search Number", "icon_custom_emoji_id": "5463200135678796607", "callback_data": "md_edit_search_number", "style": "success"}],
        [{"text": "Edit Select Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "md_edit_select_country", "style": "primary"}],
        [{"text": "Edit TRAFFIC", "icon_custom_emoji_id": "5429184896637607413", "callback_data": "md_edit_traffic", "style": "primary"},
         {"text": "Edit Refer", "icon_custom_emoji_id": "5229085643082056010", "callback_data": "md_edit_refer", "style": "primary"}],
        [{"text": "Edit WITHDRAWAL", "icon_custom_emoji_id": "5258105663359294787", "callback_data": "md_edit_withdrawal", "style": "danger"},
         {"text": "Edit SUPPORT", "icon_custom_emoji_id": "5258513401784573443", "callback_data": "md_edit_support", "style": "danger"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5462906239656666557", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def menu_edit_options_keyboard(menu_key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{menu_key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5258216851472654189", "callback_data": f"md_btns_{menu_key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
    ]}

def menu_buttons_list_keyboard(menu_key):
    kb = []
    btns = bot_settings["custom_messages"].get(menu_key, {}).get("buttons", [])
    for idx, btn in enumerate(btns):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"md_delbtn_{menu_key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"md_addbtn_{menu_key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{menu_key}", "style": "primary"}])
    return {"inline_keyboard": kb}

def generate_emoji_txt(mode):
    lines = []
    if mode == "flags":
        for code, info in sorted((bot_settings.get("premium_flags") or {}).items()):
            char, eid = (info or {}).get("char") or "", (info or {}).get("id") or ""
            if not char or not eid:
                continue
            name = ((info or {}).get("name") or str(code)).strip()
            iso = ((info or {}).get("iso") or "").strip().upper()
            head = f"{name} ({code})"
            if iso:
                head += f" ({iso})"
            lines.append(f"{head} {char} " + json.dumps({"emoji": char, "id": eid}, ensure_ascii=False))
    else:
        for key, info in sorted((bot_settings.get("premium_apps") or {}).items()):
            char, eid = (info or {}).get("char") or "", (info or {}).get("id") or ""
            if not char or not eid:
                continue
            name = ((info or {}).get("name") or str(key)).strip()
            lines.append(f"{name} {char} " + json.dumps({"emoji": char, "id": eid}, ensure_ascii=False))
    return "\n".join(lines)

def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5431757002227326599", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5431757002227326599", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def fj_settings_keyboard():
    status_text = 'ON' if bot_settings['fj_on'] else 'OFF'
    status_icon = "5462919317832082236" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_icon, "callback_data": "toggle_fj", "style": "primary"}]]
    fj_names = bot_settings.get("fj_channel_names", {})
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        cur_name = fj_names.get(str(ch), "Join Channel")
        kb.append([
            {"text": f"✏️ {cur_name[:16]}", "callback_data": f"fj_rename_{idx}", "style": "primary"},
            {"text": f"🗑 {str(ch)[:14]}", "callback_data": f"del_fj_{idx}", "style": "danger"}
        ])
    kb.append([{"text": "➕ Add Channel", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_fj", "style": "success"}])
    kb.append([{"text": "✏️ Edit Join Message Text", "callback_data": "fj_edit_msg", "style": "primary"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        text_btn = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        icon_id = "5429184896637607413" if adm == OWNER_ID else "5258226313285607065"
        cb_data = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": text_btn, "icon_custom_emoji_id": icon_id, "callback_data": cb_data, "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def otp_groups_list_keyboard():
    kb = [[{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5260730055880876557", "callback_data": "edit_otp_link", "style": "primary"}]]
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5258362837411045098", "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

_CONSOLE_SERVICE_PROVIDER_SETTINGS = {
    "stex": ("StexSMS", "stex_services", "stex_control"),
    "voltx": ("Voltx", "voltx_services", "voltx_control"),
    "zenex": ("Zenex", "zenex_services", "zenex_control"),
    "yehub": ("YEHUB", "yehub_services", "yehub_control"),
}

def _console_service_norm(value):
    """Normalize service labels for case/spacing-safe toggle matching."""
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())

def console_forward_service_enabled(provider, *service_names):
    """Return whether a service may be sent to console forward groups.

    Missing entries default to True so existing installations keep their
    current behaviour. Only services explicitly switched OFF are blocked.
    """
    provider_settings = bot_settings.get("console_forward_services", {}).get(provider, {})
    if not provider_settings:
        return True
    aliases = {_console_service_norm(name) for name in service_names if name}
    for saved_name, enabled in provider_settings.items():
        if _console_service_norm(saved_name) in aliases:
            return bool(enabled)
    return True

def console_forward_services_keyboard(provider):
    """Build the per-service ON/OFF controls for one console provider."""
    info = _CONSOLE_SERVICE_PROVIDER_SETTINGS.get(provider)
    if not info:
        return {"inline_keyboard": []}
    provider_name, services_key, back_callback = info
    services = sorted(bot_settings.get(services_key, {}).keys(), key=lambda s: str(s).lower())
    provider_settings = bot_settings.setdefault("console_forward_services", {}).setdefault(provider, {})
    kb = []
    for service in services:
        enabled = console_forward_service_enabled(provider, service)
        provider_settings.setdefault(str(service), True)
        safe_service = quote(str(service), safe="")
        kb.append([{
            "text": f"{'🟢 ON' if enabled else '🔴 OFF'}  {service}",
            "callback_data": f"console_svc_toggle_{provider}_{safe_service}",
            "style": "success" if enabled else "danger",
        }])
    if not services:
        kb.append([{"text": "No services configured yet", "callback_data": "ignore", "style": "primary"}])
    kb.append([{"text": "🔄 Refresh", "callback_data": f"console_services_{provider}", "style": "primary"}])
    kb.append([{"text": "◀ Back", "callback_data": back_callback, "style": "danger"}])
    return {"inline_keyboard": kb}

def stex_control_keyboard():
    auto_status = "ON" if bot_settings.get("stex_auto", False) else "OFF"
    auto_emoji = "5462919317832082236" if auto_status == "ON" else "5258226313285607065"
    fwd_status = "ON" if bot_settings.get("stex_console_forward", False) else "OFF"
    fwd_emoji = "5462919317832082236" if fwd_status == "ON" else "5258226313285607065"
    return {"inline_keyboard": [
        [{"text": "Add StexSMS Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_stex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_stex_keys", "style": "danger"}],
        [{"text": "Manage StexSMS Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_stex_srv", "style": "success"}],
        [{"text": "🎛 Console OTP Services", "callback_data": "console_services_stex", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_stex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "stex_search_country", "style": "primary"}],
        [{"text": f"Console Fwd: {fwd_status}", "icon_custom_emoji_id": fwd_emoji, "callback_data": "toggle_stex_console_fwd", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def voltx_control_keyboard():
    auto_status = "ON" if bot_settings.get("voltx_auto", False) else "OFF"
    auto_emoji = "5462919317832082236" if auto_status == "ON" else "5258226313285607065"
    fwd_status = "ON" if bot_settings.get("voltx_console_forward", False) else "OFF"
    fwd_emoji = "5462919317832082236" if fwd_status == "ON" else "5258226313285607065"
    return {"inline_keyboard": [
        [{"text": "Add Voltx Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_voltx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_voltx_keys", "style": "danger"}],
        [{"text": "Manage Voltx Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_voltx_srv", "style": "success"}],
        [{"text": "🎛 Console OTP Services", "callback_data": "console_services_voltx", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_voltx_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "voltx_search_country", "style": "primary"}],
        [{"text": f"Console Fwd: {fwd_status}", "icon_custom_emoji_id": fwd_emoji, "callback_data": "toggle_voltx_console_fwd", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def zenex_control_keyboard():
    auto_status = "ON" if bot_settings.get("zenex_auto", False) else "OFF"
    auto_emoji = "5462919317832082236" if auto_status == "ON" else "5258226313285607065"
    fwd_status = "ON" if bot_settings.get("zenex_console_forward", False) else "OFF"
    fwd_emoji = "5462919317832082236" if fwd_status == "ON" else "5258226313285607065"
    return {"inline_keyboard": [
        [{"text": "Add Zenex Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_zenex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_zenex_keys", "style": "danger"}],
        [{"text": "Manage Zenex Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_zenex_srv", "style": "success"}],
        [{"text": "🎛 Console OTP Services", "callback_data": "console_services_zenex", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_zenex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "zenex_search_country", "style": "primary"}],
        [{"text": f"Console Fwd: {fwd_status}", "icon_custom_emoji_id": fwd_emoji, "callback_data": "toggle_zenex_console_fwd", "style": "primary"}],
        [{"text": f"Random OTP: {'ON' if bot_settings.get('zenex_random_otp', False) else 'OFF'}", "icon_custom_emoji_id": "5226513232549664618", "callback_data": "toggle_zenex_random_otp", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def yehub_control_keyboard():
    auto_status = "ON" if bot_settings.get("yehub_auto", False) else "OFF"
    auto_emoji = "5462919317832082236" if bot_settings.get("yehub_auto", False) else "5258226313285607065"
    fwd_status = "ON" if bot_settings.get("yehub_console_forward", False) else "OFF"
    fwd_emoji = "5462919317832082236" if bot_settings.get("yehub_console_forward", False) else "5258226313285607065"
    return {"inline_keyboard": [
        [{"text": "Add YEHUB Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_yehub_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_yehub_keys", "style": "danger"}],
        [{"text": "Manage YEHUB Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_yehub_srv", "style": "success"}],
        [{"text": "🎛 Console OTP Services", "callback_data": "console_services_yehub", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_yehub_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "yehub_search_country", "style": "primary"}],
        [{"text": f"Console Fwd: {fwd_status}", "icon_custom_emoji_id": fwd_emoji, "callback_data": "toggle_yehub_console_fwd", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def nexusx_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add NEXUS2.0 Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_nexusx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_nexusx_keys", "style": "danger"}],
        [{"text": "Manage NEXUS2.0 Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_nexusx_srv", "style": "success"}],
        [{"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "nexusx_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def numpanel_control_keyboard():
    pub_fwd = bot_settings.get("numpanel_public_forward", False)
    pub_btn_text = "🟢 Public OTP Fwd: ON" if pub_fwd else "🔴 Public OTP Fwd: OFF"
    return {"inline_keyboard": [
        [{"text": "Add NumPanel Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_numpanel_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_numpanel_keys", "style": "danger"}],
        [{"text": "📱 My Numbers (Manual)", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "nmp_my_numbers", "style": "primary"}],
        [{"text": "🔄 Fetch Services from API", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "nmp_fetch_services", "style": "success"}],
        [{"text": "Manage NumPanel Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_numpanel_srv", "style": "success"}],
        [{"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "numpanel_search_country", "style": "primary"}],
        [{"text": pub_btn_text, "icon_custom_emoji_id": "5463386283856373524", "callback_data": "nmp_toggle_pub_fwd", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def fastx_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add FASTXOTP Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_fastx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_fastx_keys", "style": "danger"}],
        [{"text": "Manage FASTXOTP Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_fastx_srv", "style": "success"}],
        [{"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "fastx_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def nexaotp_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Nexa OTP Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_nexaotp_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_nexaotp_keys", "style": "danger"}],
        [{"text": "Manage Nexa OTP Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_nexaotp_srv", "style": "success"}],
        [{"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "nexaotp_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def xeron_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add MINO SMS Key", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_xeron_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5258130763148172425", "callback_data": "view_xeron_keys", "style": "danger"}],
        [{"text": "Manage MINO SMS Services", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "manage_xeron_srv", "style": "success"}],
        [{"text": "Search Country", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "xeron_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


# ═══════════════════════════════════════════════════════════════
# 🌟 PART 1 — API PANELS MENU (all 11 panel key-management buttons)
# ═══════════════════════════════════════════════════════════════

def api_panels_menu_keyboard():
    """One unified menu showing all API panel key-management buttons (PART 1)."""
    return {"inline_keyboard": [
        [{"text": "🟡 StexSMS Keys",   "callback_data": "stex_control",    "style": "success"},
         {"text": "🔵 Voltx Keys",     "callback_data": "voltx_control",   "style": "primary"}],
        [{"text": "🟢 Zenex Keys",     "callback_data": "zenex_control",   "style": "success"},
         {"text": "🟣 YeHub Keys",     "callback_data": "yehub_control",   "style": "primary"}],
        [{"text": "🔴 NexusX Keys",    "callback_data": "nexusx_control",  "style": "danger"},
         {"text": "🟤 NumPanel Keys",  "callback_data": "numpanel_control","style": "primary"}],
        [{"text": "🟠 FastX Keys",     "callback_data": "fastx_control",   "style": "success"},
         {"text": "⚫ NexaOTP Keys",   "callback_data": "nexaotp_control", "style": "primary"}],
        [{"text": "🔶 MINO SMS Keys",  "callback_data": "xeron_control", "style": "success"},
         {"text": "🔷 IPA SMS Keys",   "callback_data": "ipasms_control",  "style": "primary"}],
        [{"text": "◀ Back",           "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


def specific_fw_group_keyboard(idx):
    group = bot_settings["fw_groups"][idx]
    kb = []
    for b_idx, btn in enumerate(group.get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])
    
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    layout = group.get("buttons_layout", "single")
    layout_lbl = "📏 Layout: One Per Row" if layout == "single" else "📐 Layout: Side-by-Side (2 per row)"
    kb.append([{"text": layout_lbl, "callback_data": f"toggle_fwbtn_layout_{idx}", "style": "primary"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}

def dxa_control_keyboard():
    w_status = "ON" if bot_settings["withdraw_on"] else "OFF"
    sup_status = "ON" if bot_settings.get("support_link") else "OFF"
    grp_status = "ON" if bot_settings.get("w_group") else "OFF"
    money_emoji_default = '\U0001f4b8'
    return {"inline_keyboard": [
        [{"text": f"WITHDRAW: {w_status}", "icon_custom_emoji_id": "5460978422111021593", "callback_data": "dxa_toggle_w", "style": "primary"}],
        [{"text": f"MIN WITHDRAW: {bot_settings['min_withdraw']}", "icon_custom_emoji_id": "5429184896637607413", "callback_data": "dxa_min_w", "style": "success"},
         {"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5212965153351416198", "callback_data": "dxa_otp_r", "style": "primary"}],
        [{"text": f"REFER REWARD: {bot_settings['refer_reward']}", "icon_custom_emoji_id": "5229085643082056010", "callback_data": "dxa_ref_r", "style": "success"},
         {"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5231265076991769644", "callback_data": "dxa_cool", "style": "primary"}],
        [{"text": f"MONEY EMOJI: {bot_settings.get('money_emoji_char', money_emoji_default)}", "icon_custom_emoji_id": "5460978422111021593", "callback_data": "dxa_money_emoji", "style": "success"},
         {"text": f"BLOCKQUOTE: {'ON' if bot_settings.get('use_blockquote_in_group', True) else 'OFF'}", "icon_custom_emoji_id": "5258362837411045098", "callback_data": "dxa_toggle_blockquote", "style": "primary"}],
        [{"text": f"NUM/REQ: {bot_settings['num_req']}", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "dxa_num_req", "style": "success"},
         {"text": f"NUM/SHARE: {bot_settings['num_share']}", "icon_custom_emoji_id": "5226513232549664618", "callback_data": "dxa_num_share", "style": "primary"}],
        [{"text": f"SUPPORT LINK: {sup_status}", "icon_custom_emoji_id": "5258513401784573443", "callback_data": "dxa_sup_link", "style": "success"},
         {"text": "W. METHODS", "icon_custom_emoji_id": "5460978422111021593", "callback_data": "manage_w_methods", "style": "primary"}],
        [{"text": f"W. GROUP: {grp_status}", "icon_custom_emoji_id": "5260730055880876557", "callback_data": "dxa_w_group", "style": "success"},
         {"text": f"LABEL: {bot_settings.get('dxa_label', 'Dragon')}", "icon_custom_emoji_id": "5258508428212445001", "callback_data": "dxa_rename_label", "style": "primary"}],
        [{"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


# ==========================================
# Merged from allfixbot: extra admin feature keyboards/helpers
# ==========================================
FAKE_FIRST_NAMES = ["Rahim", "Karim", "Sumon", "Rakib", "Tanvir", "Sabbir", "Fahim", "Nayeem", "Arif", "Rasel",
                     "Jannat", "Nusrat", "Farhana", "Mim", "Sadia", "Tania", "Priya", "Anika", "Ruma", "Shila"]
FAKE_LAST_NAMES = ["Ahmed", "Islam", "Hossain", "Rahman", "Khan", "Chowdhury", "Akter", "Uddin", "Miah", "Sarkar"]

def generate_fake_name():
    return f"{random.choice(FAKE_FIRST_NAMES)} {random.choice(FAKE_LAST_NAMES)}"

def subscription_keyboard():
    kb = []
    sub_req = bot_settings.get("subscription_required", False)
    req_lbl = "🔐 Subscription: REQUIRED" if sub_req else "🔓 Subscription: FREE (OFF)"
    req_style = "danger" if sub_req else "success"
    kb.append([{"text": req_lbl, "icon_custom_emoji_id": "5460978422111021593", "callback_data": "sub_toggle_required", "style": req_style}])
    plans = bot_settings.get("subscription_plans", [])
    kb.append([{"text": "━━━ Plans ━━━", "callback_data": "ignore", "style": "primary"}])
    for idx, p in enumerate(plans):
        status = "🟢" if p.get("active", True) else "🔴"
        kb.append([{"text": f"{status} {p.get('name')} — {p.get('price')} / {p.get('days')}d", "icon_custom_emoji_id": "5460978422111021593", "callback_data": f"sub_tog_{idx}", "style": "primary"},
                   {"text": "🗑", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"sub_del_{idx}", "style": "danger"}])
    kb.append([{"text": "➕ Add Plan", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "sub_add", "style": "success"}])
    kb.append([{"text": "━━━ Payment Methods ━━━", "callback_data": "ignore", "style": "primary"}])
    methods = bot_settings.get("sub_payment_methods", [])
    for idx, m in enumerate(methods):
        kb.append([{"text": f"💳 {m.get('name','Method')} ({m.get('type','')})", "callback_data": f"sub_view_method_{idx}", "style": "primary"},
                   {"text": "🗑", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"sub_del_method_{idx}", "style": "danger"}])
    kb.append([{"text": "➕ Add Payment Method", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "sub_add_method", "style": "success"}])
    pending = bot_settings.get("pending_subs", [])
    if pending:
        kb.append([{"text": f"📋 Pending Approvals ({len(pending)})", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "sub_view_pending", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}


# ==========================================
# 💳 SUBSCRIPTION HELPER FUNCTIONS
# ==========================================

def is_user_subscribed(user_id):
    """Returns True if subscription is not required OR user has valid active subscription."""
    if not bot_settings.get("subscription_required", False):
        return True
    if user_id in bot_settings.get("admins", [OWNER_ID]):
        return True
    uid = str(user_id)
    subs = bot_settings.get("user_subscriptions", {})
    expiry = subs.get(uid, 0)
    if expiry and time.time() < float(expiry):
        return True
    return False

def subscription_prompt_keyboard():
    """Keyboard shown to non-subscribed users."""
    plans = [p for p in bot_settings.get("subscription_plans", []) if p.get("active", True)]
    kb = []
    for idx, p in enumerate(plans):
        kb.append([{"text": f"💳 {p.get('name')} — {p.get('price')} / {p.get('days')} days", "icon_custom_emoji_id": "5460978422111021593", "callback_data": f"buy_sub_{idx}", "style": "success"}])
    kb.append([bs_button(
        "btn_close", "❌ Close", callback_data="close_msg",
        default_emoji="5258226313285607065", default_style="danger"
    )])
    return {"inline_keyboard": kb}

def check_and_prompt_subscription(chat_id, msg_id=None):
    """Check subscription. If not subscribed, show prompt and return False. Returns True if user can proceed."""
    if is_user_subscribed(chat_id):
        return True
    plans = [p for p in bot_settings.get("subscription_plans", []) if p.get("active", True)]
    if not plans:
        return True  # No active plans configured — let user through
    text = render_body_text("🔐 <b>Subscription Required!</b>\n\n💎 To use this bot, you need an active subscription.\n\nChoose a plan below to get started:")
    kb = subscription_prompt_keyboard()
    if msg_id:
        try:
            edit_message(chat_id, msg_id, text, reply_markup=kb)
        except:
            send_message(chat_id, text, reply_markup=kb)
    else:
        send_message(chat_id, text, reply_markup=kb)
    return False

def maintenance_keyboard():
    status = "🟢 ON" if bot_settings.get("maintenance_mode") else "🔴 OFF"
    return {"inline_keyboard": [
        [{"text": f"Maintenance Mode: {status}", "icon_custom_emoji_id": "5462935376714802451", "callback_data": "maint_toggle", "style": "danger"}],
        [{"text": "Set Maintenance Message", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "maint_set_msg", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def currency_keyboard():
    cur = bot_settings.get("currency_symbol", "TK")
    return {"inline_keyboard": [
        [{"text": f"TK{' ✅' if cur == 'TK' else ''}", "icon_custom_emoji_id": "5212965153351416198", "callback_data": "cur_set_TK", "style": "primary"},
         {"text": f"BDT{' ✅' if cur == 'BDT' else ''}", "icon_custom_emoji_id": "5212965153351416198", "callback_data": "cur_set_BDT", "style": "primary"}],
        [{"text": f"USD{' ✅' if cur == 'USD' else ''}", "icon_custom_emoji_id": "5212965153351416198", "callback_data": "cur_set_USD", "style": "primary"},
         {"text": "Custom", "icon_custom_emoji_id": "5258331647358540449", "callback_data": "cur_custom", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def auto_backup_thread():
    """Periodic backup + comprehensive bot analytics report sent as TXT to admins."""
    import datetime as _bkdt
    _backup_cycle = 0
    _BACKUP_SLEEP = 300  # 5 min per cycle

    while True:
        try:
            save_db()
            _backup_cycle += 1

            # ─── Determine report interval in cycles ───────────────────
            _interval_h = max(1, int(bot_settings.get("report_interval_hours", 4)))
            _cycles_per_report = max(1, int(_interval_h * 3600 / _BACKUP_SLEEP))

            if _backup_cycle % _cycles_per_report == 0 and bot_settings.get("daily_report_on", True):
                try:
                    _now = _bkdt.datetime.now()
                    _now_str = _now.strftime("%Y-%m-%d %H:%M:%S")
                    _total_stock = sum(len(b["numbers"]) for b in number_batches.values())
                    _on_panels = [p for p in bot_settings.get("panels", []) if p.get("status") == "ON"]
                    _off_panels = [p for p in bot_settings.get("panels", []) if p.get("status") != "ON"]

                    # ── Error Log Section ──────────────────────────────
                    _err_section = "\n".join(f"  {e}" for e in admin_error_log[-20:]) or "  (no errors recorded)"

                    # ── Active Users Section ───────────────────────────
                    _usr_lines = []
                    for _uid, _sd in user_active_sessions.items():
                        _nums = ", ".join(str(n) for n in _sd.get("nums", []))
                        _usr_lines.append(f"  UserID={_uid} | Numbers: {_nums}")
                    _usr_section = "\n".join(_usr_lines) or "  (no active sessions)"

                    # ── Panel OTP Counts ───────────────────────────────
                    _otp_counts = bot_settings.get("panel_otp_counts", {})
                    _otp_lines = [f"  {pname}: {cnt} OTPs" for pname, cnt in _otp_counts.items()] or ["  (no OTP data)"]
                    _otp_section = "\n".join(_otp_lines)

                    # ── Panel Status ───────────────────────────────────
                    _panel_lines = []
                    for _p in bot_settings.get("panels", []):
                        _status = _p.get("status", "OFF")
                        _last_otp = bot_settings.get("panel_last_otp_time", {}).get(_p.get("name",""), 0)
                        if _last_otp:
                            import time as _t
                            _mins_ago = int((_t.time() - _last_otp) / 60)
                            _last_str = f"{_mins_ago}min ago"
                        else:
                            _last_str = "never"
                        _login_st = _p.get("login_status", "")
                        _panel_lines.append(f"  [{_status}] {_p.get('name','?')} | Last OTP: {_last_str} | {_login_st}")
                    _panel_section = "\n".join(_panel_lines) or "  (no panels configured)"

                    # ── Pending Withdrawals ────────────────────────────
                    _wd_lines = []
                    for _wid, _wd in pending_withdrawals.items():
                        _wd_lines.append(f"  ID={_wid[:8]}.. | User={_wd.get('user_id')} | {_wd.get('amount')} via {_wd.get('method')} | {_wd.get('number')}")
                    _wd_section = "\n".join(_wd_lines) or "  (none pending)"

                    # ── Assigned Numbers per Provider ──────────────────
                    _assign_lines = [
                        f"  StexSMS: {len(stex_assigned_numbers)} | Voltx: {len(voltx_assigned_numbers)} | Zenex: {len(zenex_assigned_numbers)}",
                        f"  YeHub: {len(yehub_assigned_numbers)} | NexusX: {len(nexusx_assigned_numbers)} | NumPanel: {len(numpanel_assigned_numbers)}",
                        f"  FastX: {len(fastx_assigned_numbers)} | NexaOTP: {len(nexaotp_assigned_numbers)} | MINO SMS: {len(xeron_assigned_numbers)}",

                    ]
                    _assign_section = "\n".join(_assign_lines)

                    # ── Build Full Report ──────────────────────────────
                    _report_txt = (
                        f"╔══════════════════════════════════════════╗\n"
                        f"  Sakil OTP & Verify Zone v2 — COMPREHENSIVE BOT REPORT\n"
                        f"  Generated : {_now_str}\n"
                        f"  Interval  : Every {_interval_h}h\n"
                        f"╚══════════════════════════════════════════╝\n"
                        f"\n━━━ STOCK & TRAFFIC ━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        f"  Total Stock Available : {_total_stock}\n"
                        f"  Numbers Used (session): {len(used_numbers_list)}\n"
                        f"  Session Assigned      : {total_assigned_stats}\n"
                        f"  Session Uploaded      : {total_uploaded_stats}\n"
                        f"  Active User Sessions  : {len(user_active_sessions)}\n"
                        f"  Total Known Users     : {len(all_known_users)}\n"
                        f"  Instant Owner Map     : {len(number_to_owner_map)} entries\n"
                        f"\n━━━ PANELS ({len(_on_panels)} ON / {len(_off_panels)} OFF) ━━━━━━━━━━━━━\n"
                        f"{_panel_section}\n"
                        f"\n━━━ OTP COUNTS PER PANEL ━━━━━━━━━━━━━━━━━━━━\n"
                        f"{_otp_section}\n"
                        f"\n━━━ ASSIGNED NUMBERS (ACTIVE SESSIONS) ━━━━━━\n"
                        f"{_assign_section}\n"
                        f"\n━━━ ACTIVE USER SESSIONS ━━━━━━━━━━━━━━━━━━━━\n"
                        f"{_usr_section}\n"
                        f"\n━━━ PENDING WITHDRAWALS ({len(pending_withdrawals)}) ━━━━━━━━━━━━━\n"
                        f"{_wd_section}\n"
                        f"\n━━━ RECENT ERROR LOG (last 20) ━━━━━━━━━━━━━━\n"
                        f"{_err_section}\n"
                        f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        f"  Sakil OTP & Verify Zone v2 | Auto Report\n"
                    )

                    _fname = f"DragonOTP_Report_{_now.strftime('%Y%m%d_%H%M')}.txt"
                    for _adm in bot_settings.get("admins", [OWNER_ID]):
                        try: send_document(_adm, _fname, _report_txt.encode("utf-8"))
                        except: pass
                except Exception as _bke:
                    log_admin_error("auto_backup_thread_report", _bke)
        except Exception:
            pass
        time.sleep(_BACKUP_SLEEP)


def w_methods_keyboard():
    kb = []
    for idx, m in enumerate(bot_settings["w_methods"]):
        kb.append([{"text": f"Delete: {m}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_wm_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Method", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_wm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "dxa_control", "style": "primary"}])
    return {"inline_keyboard": kb}

def typed_panels_list_keyboard(p_type):
    kb = []
    for idx, p in enumerate(bot_settings["panels"]):
        if p.get("type", "API Panel") != p_type: continue
        action_text = f"Turn OFF {p['name']}" if p['status'] == 'ON' else f"Turn ON {p['name']}"
        action_icon = "5318840353510408444" if p['status'] == 'ON' else "5462906239656666557"
        icon_id = "5258216851472654189" 
        kb.append([
            {"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"},
            {"text": f"{p['name']}", "icon_custom_emoji_id": icon_id, "callback_data": f"conf_pnl_{idx}", "style": "primary"}
        ])
    add_cb = "add_api_panel" if p_type == "API Panel" else "add_cpt_panel"
    kb.append([{"text": "Add New Provider", "icon_custom_emoji_id": "5429450987041463356", "callback_data": add_cb, "style": "success"}])
    kb.append([{"text": "Delete Provider", "icon_custom_emoji_id": "5462935376714802451", "callback_data": f"list_del_{'api' if p_type=='API Panel' else 'cpt'}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "primary"}])
    return {"inline_keyboard": kb}

def panel_config_keyboard(idx):
    p = bot_settings["panels"][idx]
    
    kb = []
    action_text = "Turn OFF" if p['status'] == 'ON' else "Turn ON"
    action_icon = "5318840353510408444" if p['status'] == 'ON' else "5462906239656666557"
    kb.append([{"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"}])
    
    if p["type"] == "Web Login Panel":
        # 🌟 NEW: Web Login Panel configuration fields
        kb.append([{"text": "🔗 Set Login URL", "callback_data": f"set_p_wloginurl_{idx}", "style": "primary"}])
        kb.append([{"text": "📧 Set Email/Username", "callback_data": f"set_p_wemail_{idx}", "style": "primary"}])
        kb.append([{"text": "🔑 Set Password", "callback_data": f"set_p_wpass_{idx}", "style": "primary"}])
        kb.append([{"text": "🌐 Set SMS Page URL (optional)", "callback_data": f"set_p_wsms_{idx}", "style": "primary"}])
    elif p["type"] != "Auto Captcha Panel":
        rec_count_text = "All (Unlimited)" if p.get('records', 0) == 0 else str(p.get('records'))
        kb.append([{"text": "Set API URL", "icon_custom_emoji_id": "5260730055880876557", "callback_data": f"set_p_api_{idx}", "style": "primary"}])
        kb.append([{"text": "Set Token", "icon_custom_emoji_id": "5258476306152038031", "callback_data": f"set_p_tok_{idx}", "style": "primary"}])
        kb.append([{"text": "🌐 Full API (URL+Token)", "icon_custom_emoji_id": "5260730055880876557", "callback_data": f"set_p_fapi_{idx}", "style": "primary"}])
        kb.append([{"text": f"Set Records Count: {rec_count_text}", "icon_custom_emoji_id": "5258331647358540449", "callback_data": f"set_p_rec_{idx}", "style": "primary"}])
        
    kb.append([{"text": "Test Connection", "icon_custom_emoji_id": "5462919317832082236", "callback_data": f"test_p_conn_{idx}", "style": "success"}])
        
    back_data = "manage_api_panels" if p.get("type", "API Panel") == "API Panel" else ("manage_web_panels" if p.get("type") == "Web Login Panel" else "manage_cpt_panels")
    kb.append([{"text": "Back to Providers", "icon_custom_emoji_id": "5267490665117275176", "callback_data": back_data, "style": "danger"}])
    return {"inline_keyboard": kb}

def build_traffic_ui():
    global recent_traffic
    current_time = time.time()
    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
    
    stats = {}
    for t in recent_traffic:
        srv = t.get("service", "Unknown")
        iso = t.get("iso", "XX")
        flag = t.get("flag", "🌍")
        
        if srv not in stats:
            stats[srv] = {}
        if iso not in stats[srv]:
            stats[srv][iso] = {"count": 0, "flag": flag}
        stats[srv][iso]["count"] += 1
        
    txt = "╔═════════════════╗\n║  📈 <b>NETWORK TRAFFIC</b>\n╚═════════════════╝\n\n"
    
    kb = []
    if not stats:
        txt += "<i>No recent traffic found in the last hour...</i>\n"
    else:
        srv_totals = []
        for srv, countries in stats.items():
            total = sum(c["count"] for c in countries.values())
            srv_totals.append((srv, total, countries))
        
        srv_totals.sort(key=lambda x: x[1], reverse=True)
        
        for srv, total, countries in srv_totals:
            app_full_name, prem_app_html = get_service_info_html(srv)
            txt += f"[ {prem_app_html} <b>{app_full_name}</b> ]\n│\n"
            
            c_list = sorted(countries.items(), key=lambda x: x[1]["count"], reverse=True)
            c_list = c_list[:7] 
            
            for i, (iso, c_data) in enumerate(c_list):
                prem_flag_html = get_flag_info_html(iso)
                count = c_data["count"]
                
                c_name = iso
                for code, fdata in bot_settings.get("premium_flags", {}).items():
                    if fdata.get("iso") == iso:
                        c_name = fdata.get("name", iso)
                        break
                        
                txt += f"├ {prem_flag_html} <b>{c_name} ({iso})</b>\n"
                txt += f"│ ╰ Success: {count}\n"
                if i < len(c_list) - 1:
                    txt += "│\n"
            txt += "\n"
        
        # 🌟 FIX: [:3] লিমিট তুলে দেওয়া হলো, এখন যতো সার্ভিস থাকবে সবগুলোর বাটন নিচে শো করবে!
        for srv, _, _ in srv_totals: 
            safe_srv = srv[:20] 
            # বাটনে সুন্দরভাবে ফুল নাম দেখানোর জন্য
            app_full_name, _ = get_service_info_html(safe_srv, safe_srv)
            kb.append([{"text": f"Explore {app_full_name} Range", "icon_custom_emoji_id": "5463200135678796607", "callback_data": f"exp_rng_{safe_srv}", "style": "success"}])
            
    txt = render_body_text(txt)
    kb.append([{"text": "Refresh", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "refresh_traffic", "style": "primary"}])
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
    
    return txt, {"inline_keyboard": kb}

# ==========================================
# Message Handler
# ==========================================
def send_get_number_menu(chat_id):
    """Open the same service picker used by the main GET NUMBER button."""
    local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
    stex_srvs = set(bot_settings.get("stex_services", {}).keys())
    voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
    zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
    yehub_srvs = set(bot_settings.get("yehub_services", {}).keys())
    nexusx_srvs = set(bot_settings.get("nexusx_services", {}).keys())
    numpanel_srvs = set(bot_settings.get("numpanel_services", {}).keys())
    fastx_srvs = set(bot_settings.get("fastx_services", {}).keys())
    nexaotp_srvs = set(bot_settings.get("nexaotp_services", {}).keys())
    xeron_srvs = set(bot_settings.get("xeron_services", {}).keys())
    all_services = (
        local_srvs | stex_srvs | voltx_srvs | zenex_srvs | yehub_srvs |
        nexusx_srvs | numpanel_srvs | fastx_srvs | nexaotp_srvs | xeron_srvs
    )

    if not all_services:
        send_message(chat_id, render_body_text(f"{PEM['no']} No numbers or services available!"))
        return

    c_msg = bot_settings["custom_messages"].get("get_number", {})
    txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))
    kb = build_service_keyboard(all_services, c_msg)
    kb.append([{
        "text": "Close",
        "icon_custom_emoji_id": "5258226313285607065",
        "callback_data": "close_msg",
        "style": "danger",
    }])
    send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

def handle_message(msg):
    global total_uploaded_stats, total_assigned_stats
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"].get("type", "private")
    
    if chat_type != "private":
        return
        
    text = msg.get("text", "")
    register_user_local(chat_id) # 🌟 Save User locally for Free Broadcasts!

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text("🚫 <b>You are banned from using this bot!</b>\nIf you think this is a mistake, please contact support."))
        return

    if bot_settings.get("maintenance_mode") and chat_id not in bot_settings.get("admins", [OWNER_ID]):
        send_message(chat_id, render_body_text(f"🛠 {bot_settings.get('maintenance_message', 'Bot is currently under maintenance. Please try again later.')}"))
        return

    # Admin backup restore flow is handled before force-join/subscription
    # checks, so an uploaded backup cannot be swallowed by a user state.
    if (
        chat_id in bot_settings.get("admins", [OWNER_ID])
        and user_states.get(chat_id) == "wait_for_backup_restore"
    ):
        if "document" in msg:
            restore_bot_backup(chat_id, msg["document"])
            return
        if text.strip().lower() in ("/cancel", "cancel"):
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            send_message(
                chat_id,
                render_body_text(f"{PEM['ok']} Backup restore cancelled."),
                reply_markup=admin_panel_keyboard(),
            )
            return
        send_message(chat_id, render_body_text("Please send the backup <code>.json</code> file, or use /cancel."))
        return
    
    # --- REFERRAL FIX: Save inviter BEFORE Force Join ---
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            inviter = int(parts[1])
            if inviter != chat_id:
                if db:
                    doc = db.collection('users').document(str(chat_id)).get()
                    if not doc.exists:
                        get_user(chat_id)
                        db.collection('users').document(str(chat_id)).update({"referred_by": inviter, "ref_paid": False})
                        
    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return

    if text.strip().lower() in ("/otp_templates", "/otptemplates", "/templates"):
        if is_admin(chat_id):
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            open_otp_template_manager(chat_id)
        else:
            send_message(chat_id, render_body_text("🚫 Admin only."))
        return

    # 🌟 Subscription gate in handle_message — skip for admins and subscription flows
    if chat_id not in bot_settings.get("admins", [OWNER_ID]):
        _cur_state = user_states.get(chat_id, "")
        _sub_states = {"wait_sub_screenshot", "wait_sub_method_address", "wait_sub_method_name",
                       "wait_sub_method_type", "wait_sub_name", "wait_sub_price", "wait_sub_days"}
        if _cur_state not in _sub_states and not text.startswith("/start"):
            if not check_and_prompt_subscription(chat_id):
                return

    _all_custom = set(bot_settings.get("menu_btn_names", {}).values())
    _all_tr = {t for ld in TRANSLATIONS.values() for k,t in ld.items() if k in ("get_number","search_number","traffic","two_fa","refer","withdrawal","support")}
    # Include btn_studio custom names so state clears when user presses a renamed button
    _bs_dict = bot_settings.get("btn_studio", {})
    _all_bs = {_bs_dict[bk]["name"] for bk in _MENU_OLD_TO_BS.values() if _bs_dict.get(bk, {}).get("name")}
    # 🌟 FIX: include "MY PROFILE" and any custom profile name so state clears on press
    _profile_custom = bot_settings.get("menu_btn_names", {}).get("profile", "")
    _profile_bs = _bs_dict.get("menu_profile", {}).get("name", "")
    _profile_names = {"MY PROFILE"}
    if _profile_custom: _profile_names.add(_profile_custom)
    if _profile_bs: _profile_names.add(_profile_bs)
    MAIN_MENU_CMDS = ["GET NUMBER","Search Number","TRAFFIC","Refer","WITHDRAWAL","SUPPORT","Admin Panel","2FA ONLINE"] + list(_all_custom) + list(_all_tr) + list(_profile_names) + list(_all_bs)
    
    is_main_cmd = False
    if text in MAIN_MENU_CMDS or text.startswith("/start"):
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        is_main_cmd = True
    text = normalize_menu_text(text, chat_id)
    
    # 🌟 Subscription Screenshot Handler — user sends photo as payment proof
    if chat_id in user_states and user_states[chat_id] == "wait_sub_screenshot" and msg.get("photo") and not is_main_cmd:
        photos = msg["photo"]
        file_id = photos[-1]["file_id"]  # largest photo
        plan_data = temp_data.get(chat_id, {}).get("selected_plan", {})
        method_data = temp_data.get(chat_id, {}).get("selected_method", {})
        first_name = msg.get("from", {}).get("first_name", "User")
        last_name  = msg.get("from", {}).get("last_name", "")
        username   = msg.get("from", {}).get("username", "")
        full_name  = f"{first_name} {last_name}".strip()
        uname_str  = f"@{username}" if username else full_name
        import uuid as _uuid_sub
        req_id = str(_uuid_sub.uuid4())[:12]   # Stable UUID — immune to list reordering
        pending_entry = {
            "req_id":           req_id,
            "user_id":          chat_id,
            "user_name":        uname_str,
            "plan_name":        plan_data.get("name", "?"),
            "plan_price":       plan_data.get("price", "?"),
            "plan_days":        plan_data.get("days", 0),
            "payment_type":     method_data.get("type", "?"),
            "payment_address":  method_data.get("address", "?"),
            "screenshot_file_id": file_id,
            "timestamp":        time.time()
        }
        bot_settings.setdefault("pending_subs", []).append(pending_entry)
        save_db()
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data:   del temp_data[chat_id]
        # Notify user
        send_message(chat_id, render_body_text(
            "✅ <b>Screenshot received!</b>\n\n"
            "Your payment is under review. You'll be notified once an admin approves your subscription.\n\n"
            "⏳ Please wait for approval."
        ))
        # Forward screenshot + info to all admins with stable req_id in callback buttons
        admin_caption = (
            f"💳 <b>New Subscription Request!</b>\n\n"
            f"👤 User: <b>{uname_str}</b> (<code>{chat_id}</code>)\n"
            f"📦 Plan: <b>{plan_data.get('name','?')}</b> — {plan_data.get('price','?')}\n"
            f"📅 Duration: <b>{plan_data.get('days','?')} days</b>\n"
            f"💳 Payment via: <b>{method_data.get('type','?')}</b>\n"
            f"📍 Address: <code>{method_data.get('address','?')}</code>\n\n"
            f"✅ Approve or ❌ Reject using the buttons below."
        )
        admin_kb = {"inline_keyboard": [
            [{"text": f"✅ Approve ({plan_data.get('days','?')}d)", "callback_data": f"approve_sub_{req_id}", "style": "success"},
             {"text": "❌ Reject", "callback_data": f"reject_sub_{req_id}", "style": "danger"}]
        ]}
        for adm in bot_settings.get("admins", [OWNER_ID]):
            try:
                send_photo(adm, file_id, caption=admin_caption, reply_markup=admin_kb)
            except: pass
        return

    if chat_id in user_states and not is_main_cmd:
        state = user_states[chat_id]
        
        # 🌟 Auto Captcha Panel Setup Flow 
        if state == "wait_for_cpanel_url" and text:
            temp_data[chat_id]["p_data"]["login_url"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_user"
            send_message(chat_id, render_body_text("2️⃣ <b>Username</b>\n➡️ Panel এর Username দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_user" and text:
            temp_data[chat_id]["p_data"]["username"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_pass"
            send_message(chat_id, render_body_text("3️⃣ <b>Password</b>\n➡️ Panel এর Password দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_pass" and text:
            temp_data[chat_id]["p_data"]["password"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_link"
            send_message(chat_id, render_body_text("4️⃣ <b>Message Link</b>\n➡️ যেখান থেকে SMS/OTP ডাটা (JSON) আসবে সেই Link দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_link" and text:
            temp_data[chat_id]["p_data"]["msg_link"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_name"
            send_message(chat_id, render_body_text("5️⃣ <b>Number Column Name</b>\n➡️ Data তে Number column এর নাম কী? (যেমন: number, phone):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_num_col_name" and text:
            temp_data[chat_id]["p_data"]["num_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_idx"
            send_message(chat_id, render_body_text("6️⃣ <b>Number Column Serial</b>\n➡️ Number Column এর Serial Number কত? (যেমন: 3, 5):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_num_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["num_col_idx"] = int(text)
                user_states[chat_id] = "wait_for_cpanel_msg_col_name"
                send_message(chat_id, render_body_text("7️⃣ <b>Message Column Name</b>\n➡️ Message/OTP column এর নাম কী? (যেমন: message, sms):"), reply_markup=get_cancel_kb())
            else:
                 send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_col_name" and text:
            temp_data[chat_id]["p_data"]["msg_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_col_idx"
            send_message(chat_id, render_body_text("8️⃣ <b>Message Column Serial</b>\n➡️ Message Column এর Serial Number কত? (যেমন: 5, 7):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["msg_col_idx"] = int(text)
                temp_data[chat_id]["p_data"]["login_status"] = "⏳ Pending Auto-Login..."
                
                # Save the panel configuration
                bot_settings["panels"].append(temp_data[chat_id]["p_data"])
                save_db()
                
                send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Auto Captcha Panel Added Successfully!</b>\nবট এখন থেকে নিজেই ব্যাকগ্রাউন্ডে ক্যাপচা সলভ করে লগিন করে নিবে।"), reply_markup=main_menu(chat_id))
                
                msg_id = temp_data[chat_id]["msg_id"]
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_cpt_panels", "id": "internal"})
                
                del user_states[chat_id]
                del temp_data[chat_id]
            else:
                 send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return

        # --- User Management Flows ---
        elif state == "wait_for_um_bal_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc = db.collection('users').document(str(target_uid)).get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_bal = doc.to_dict().get('balance', 0.0)
                temp_data[chat_id]["target_uid"] = target_uid
                user_states[chat_id] = "wait_for_um_bal_amt"
                send_message(chat_id, render_body_text(f"✅ User found!\n💰 Current Balance: {current_bal} {get_currency_sym()}\n\n📝 Send the amount to ADD (e.g. 50) or REMOVE (e.g. -50):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_bal_amt" and text:
            try:
                amt = float(text.strip())
                target_uid = temp_data[chat_id]["target_uid"]
                update_balance(target_uid, amt)
                send_message(chat_id, render_body_text(f"{PEM['ok']} Balance updated successfully for {target_uid}!"), reply_markup=main_menu(chat_id))
                send_message(target_uid, render_body_text(f"🔔 Your balance has been adjusted by <b>{amt} {get_currency_sym()}</b> by an Admin."))
                del user_states[chat_id]
                del temp_data[chat_id]
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid amount! Please send a number."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_ban_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc_ref = db.collection('users').document(str(target_uid))
                doc = doc_ref.get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_status = doc.to_dict().get("banned", False)
                new_status = not current_status
                doc_ref.update({"banned": new_status})
                
                user_banned_cache[target_uid] = {'banned': new_status, 'time': time.time()}
                
                status_text = "BANNED 🚫" if new_status else "UNBANNED ✅"
                send_message(chat_id, render_body_text(f"✅ User {target_uid} has been {status_text}!"), reply_markup=main_menu(chat_id))
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_um_prof_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc = db.collection('users').document(str(target_uid)).get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                data = doc.to_dict()
                is_verified = True if data.get('total_otps', 0) > 0 else data.get('verified', False)
                prof_text = f"""➖➖➖➖➖➖➖➖
👤 <b>USER PROFILE</b>
➖➖➖➖➖➖➖➖
🆔 ID: <code>{target_uid}</code>
💰 Balance: {data.get('balance', 0.0)} {get_currency_sym()}
🤝 Total Refers: {data.get('total_refers', 0)}
🔐 Total OTPs: {data.get('total_otps', 0)}
✅ Verified: {is_verified}
🚫 Banned: {data.get('banned', False)}
➖➖➖➖➖➖➖➖"""
                kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
                send_message(chat_id, render_body_text(prof_text), reply_markup=kb)
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        # --- Menu Design Flow ---
        elif state == "wait_for_menu_text" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                formatted_html_text = extract_premium_html(msg)
                
                bot_settings["custom_messages"][menu_key]["text"] = formatted_html_text
                save_db()
                
                delete_message(chat_id, msg["message_id"])
                
                preview_text = render_body_text(formatted_html_text)
                success_text = f"{PEM['ok']} <b>Message Body Updated successfully!</b>\n\n🎨 <b>Editing: {menu_key.upper()}</b>\n\nPreview of current Text:\n{preview_text}"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(success_text), reply_markup=menu_edit_options_keyboard(menu_key))
            except Exception as e:
                send_message(chat_id, f"❌ Error saving text: {e}")
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return
            
        elif state == "wait_for_menu_btn" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                if "-" in text:
                    parts = text.split("-", 1)
                    btn_text = parts[0].strip()
                    btn_url = parts[1].strip()
                    
                    emoji_id = None
                    emoji_char = ""
                    for ent in msg.get("entities", []):
                        if ent.get("type") == "custom_emoji":
                            emoji_id = ent.get("custom_emoji_id")
                            offset = ent.get("offset", 0)
                            length = ent.get("length", 0)
                            b_text = text.encode('utf-16-le')
                            emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                            break
                            
                    if emoji_char:
                        btn_text = btn_text.replace(emoji_char, "").strip()
                        
                    btn_data = {"text": btn_text, "url": btn_url, "style": "primary"}
                    if emoji_id:
                        btn_data["icon_custom_emoji_id"] = emoji_id
                        
                    bot_settings["custom_messages"][menu_key]["buttons"].append(btn_data)
                    save_db()
                    delete_message(chat_id, msg["message_id"])
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['gear']} <b>Edit Inline Buttons: {menu_key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(menu_key))
                else:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Invalid format. Use <code>Button Text - https://link.com</code>"))
            except Exception as e:
                 pass
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_for_test_service" and text:
            temp_data[chat_id]["service"] = text.strip()
            user_states[chat_id] = "wait_for_test_number"
            send_message(chat_id, render_body_text("📝 Send the Number (e.g. +8801712345678):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_number" and text:
            temp_data[chat_id]["number"] = text.strip()
            user_states[chat_id] = "wait_for_test_otp"
            send_message(chat_id, render_body_text("📝 Send the OTP (e.g. 556677):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_otp" and text:
            temp_data[chat_id]["otp"] = text.strip()
            user_states[chat_id] = "wait_for_test_lang"
            send_message(chat_id, render_body_text("📝 Send the Language (e.g. EN, AR):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_lang" and text:
            lang = text.strip().upper()
            if not lang.startswith("#"):
                lang = "#" + lang
                
            srv = temp_data[chat_id]["service"]
            num = temp_data[chat_id]["number"]
            otp = temp_data[chat_id]["otp"]
            
            masked = mask_number(num)
            prem_flag_html = get_flag_info_html(num)
            char, iso = get_flag_and_code(num)
            app_full_name, prem_app_html = get_service_info_html(srv)
            
            msg_text = render_body_text(f"╔═══════════════╗\n║ {prem_app_html} {prem_flag_html} {masked} {lang}\n╚═══════════════╝")
            
            for fw in bot_settings["fw_groups"]:
                kb = [[{"text": f"{otp}", "icon_custom_emoji_id": "5258476306152038031", "copy_text": {"text": otp}, "style": "success"}]]
                for btn in fw.get("buttons", []):
                    b_obj = {"text": btn["text"], "url": btn["url"], "style": "primary"}
                    if "icon_custom_emoji_id" in btn: b_obj["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
                    kb.append([b_obj])
                send_message(fw["chat_id"], msg_text, reply_markup={"inline_keyboard": kb})
                
            send_message(chat_id, render_body_text(f"{PEM['ok']} Test message formatted and sent to all Forward Groups!"), reply_markup=main_menu(chat_id))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_emoji_extract":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode('utf-16-le')
                    emoji_text = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                    break
            
            if custom_emoji_id:
                temp_data[chat_id] = {"id": custom_emoji_id, "char": emoji_text}
                user_states[chat_id] = "wait_for_emoji_details"
                send_message(chat_id, render_body_text(f"{PEM['ok']} Emoji ID পাওয়া গেছে: <code>{custom_emoji_id}</code>\n\n📌 এখন এটি সেভ করার জন্য টাইপ এবং নাম লিখুন।\n\n<b>ফরমেট:</b>\n`FLAG | 880 | BD | Bangladesh`\nঅথবা\n`APP | WhatsApp`"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} কোনো Premium Emoji পাওয়া যায়নি! দয়া করে Custom Emoji সেন্ড করুন।"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid = temp_data[chat_id]["id"]
            char = temp_data[chat_id]["char"]
            
            if mode == "FLAG" and len(parts) == 4:
                code, iso, name = parts[1], parts[2], parts[3]
                bot_settings["premium_flags"][code] = {"char": char, "iso": iso.upper(), "name": name, "id": eid}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} Flag Emoji সেভ হয়েছে!\nCode: {code} | Name: {name}"), reply_markup=emoji_settings_keyboard())
            elif mode == "APP" and len(parts) == 2:
                name = parts[1]
                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name.title()}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} App Emoji সেভ হয়েছে!\nName: {name}"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} ফরম্যাট ভুল!\n\nসঠিক ফরম্যাট:\n`FLAG | 880 | BD | Bangladesh`\n`APP | WhatsApp`"))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            _fname = doc.get("file_name", "")
            if not any(_fname.endswith(ext) for ext in (".txt", ".csv", ".text")):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt or .csv file."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            content = requests.get(f"{FILE_URL}{file_path}").text
            
            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            count = 0
            
            if mode == "flags":
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            prefix_str = line[:json_match.start()].strip()
                            code_match = re.search(r'\((\d+)\)', prefix_str)
                            iso_match = re.search(r'\(([A-Za-z]+)\)', prefix_str)
                            
                            if code_match and iso_match and char and eid:
                                code = code_match.group(1)
                                iso = iso_match.group(1).upper()
                                name = prefix_str.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char, "").strip()
                                bot_settings["premium_flags"][code] = {"char": char, "iso": iso, "name": name, "id": eid}
                                count += 1
                        except: pass
            else:
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            name_part = line[:json_match.start()].strip()
                            name = name_part.replace(char, '').strip() if char else name_part
                            
                            if char and eid and name:
                                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name}
                                count += 1
                        except: pass
            
            save_db()
            send_message(chat_id, render_body_text(f"{PEM['ok']} Successfully loaded {count} Emojis!"), reply_markup=emoji_settings_keyboard())
            del user_states[chat_id]
            return

        elif state == "wait_for_broadcast":
            msg_id = msg["message_id"]
            send_message(chat_id, render_body_text(f"{PEM['ok']} Broadcast started..."))
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg_id)).start()
            del user_states[chat_id]
            return

        elif state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            _fn = doc.get("file_name", "")
            _allowed_exts = (".txt", ".csv", ".text", ".dat", ".tsv", ".log")
            if not any(_fn.lower().endswith(ext) for ext in _allowed_exts):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a text/CSV file (.txt, .csv, .dat etc.)"))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            file_content = requests.get(f"{FILE_URL}{file_path}").text
            # 🌟 Multi-format parser: extract phone numbers from any format (txt, csv, etc.)
            import re as _re
            _raw_lines = file_content.splitlines()
            _extracted_nums = []
            for _rl in _raw_lines:
                # CSV: try splitting by comma, semicolon, tab
                _parts = [p.strip() for p in _re.split(r'[,;\t|]', _rl)]
                for _p in _parts:
                    _digits_only = _re.sub(r'[^\d+]', '', _p)
                    if len(_digits_only) >= 7:  # valid phone number length
                        _extracted_nums.append(_digits_only if _digits_only else _p)
            _final_lines = _extracted_nums if _extracted_nums else _raw_lines
            temp_data[chat_id] = {"numbers": _final_lines, "filename": _fn}
            user_states[chat_id] = "wait_for_service"
            send_message(chat_id, render_body_text(f"{PEM['ok']} File received.\n\n📌 Enter the service name (e.g., WHATSAPP):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_service" and text:
            temp_data[chat_id]["service"] = text.upper()
            user_states[chat_id] = "wait_for_country"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Service set.\n\n🌍 Enter the country name (e.g., YEMEN):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_country" and text:
            country = text.upper()
            service = temp_data[chat_id]["service"]
            raw_numbers = temp_data[chat_id]["numbers"]
            
            clean_nums = []
            for num in raw_numbers:
                num = num.strip()
                if num:
                    if not num.startswith('+'): num = '+' + num
                    clean_nums.append(num)
            
            temp_data[chat_id]["country"] = country
            temp_data[chat_id]["clean_nums"] = clean_nums
            # 🌟 Ask reward for uploaded numbers' country
            user_states[chat_id] = "wait_for_upload_reward"
            existing_reward = get_country_reward(service, country)
            send_message(chat_id, render_body_text(f"💸 <b>Set Reward for {country} ({service})</b>\n\nGlobal default: <b>{bot_settings.get('otp_reward', 0.1)} {get_currency_sym()}</b>\nCurrent per-country: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or send 0 to keep current:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_upload_reward" and text:
            try: _ul_reward = float(text.strip())
            except: _ul_reward = 0.0
            _ul_service = temp_data[chat_id]["service"]
            _ul_country = temp_data[chat_id]["country"]
            _ul_clean_nums = temp_data[chat_id]["clean_nums"]
            if _ul_reward > 0:
                set_country_reward(_ul_service, _ul_country, _ul_reward)
            # 🌟 IMPROVEMENT: Ask which panel these numbers are linked to
            _uc_panels = [p for p in bot_settings.get("panels", []) if p.get("type") in ("Auto Captcha Panel", "Web Login Panel") and p.get("status") == "ON"]
            if _uc_panels:
                user_states[chat_id] = "wait_for_num_panel"
                _uckb = []
                for _uci, _ucp in enumerate(_uc_panels):
                    _uckb.append([{"text": f"📡 {_ucp['name']}", "callback_data": f"num_panel_sel_{_uci}", "style": "primary"}])
                _uckb.append([{"text": "❌ No Panel (manual stock)", "callback_data": "num_panel_sel_none", "style": "success"}])
                _uckb.append([{"text": "Cancel", "callback_data": "cancel_state", "style": "danger"}])
                send_message(chat_id, render_body_text(f"📡 <b>Which panel are these {len(_ul_clean_nums)} numbers from?</b>\n\nLink them so bot routes OTPs automatically:"), reply_markup={"inline_keyboard": _uckb})
                return

            # No captcha/web panels active — save batch directly
            country = _ul_country; service = _ul_service; clean_nums = _ul_clean_nums
            batch_id = str(uuid.uuid4())[:8]
            number_batches[batch_id] = {"filename": temp_data[chat_id]["filename"], "service": service, "country": country, "panel_idx": None, "numbers": [{"num": n, "shares": 0, "used_by": []} for n in clean_nums]}
            total_uploaded_stats += len(clean_nums)
            save_db()
            
            app_full_name, prem_app_html = get_service_info_html(service)
            prem_flag_html = get_flag_info_html(clean_nums[0]) if clean_nums else f"{PEM['world']} "
            
            _bc_tpl = bot_settings.get("num_broadcast_template", "➖➖➖➖➖➖➖➖\n《 NEW NUMBERS 》\n➖➖➖➖➖➖➖➖\n{flag} {country} {app} {service}\n➖➖➖➖➖➖➖➖\n📤 Total Added: <b>{count}</b>\n➖➖➖➖➖➖➖➖\nUse /start to get your numbers!")
            broadcast_txt = render_body_text(_bc_tpl.replace("{flag}", prem_flag_html).replace("{country}", country).replace("{app}", prem_app_html).replace("{service}", service).replace("{count}", str(len(clean_nums))))
            
            send_message(chat_id, render_body_text(f"{PEM['ok']} Numbers added to local stock! Starting broadcast..."))
            
            def simple_broadcast(txt):
                b_session = requests.Session()
                url = f"{BASE_URL}/sendMessage"
                for u_id in list(all_known_users):
                    try:
                        b_session.post(url, json={"chat_id": u_id, "text": txt, "parse_mode": "HTML", "disable_web_page_preview": True}, timeout=5)
                    except: pass
                    time.sleep(0.035)
            threading.Thread(target=simple_broadcast, args=(broadcast_txt,)).start()
            
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_nx_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_znx_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"znx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_yhb_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"yhb_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxs_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nxs_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_fxt_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"fxt_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxa_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nxa_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_xrn_set_rw" and text:
            try: _rw = float(text.strip())
            except: _rw = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if _rw > 0: set_country_reward(srv, cnt, _rw)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"xrn_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_money_emoji" and text:
            _em = text.strip()
            bot_settings["money_emoji_char"] = _em[:4] if _em else "💸"
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            send_message(chat_id, render_body_text(f"✅ Money emoji updated to: {bot_settings['money_emoji_char']}"))
            return

        elif state == "wait_money_emoji_id" and text:
            _emid = text.strip()
            if _emid.isdigit():
                bot_settings["money_emoji_id"] = _emid
                save_db()
                send_message(chat_id, render_body_text(f"✅ Money emoji ID updated!"))
            else:
                send_message(chat_id, render_body_text("❌ Invalid emoji ID (must be digits only)"))
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_for_report_time" and text:
            # ⏰ Set daily report time (HH:MM)
            _mid_r = temp_data.get(chat_id, {}).get("msg_id")
            _t_input = text.strip()
            import re as _re_r
            _tm = _re_r.match(r'^(\d{1,2}):(\d{2})$', _t_input)
            if _tm:
                _rh = int(_tm.group(1)); _rm = int(_tm.group(2))
                if 0 <= _rh <= 23 and 0 <= _rm <= 59:
                    bot_settings["daily_report_hour"] = _rh
                    bot_settings["daily_report_minute"] = _rm
                    save_db()
                    if chat_id in user_states: del user_states[chat_id]
                    if chat_id in temp_data: del temp_data[chat_id]
                    if _mid_r: edit_message(chat_id, _mid_r, render_body_text(f"✅ <b>Daily Report Time Set!</b>\n⏰ Reports will now be sent at <b>{_rh:02d}:{_rm:02d}</b> every day."), reply_markup={"inline_keyboard": [[{"text": "Back to Settings", "callback_data": "system_settings", "style": "primary"}]]})
                    else: send_message(chat_id, render_body_text(f"✅ Daily report time set to <b>{_rh:02d}:{_rm:02d}</b>"))
                    return
            if _mid_r: edit_message(chat_id, _mid_r, render_body_text("❌ Invalid format! Send as <code>HH:MM</code> (e.g. <code>09:30</code>):\n"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": "system_settings", "style": "danger"}]]})
            return

        elif state == "wait_for_report_interval" and text:
            # 📊 Set report interval in hours
            _mid_i = temp_data.get(chat_id, {}).get("msg_id")
            try:
                _hrs = int(text.strip())
                if 1 <= _hrs <= 24:
                    bot_settings["report_interval_hours"] = _hrs
                    save_db()
                    if chat_id in user_states: del user_states[chat_id]
                    if chat_id in temp_data: del temp_data[chat_id]
                    if _mid_i: edit_message(chat_id, _mid_i, render_body_text(f"✅ <b>Report Interval Set!</b>\n📊 Comprehensive reports will now be sent every <b>{_hrs} hour(s)</b>."), reply_markup={"inline_keyboard": [[{"text": "Back to Settings", "callback_data": "system_settings", "style": "primary"}]]})
                    else: send_message(chat_id, render_body_text(f"✅ Report interval set to every <b>{_hrs}h</b>"))
                    return
                raise ValueError()
            except:
                if _mid_i: edit_message(chat_id, _mid_i, render_body_text("❌ Enter a number between <b>1</b> and <b>24</b>:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": "system_settings", "style": "danger"}]]})
            return

        elif state == "wait_for_add_stex_key" and text:
            bot_settings["stex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ StexSMS API Key Added! Total Keys: {len(bot_settings.get('stex_keys', []))}"), reply_markup=stex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_voltx_key" and text:
            bot_settings["voltx_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Voltx API Key Added! Total Keys: {len(bot_settings.get('voltx_keys', []))}"), reply_markup=voltx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_sc" and text:
            code = text.strip().replace("+", "")
            if "search_countries" not in bot_settings: bot_settings["search_countries"] = []
            bot_settings["search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            kb = []
            for idx, c in enumerate(bot_settings.get("search_countries", [])):
                kb.append([{"text": f"❌ Delete {c}", "callback_data": f"del_sc_{idx}", "style": "danger"}])
            kb.append([{"text": "➕ Add Country Code", "callback_data": "add_search_country", "style": "success"}])
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_vsc" and text:
            code = text.strip().replace("+", "")
            if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []
            bot_settings["voltx_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "voltx_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_nx_srv_name" and text:
            srv = text.strip().upper()
            if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
            if srv not in bot_settings["stex_services"]: bot_settings["stex_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_stex_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["stex_services"][srv]: bot_settings["stex_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_nx_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend new reward amount (e.g. 0.15) or 0 to keep global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_nx_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]
            cnt = temp_data[chat_id]["cnt"]
            if reward > 0:
                set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            
            if new_range not in bot_settings["stex_services"][srv][cnt]:
                bot_settings["stex_services"][srv][cnt].append(new_range)
                
                if "search_countries" not in bot_settings:
                    bot_settings["search_countries"] = []
                if new_range not in bot_settings["search_countries"]:
                    bot_settings["search_countries"].append(new_range)
                    
                save_db()
                
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_srv_name" and text:
            srv = text.strip().upper()
            if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
            if srv not in bot_settings["voltx_services"]: bot_settings["voltx_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_voltx_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["voltx_services"][srv]: bot_settings["voltx_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_vx_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend new reward amount (e.g. 0.15) or 0 to keep global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_vx_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]
            cnt = temp_data[chat_id]["cnt"]
            if reward > 0:
                set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            
            if new_range not in bot_settings["voltx_services"][srv][cnt]:
                bot_settings["voltx_services"][srv][cnt].append(new_range)
                
                if "voltx_search_countries" not in bot_settings:
                    bot_settings["voltx_search_countries"] = []
                if new_range not in bot_settings["voltx_search_countries"]:
                    bot_settings["voltx_search_countries"].append(new_range)
                    
                save_db()
                
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_zenex_key" and text:
            bot_settings["zenex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Zenex API Key Added! Total Keys: {len(bot_settings.get('zenex_keys', []))}"), reply_markup=zenex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_yehub_key" and text:
            bot_settings["yehub_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ YEHUB API Key Added! Total Keys: {len(bot_settings.get('yehub_keys', []))}"), reply_markup=yehub_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_nexusx_key" and text:
            bot_settings["nexusx_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ NEXUS2.0 API Key Added! Total Keys: {len(bot_settings.get('nexusx_keys', []))}"), reply_markup=nexusx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_numpanel_key" and text:
            bot_settings["numpanel_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ NumPanel API Key Added! Total Keys: {len(bot_settings.get('numpanel_keys', []))}"), reply_markup=numpanel_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fastx_key" and text:
            bot_settings["fastx_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ FASTXOTP API Key Added! Total Keys: {len(bot_settings.get('fastx_keys', []))}"), reply_markup=fastx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_nexaotp_key" and text:
            bot_settings["nexaotp_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Nexa OTP API Key Added! Total Keys: {len(bot_settings.get('nexaotp_keys', []))}"), reply_markup=nexaotp_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_xeron_key" and text:
            bot_settings["xeron_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ MINO SMS API Key Added! Total Keys: {len(bot_settings.get('xeron_keys', []))}"), reply_markup=xeron_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return


        elif state == "wait_for_add_sv_key" and text:
            key_val = text.strip()
            keys = bot_settings.setdefault("sv_keys", [])
            if key_val and key_val not in keys:
                keys.append(key_val)
                save_db()
            mid = (temp_data.get(chat_id) or {}).get("msg_id")
            delete_message(chat_id, msg["message_id"])
            txt = render_body_text(f"✅ SMS Valley Key Added! Total: <b>{len(keys)}</b>")
            kb = {"inline_keyboard": [[{"text": "◄ Back", "callback_data": "sv_control", "style": "primary"}]]}
            if mid:
                try:
                    edit_message(chat_id, mid, txt, reply_markup=kb)
                except Exception:
                    send_message(chat_id, txt, reply_markup=kb)
            else:
                send_message(chat_id, txt, reply_markup=kb)
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None); return

        elif state == "wait_for_add_sh_key" and text:
            key_val = text.strip()
            keys = bot_settings.setdefault("sh_keys", [])
            if key_val and key_val not in keys:
                keys.append(key_val)
                save_db()
            mid = (temp_data.get(chat_id) or {}).get("msg_id")
            delete_message(chat_id, msg["message_id"])
            txt = render_body_text(f"✅ SMS Hadi Token Added! Total: <b>{len(keys)}</b>")
            kb = {"inline_keyboard": [[{"text": "◄ Back", "callback_data": "sh_control", "style": "primary"}]]}
            if mid:
                try:
                    edit_message(chat_id, mid, txt, reply_markup=kb)
                except Exception:
                    send_message(chat_id, txt, reply_markup=kb)
            else:
                send_message(chat_id, txt, reply_markup=kb)
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None); return

        elif state == "wait_for_add_yhbsc" and text:
            code = text.strip().replace("+", "")
            if "yehub_search_countries" not in bot_settings: bot_settings["yehub_search_countries"] = []
            bot_settings["yehub_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "yehub_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_nxssc" and text:
            code = text.strip().replace("+", "")
            if "nexusx_search_countries" not in bot_settings: bot_settings["nexusx_search_countries"] = []
            bot_settings["nexusx_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "nexusx_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_nmpsc" and text:
            code = text.strip().replace("+", "")
            if "numpanel_search_countries" not in bot_settings: bot_settings["numpanel_search_countries"] = []
            bot_settings["numpanel_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "numpanel_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fxtsc" and text:
            code = text.strip().replace("+", "")
            if "fastx_search_countries" not in bot_settings: bot_settings["fastx_search_countries"] = []
            bot_settings["fastx_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "fastx_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_nxasc" and text:
            code = text.strip().replace("+", "")
            if "nexaotp_search_countries" not in bot_settings: bot_settings["nexaotp_search_countries"] = []
            bot_settings["nexaotp_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "nexaotp_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_xrnsc" and text:
            code = text.strip().replace("+", "")
            if "xeron_search_countries" not in bot_settings: bot_settings["xeron_search_countries"] = []
            bot_settings["xeron_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "xeron_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_yhb_srv_name" and text:
            srv = text.strip().upper()
            if "yehub_services" not in bot_settings: bot_settings["yehub_services"] = {}
            if srv not in bot_settings["yehub_services"]: bot_settings["yehub_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_yehub_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_yhb_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["yehub_services"][srv]: bot_settings["yehub_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_yhb_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_yhb_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if reward > 0: set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"yhb_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_yhb_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["yehub_services"][srv][cnt]:
                bot_settings["yehub_services"][srv][cnt].append(new_range)
                if "yehub_search_countries" not in bot_settings: bot_settings["yehub_search_countries"] = []
                if new_range not in bot_settings["yehub_search_countries"]: bot_settings["yehub_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"yhb_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxs_srv_name" and text:
            srv = text.strip().upper()
            if "nexusx_services" not in bot_settings: bot_settings["nexusx_services"] = {}
            if srv not in bot_settings["nexusx_services"]: bot_settings["nexusx_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_nexusx_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxs_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["nexusx_services"][srv]: bot_settings["nexusx_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_nxs_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_nxs_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if reward > 0: set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nxs_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxs_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["nexusx_services"][srv][cnt]:
                bot_settings["nexusx_services"][srv][cnt].append(new_range)
                if "nexusx_search_countries" not in bot_settings: bot_settings["nexusx_search_countries"] = []
                if new_range not in bot_settings["nexusx_search_countries"]: bot_settings["nexusx_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nxs_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nmp_srv_name" and text:
            srv = text.strip().upper()
            if "numpanel_services" not in bot_settings: bot_settings["numpanel_services"] = {}
            if srv not in bot_settings["numpanel_services"]: bot_settings["numpanel_services"][srv] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_numpanel_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nmp_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if "numpanel_services" not in bot_settings: bot_settings["numpanel_services"] = {}
            if srv not in bot_settings["numpanel_services"]: bot_settings["numpanel_services"][srv] = []
            svc_entry = bot_settings["numpanel_services"][srv]
            # Support both old dict format and new list format
            if isinstance(svc_entry, dict):
                bot_settings["numpanel_services"][srv] = list(svc_entry.keys())
                svc_entry = bot_settings["numpanel_services"][srv]
            if cnt not in svc_entry: svc_entry.append(cnt)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nmp_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nmp_manual_num" and text:
            # Admin manually adds a number to be monitored for OTPs
            raw = text.strip().replace("+", "").replace(" ", "").replace("-", "")
            if "numpanel_manual_numbers" not in bot_settings: bot_settings["numpanel_manual_numbers"] = []
            if raw and raw not in bot_settings["numpanel_manual_numbers"]:
                bot_settings["numpanel_manual_numbers"].append(raw)
                numpanel_assigned_numbers[raw] = {"user": chat_id, "id": "", "manual": True}
                save_db()
                answer_text = f"✅ Number +{raw} added to monitoring!"
            else:
                answer_text = "⚠️ Already exists or invalid."
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(answer_text), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nmp_my_numbers", "style": "primary"}]]})
            del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_nmp_manual_num" and "document" in msg:
            # 🌟 NEW: File upload for bulk NumPanel manual number monitoring
            doc = msg["document"]
            _fn2 = doc.get("file_name", "")
            _allowed2 = (".txt", ".csv", ".text", ".dat", ".tsv", ".log")
            if not any(_fn2.lower().endswith(ext) for ext in _allowed2):
                send_message(chat_id, render_body_text(f"❌ Sirf .txt ya .csv file upload karo."))
                return
            _fi2 = requests.get(f"{BASE_URL}/getFile?file_id={doc['file_id']}").json()
            _fp2 = _fi2["result"]["file_path"]
            _fc2 = requests.get(f"{FILE_URL}{_fp2}").text
            if "numpanel_manual_numbers" not in bot_settings: bot_settings["numpanel_manual_numbers"] = []
            import re as _re2
            _added2, _skipped2 = 0, 0
            for _rl2 in _fc2.splitlines():
                for _p2 in _re2.split(r'[,;\t|]', _rl2):
                    _d2 = _re2.sub(r'[^\d]', '', _p2.strip())
                    if len(_d2) >= 7:
                        if _d2 not in bot_settings["numpanel_manual_numbers"]:
                            bot_settings["numpanel_manual_numbers"].append(_d2)
                            numpanel_assigned_numbers[_d2] = {"user": chat_id, "id": "", "manual": True}
                            _added2 += 1
                        else:
                            _skipped2 += 1
            save_db()
            delete_message(chat_id, msg["message_id"])
            _ans2 = f"✅ <b>{_added2}</b> numbers added! ({_skipped2} skipped as duplicates)"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(_ans2), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nmp_my_numbers", "style": "primary"}]]})
            del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_fxt_srv_name" and text:
            srv = text.strip().upper()
            if "fastx_services" not in bot_settings: bot_settings["fastx_services"] = {}
            if srv not in bot_settings["fastx_services"]: bot_settings["fastx_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_fastx_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_fxt_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["fastx_services"][srv]: bot_settings["fastx_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_fxt_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_fxt_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if reward > 0: set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"fxt_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_fxt_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["fastx_services"][srv][cnt]:
                bot_settings["fastx_services"][srv][cnt].append(new_range)
                if "fastx_search_countries" not in bot_settings: bot_settings["fastx_search_countries"] = []
                if new_range not in bot_settings["fastx_search_countries"]: bot_settings["fastx_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"fxt_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxa_srv_name" and text:
            srv = text.strip().upper()
            if "nexaotp_services" not in bot_settings: bot_settings["nexaotp_services"] = {}
            if srv not in bot_settings["nexaotp_services"]: bot_settings["nexaotp_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_nexaotp_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxa_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["nexaotp_services"][srv]: bot_settings["nexaotp_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_nxa_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_nxa_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if reward > 0: set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nxa_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nxa_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["nexaotp_services"][srv][cnt]:
                bot_settings["nexaotp_services"][srv][cnt].append(new_range)
                if "nexaotp_search_countries" not in bot_settings: bot_settings["nexaotp_search_countries"] = []
                if new_range not in bot_settings["nexaotp_search_countries"]: bot_settings["nexaotp_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nxa_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_xrn_srv_name" and text:
            srv = text.strip().upper()
            if "xeron_services" not in bot_settings: bot_settings["xeron_services"] = {}
            if srv not in bot_settings["xeron_services"]: bot_settings["xeron_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_xeron_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_xrn_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["xeron_services"][srv]: bot_settings["xeron_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_xrn_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_xrn_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if reward > 0: set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"xrn_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_xrn_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["xeron_services"][srv][cnt]:
                bot_settings["xeron_services"][srv][cnt].append(new_range)
                if "xeron_search_countries" not in bot_settings: bot_settings["xeron_search_countries"] = []
                if new_range not in bot_settings["xeron_search_countries"]: bot_settings["xeron_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"xrn_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_znxsc" and text:
            code = text.strip().replace("+", "")
            if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
            bot_settings["zenex_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "zenex_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_znx_srv_name" and text:
            srv = text.strip().upper()
            if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
            if srv not in bot_settings["zenex_services"]: bot_settings["zenex_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_zenex_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_znx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["zenex_services"][srv]: bot_settings["zenex_services"][srv][cnt] = []
            save_db()
            temp_data[chat_id]["cnt"] = cnt
            user_states[chat_id] = "wait_znx_cnt_reward"
            existing_reward = get_country_reward(srv, cnt)
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"💸 <b>Set Reward for {cnt}</b>\n\nCurrent: <b>{existing_reward} {get_currency_sym()}</b>\n\nSend reward amount (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_znx_cnt_reward" and text:
            try: reward = float(text.strip())
            except: reward = 0.0
            srv = temp_data[chat_id]["srv"]; cnt = temp_data[chat_id]["cnt"]
            if reward > 0: set_country_reward(srv, cnt, reward)
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"znx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_znx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["zenex_services"][srv][cnt]:
                bot_settings["zenex_services"][srv][cnt].append(new_range)
                if "zenex_search_countries" not in bot_settings:
                    bot_settings["zenex_search_countries"] = []
                if new_range not in bot_settings["zenex_search_countries"]:
                    bot_settings["zenex_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"znx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_wm" and text:
            bot_settings["w_methods"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fj" and text:
            bot_settings["fj_channels"].append(parse_chat_id(text))
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🔗 <b>FORCE JOIN SYSTEM</b>\nManage channels below:\n<i>(Note: For private links, use numeric IDs like -100...)</i>"), reply_markup=fj_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # ⚡ New: Save renamed FJ button label
        elif state == "wait_fj_rename" and text:
            new_label = text.strip()[:50]
            fj_ch = temp_data[chat_id].get("fj_ch", "")
            if "fj_channel_names" not in bot_settings: bot_settings["fj_channel_names"] = {}
            bot_settings["fj_channel_names"][fj_ch] = new_label
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"],
                render_body_text(f"✅ <b>Button renamed to:</b> {new_label}\n\nChannel: {fj_ch}"),
                reply_markup={"inline_keyboard": [[{"text": "Back to FJ Settings", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "primary"}]]})
            del user_states[chat_id]; del temp_data[chat_id]
            return

        # ⚡ New: Save edited FJ message text
        elif state == "wait_fj_edit_msg" and text:
            new_msg = text.strip()[:200]
            bot_settings["fj_msg_text"] = new_msg
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"],
                render_body_text(f"✅ <b>Force Join message updated!</b>\n\n<code>{new_msg}</code>"),
                reply_markup={"inline_keyboard": [[{"text": "Back to FJ Settings", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "primary"}]]})
            del user_states[chat_id]; del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_adm" and text:
            if text.isdigit():
                bot_settings["admins"].append(int(text))
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("👥 <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fw_id" and text:
            bot_settings["fw_groups"].append({"chat_id": text.strip(), "buttons": []})
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_fw_btn" and text:
            fw_idx = temp_data[chat_id]["fw_idx"]
            if "-" in text:
                parts = text.split("-", 1)
                btn_text = parts[0].strip()
                btn_url = parts[1].strip()
                
                emoji_id = None
                emoji_char = ""
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji":
                        emoji_id = ent.get("custom_emoji_id")
                        offset = ent.get("offset", 0)
                        length = ent.get("length", 0)
                        b_text = text.encode('utf-16-le')
                        emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                        break
                
                if emoji_char:
                    btn_text = btn_text.replace(emoji_char, "").strip()
                    
                btn_data = {"text": btn_text, "url": btn_url}
                if emoji_id:
                    btn_data["icon_custom_emoji_id"] = emoji_id
                    
                bot_settings["fw_groups"][fw_idx]["buttons"].append(btn_data)
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][fw_idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(fw_idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_wa_link_phone" and text:
            del user_states[chat_id]
            _wa_start_link(chat_id, text)
            return

        elif state == "wait_for_otp_link" and text:
            bot_settings["otp_link"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_panel_name" and text:
            p_name = text.strip()
            t_key = temp_data[chat_id].get("add_type", "api")
            msg_id = temp_data[chat_id]["msg_id"]
            delete_message(chat_id, msg["message_id"])
            
            if t_key == "web":
                # 🌟 NEW: Web Login Panel (email/password, no captcha)
                bot_settings["panels"].append({
                    "name": p_name, "type": "Web Login Panel", "status": "OFF",
                    "login_url": "", "email": "", "password": "", "sms_url": "",
                    "login_status": "❌ Not Configured"
                })
                new_idx = len(bot_settings["panels"]) - 1
                save_db()
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                edit_message(chat_id, msg_id, render_body_text(f"✅ Web Login Panel <b>{html.escape(p_name)}</b> created!\n\nNow set its Login URL, Email, and Password:"), reply_markup=panel_config_keyboard(new_idx))
                return
            elif t_key == "logc":
                user_states[chat_id] = "wait_for_cpanel_url"
                temp_data[chat_id] = {"msg_id": msg_id, "p_data": {
                    "name": p_name, "type": "Auto Captcha Panel", "status": "ON", "records": 0, "login_status": "⏳ Pending First Login"
                }}
                edit_message(chat_id, msg_id, render_body_text("1️⃣ <b>Login URL</b>\n➡️ Panel এর Login Link দিন:"), reply_markup=get_cancel_kb())
                return
            else:
                bot_settings["panels"].append({
                    "name": p_name, "type": "API Panel", "status": "OFF", "api_url": "", "token": "", "records": 0
                })
                save_db()
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_api_panels", "id": "internal"})
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                return

        elif state == "wait_for_p_wloginurl" and text:
            _ix3 = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][_ix3]["login_url"] = text.strip()
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Login URL saved!"), reply_markup=panel_config_keyboard(_ix3))
            del user_states[chat_id]; del temp_data[chat_id]; return

        elif state == "wait_for_p_wemail" and text:
            _ix3 = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][_ix3]["email"] = text.strip()
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Email saved!"), reply_markup=panel_config_keyboard(_ix3))
            del user_states[chat_id]; del temp_data[chat_id]; return

        elif state == "wait_for_p_wpass" and text:
            _ix3 = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][_ix3]["password"] = text.strip()
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Password saved!"), reply_markup=panel_config_keyboard(_ix3))
            del user_states[chat_id]; del temp_data[chat_id]; return

        elif state == "wait_for_p_wsms" and text:
            _ix3 = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][_ix3]["sms_url"] = text.strip() if text.strip().lower() != "auto" else ""
            save_db(); delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ SMS URL saved! (empty = auto-detect)"), reply_markup=panel_config_keyboard(_ix3))
            del user_states[chat_id]; del temp_data[chat_id]; return

        elif state == "wait_for_p_api" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_tok" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["token"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_fapi" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["full_api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_rec" and text:
            if text.isdigit():
                idx = temp_data[chat_id]["p_idx"]
                bot_settings["panels"][idx]["records"] = int(text)
                save_db()
                delete_message(chat_id, msg["message_id"])
                p = bot_settings["panels"][idx]
                
                ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number! Try again."), reply_markup=get_cancel_kb())
            del user_states[chat_id]

        elif state == "wait_sub_name" and text:
            temp_data[chat_id]["new_plan"]["name"] = text.strip()
            user_states[chat_id] = "wait_sub_price"
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("📝 Send the Plan Price:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}]]})
            return

        elif state == "wait_sub_price" and text:
            temp_data[chat_id]["new_plan"]["price"] = text.strip()
            user_states[chat_id] = "wait_sub_days"
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("📝 Send the Plan Duration (days):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}]]})
            return

        elif state == "wait_sub_days" and text:
            if text.strip().isdigit():
                plan = temp_data[chat_id]["new_plan"]
                plan["days"] = int(text.strip())
                plan["active"] = True
                bot_settings.setdefault("subscription_plans", []).append(plan)
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Plan '{plan['name']}' added!"), reply_markup=subscription_keyboard())
                del user_states[chat_id]
                del temp_data[chat_id]
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number of days!"), reply_markup=get_cancel_kb())
            return


        # ─── PART 4: Processing Message Template state handler ───────────
        elif state == "wait_proc_template" and text:
            mid_pt  = temp_data.get(chat_id, {}).get("msg_id")
            new_tpl = extract_premium_html(msg).strip()  # Preserves premium emoji as <tg-emoji> tags
            if new_tpl:
                # Validate HTML safety: try to parse and escape test
                try:
                    import html as _html_mod
                    # Quick safety check — just ensure it's safe-ish HTML (no script etc.)
                    _forbidden = ["<script", "</script", "javascript:", "<iframe", "</iframe"]
                    if any(f in new_tpl.lower() for f in _forbidden):
                        raise ValueError("Unsafe HTML content")
                    bot_settings["processing_msg_template"] = new_tpl
                    save_db()
                    user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                    delete_message(chat_id, msg["message_id"])
                    resp_pt = render_body_text(
                        f"✅ <b>Processing Template saved!</b>\n\n"
                        f"Preview:\n{new_tpl}"
                    )
                    try: edit_message(chat_id, mid_pt, resp_pt, reply_markup={"inline_keyboard": [
                        [{"text": "◀ Back to Button Studio", "callback_data": "btn_studio_main", "style": "primary"}]
                    ]})
                    except: send_message(chat_id, resp_pt)
                except Exception as _ptex:
                    resp_err = render_body_text(
                        f"❌ <b>Invalid template!</b>\n\n{html.escape(str(_ptex))}\n\nPlease try again:"
                    )
                    try: edit_message(chat_id, mid_pt, resp_err, reply_markup={"inline_keyboard": [
                        [{"text": "Cancel", "callback_data": "dxa_proc_template", "style": "danger"}]
                    ]})
                    except: send_message(chat_id, resp_err)
            return

        elif state == "wait_bs_name" and text:
            bkey2 = temp_data.get(chat_id, {}).get("bs_key", "")
            mid2  = temp_data.get(chat_id, {}).get("msg_id")
            nname = text.strip()[:25]
            if bkey2 and bkey2 in _BS_REGISTRY:
                bot_settings.setdefault("btn_studio", {}).setdefault(bkey2, {})["name"] = nname
                save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            resp2 = render_body_text(f"✅ <b>Button renamed to:</b> {html.escape(nname)}")
            try: edit_message(chat_id, mid2, resp2, reply_markup=btn_studio_main_keyboard())
            except: send_message(chat_id, resp2)

        elif state == "wait_bs_emoji":
            bkey2 = temp_data.get(chat_id, {}).get("bs_key", "")
            mid2  = temp_data.get(chat_id, {}).get("msg_id")
            neid  = None
            for ent in msg.get("entities", []):
                if ent.get("type") == "custom_emoji":
                    neid = str(ent.get("custom_emoji_id",""))
                    break
            if not neid:
                stripped = (text or "").strip()
                if stripped.isdigit() and len(stripped) > 10:
                    neid = stripped
            if neid and bkey2 and bkey2 in _BS_REGISTRY:
                bot_settings.setdefault("btn_studio", {}).setdefault(bkey2, {})["emoji"] = neid
                save_db()
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                resp2 = render_body_text(f"✅ <b>Emoji updated!</b> ID: <code>{neid}</code>")
                try: edit_message(chat_id, mid2, resp2, reply_markup=btn_studio_main_keyboard())
                except: send_message(chat_id, resp2)
            else:
                send_message(chat_id, render_body_text(
                    "❌ Emoji not detected.\nSend a Premium Emoji sticker or paste its numeric ID."
                ))

        elif state == "wait_bl_add" and text:
            lines2 = [l.strip().replace("+","") for l in text.strip().split("\n") if l.strip()]
            mid2   = temp_data.get(chat_id, {}).get("msg_id")
            bl2    = bot_settings.setdefault("number_blacklist", [])
            added2 = 0
            for num2 in lines2:
                if num2 not in bl2:
                    bl2.append(num2); added2 += 1
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            resp2 = render_body_text(f"✅ <b>{added2} number(s) added to blacklist!</b>")
            try: edit_message(chat_id, mid2, resp2, reply_markup=blacklist_keyboard())
            except: send_message(chat_id, resp2)


        elif state == "wait_maint_msg" and text:
            bot_settings["maintenance_message"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Maintenance message updated!"), reply_markup=maintenance_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_cur_custom" and text:
            bot_settings["currency_symbol"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Currency updated!"), reply_markup=currency_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_dxa_label" and text:
            bot_settings["dxa_label"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Panel renamed to '<b>{text.strip()}</b>'!"), reply_markup=dxa_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_checker_api_url" and text:
            val = text.strip()
            bot_settings["checker_api_url"] = "" if val == "-" else val
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Checker API URL updated!"), reply_markup=checker_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_checker_api_key" and text:
            val = text.strip()
            bot_settings["checker_api_key"] = "" if val == "-" else val
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("✅ Checker API Key updated!"), reply_markup=checker_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "set_dxa":
            msg_id = temp_data[chat_id]["msg_id"]
            key = temp_data[chat_id]["key"]
            try:
                if key in ["min_withdraw", "otp_reward", "refer_reward"]: bot_settings[key] = float(text)
                elif key in ["cooldown", "num_req", "num_share"]: bot_settings[key] = int(text)
                else: bot_settings[key] = text
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text(f"🐉 <b>{bot_settings.get('dxa_label','Dragon').upper()} CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())
            except:
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text(f"🐉 <b>{bot_settings.get('dxa_label','Dragon').upper()} CONTROL PANEL</b>\n\n❌ Invalid value!"), reply_markup=dxa_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_search" and text:
            query = text.strip().replace("+", "")
            # Normalize standard range placeholders: 224772XXX → 224772 (strip trailing X's only)
            _trailing_x_match = re.match(r'^(\d+)[Xx]{2,}$', query)
            if _trailing_x_match:
                query = _trailing_x_match.group(1)
            # Allow YEHUB range IDs (e.g. 880X01, 233X2) — stored in yehub_search_countries
            _is_yehub_rng_input = query in bot_settings.get("yehub_search_countries", [])
            if not _is_yehub_rng_input:
                if not query.isdigit() or len(query) < 3 or len(query) > 9:
                    send_message(chat_id, render_body_text("❌ Please enter a valid 3 to 9 digit number!"))
                    return
                
            wait_msg = send_message(chat_id, render_body_text(get_processing_msg()))
            wait_msg_id = wait_msg.get("result", {}).get("message_id")
            
            # 🌟 ১. প্রথমে Local থেকে নাম্বার খুঁজবে (যে কোনো দেশের জন্য)
            found_indices = []
            for b_id, b_data in number_batches.items():
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))
            
            fetched_nums = []
            if not found_indices:
                # 🌟 ২. যদি Local এ না পায়, তখন চেক করবে Voltx বা StexSMS থেকে আনা যাবে কি না
                stex_allowed = bot_settings.get("search_countries", [])
                voltx_allowed = bot_settings.get("voltx_search_countries", [])
                
                # ফিক্স: অ্যাডমিন প্যানেলে দেশ এড না থাকলে অটোমেটিক Block করে দেবে
                is_stex_allowed = any(query.startswith(c) for c in stex_allowed) if stex_allowed else False
                is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
                
                is_zenex_allowed_s = any(query.startswith(c) for c in bot_settings.get("zenex_search_countries", [])) if bot_settings.get("zenex_search_countries") else False
                is_yehub_allowed_s = any(query.startswith(c) for c in bot_settings.get("yehub_search_countries", [])) if bot_settings.get("yehub_search_countries") else False
                is_nexusx_allowed_s = any(query.startswith(c) for c in bot_settings.get("nexusx_search_countries", [])) if bot_settings.get("nexusx_search_countries") else False
                is_numpanel_allowed_s = any(query.startswith(c) for c in bot_settings.get("numpanel_search_countries", [])) if bot_settings.get("numpanel_search_countries") else False
                is_fastx_allowed_s = any(query.startswith(c) for c in bot_settings.get("fastx_search_countries", [])) if bot_settings.get("fastx_search_countries") else False
                is_nexaotp_allowed_s = any(query.startswith(c) for c in bot_settings.get("nexaotp_search_countries", [])) if bot_settings.get("nexaotp_search_countries") else False

                if not is_stex_allowed and not is_voltx_allowed and not is_zenex_allowed_s and not is_yehub_allowed_s and not is_nexusx_allowed_s and not is_numpanel_allowed_s and not is_fastx_allowed_s and not is_nexaotp_allowed_s:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ This country code is not allowed!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                    
                if wait_msg_id: edit_message(chat_id, wait_msg_id, render_body_text(get_processing_msg()))
                
                is_voltx_used = False
                is_zenex_used = False
                req_count = bot_settings.get("num_req", 1)

                # ⚡ ULTRA FAST: Parallel fetch from Voltx AND StexSMS simultaneously
                import concurrent.futures as _cf_fetch

                def _fetch_voltx_one(api_key):
                    try:
                        headers = {"mauthapi": api_key}
                        res = requests.post(f"{VOLTX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                        resp_data = res.json()
                        if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                            num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                            if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                            return ("voltx", num_str)
                    except: pass
                    return None

                def _fetch_stex_one(api_key):
                    try:
                        headers = {"mauthapi": api_key}
                        res = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                        data = res.json()
                        if data.get("meta", {}).get("code") == 200 and data.get("data"):
                            num_str = str(data["data"].get("no_plus_number", "")).replace("+", "")
                            if not num_str: num_str = str(data["data"].get("national_number", ""))
                            return ("stex", num_str)
                    except: pass
                    return None

                def _fetch_zenex_one(api_key):
                    try:
                        headers = {"mapikey": api_key}
                        payload = {"range": query, "is_national": False, "remove_plus": False}
                        res = requests.post(f"{ZENEX_BASE_URL}/v1/getnum", json=payload, headers=headers, timeout=10)
                        data = res.json()
                        if data.get("meta", {}).get("code") == 200 and data.get("data"):
                            num_str = str(data["data"].get("full_number", "")).replace("+", "")
                            if not num_str: num_str = str(data["data"].get("number", "")).replace("+", "")
                            if num_str:
                                return ("zenex", num_str)
                        print(f"[zenex_search] getnum no number: {str(data)[:200]}")
                    except Exception as _zse:
                        print(f"[zenex_search] getnum error: {_zse}")
                    return None

                # Build parallel tasks
                _fetch_tasks = []
                _all_fetch_keys = []
                if is_voltx_allowed:
                    for k in bot_settings.get("voltx_keys", []):
                        _fetch_tasks.append((_fetch_voltx_one, k))
                if is_stex_allowed:
                    for k in bot_settings.get("stex_keys", []):
                        _fetch_tasks.append((_fetch_stex_one, k))
                if is_zenex_allowed_s:
                    # Zenex gives one number per call -> one task per requested number, keys used round-robin
                    _znx_keys = bot_settings.get("zenex_keys", [])
                    for _zi in range(req_count if _znx_keys else 0):
                        _fetch_tasks.append((_fetch_zenex_one, _znx_keys[_zi % len(_znx_keys)]))

                if _fetch_tasks:
                    with _cf_fetch.ThreadPoolExecutor(max_workers=min(len(_fetch_tasks), 8)) as _pool:
                        _futs = [_pool.submit(fn, k) for fn, k in _fetch_tasks]
                        for _fut in _cf_fetch.as_completed(_futs, timeout=12):
                            if len(fetched_nums) >= req_count: break
                            try:
                                _r = _fut.result()
                                if _r and _r[1]:
                                    _src, _num = _r
                                    if _num not in fetched_nums:
                                        fetched_nums.append(_num)
                                        if _src == "voltx":
                                            voltx_assigned_numbers[_num] = chat_id
                                            is_voltx_used = True
                                        elif _src == "zenex":
                                            zenex_assigned_numbers[_num] = chat_id
                                            is_zenex_used = True
                                        else:
                                            stex_assigned_numbers[_num] = chat_id
                                        with _assign_lock: total_assigned_stats += 1
                            except: pass
                        
                if not fetched_nums:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Number out of stock!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                save_db()
            else:
                with _number_lock:  # 🔒 Full critical section: re-scan + assign under lock to prevent stale-index races
                    _fresh = []
                    for _bid, _bdata in number_batches.items():
                        for _i, _n in enumerate(_bdata["numbers"]):
                            if _n["num"].replace("+", "").startswith(query) and chat_id not in _n.get("used_by", []) and not _n.get("to_remove"):
                                _fresh.append((_bid, _i))
                    random.shuffle(_fresh)
                    for _bid, _i in _fresh:
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        _nums = number_batches.get(_bid, {}).get("numbers", [])
                        if _i >= len(_nums): continue  # list shrunk since scan
                        _n = _nums[_i]
                        if _n.get("to_remove") or chat_id in _n.get("used_by", []): continue
                        fetched_nums.append(_n["num"])
                        _n["shares"] += 1
                        _n["used_by"].append(chat_id)
                        with _assign_lock: total_assigned_stats += 1
                        if _n["shares"] >= bot_settings.get("num_share", 1):
                            _n["to_remove"] = True
                            used_numbers_list.append(_n["num"])
                    for _bid in number_batches:
                        number_batches[_bid]["numbers"] = [_n for _n in number_batches[_bid]["numbers"] if not _n.get("to_remove")]
                    save_db()

            if wait_msg_id: edit_message(chat_id, wait_msg_id, render_body_text("✅ Number Found!"))
            kb = []
            flags_db = bot_settings.get("premium_flags", {})
            for num in fetched_nums:
                _, iso = get_flag_and_code(num)
                display_num = f"+{num}" if not num.startswith("+") else num
                
                emoji_id = "5780471598922337683" # Default Flag
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data: emoji_id = flag_data["id"]
                        break
                # 🌟 FIX: Full colored button based on checker status
                if bot_settings.get("checker_enabled") and bot_settings.get("checker_visible") and bot_settings.get("checker_api_url"):
                    _chk = check_number_status(num)
                    _num_style = "success" if _chk == "usable" else ("primary" if _chk == "logged_in" else ("danger" if _chk == "banned" else "primary"))
                else:
                    _num_style = random.choice(["success", "primary", "danger"])
                kb.append([{"text": display_num, "icon_custom_emoji_id": emoji_id, "copy_text": {"text": display_num}, "style": _num_style}])
                
            is_voltx_used = is_voltx_used if 'is_voltx_used' in vars() else False  # safety guard
            is_zenex_used = is_zenex_used if 'is_zenex_used' in vars() else False
            vtx_ext = "_vtx" if is_voltx_used else ("_znx" if is_zenex_used else "")
            _life = bot_settings.get("num_life_minutes", 15)
            kb.insert(0, [{"text": f"⚡ Active {_life}min ▸ Awaiting OTP signal", "callback_data": "ignore", "style": "success"}])
            kb.append([{"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{vtx_ext}", "style": "danger"},
                       {"text": "OTP Group", "icon_custom_emoji_id": "5285087932107989972", "url": bot_settings["otp_link"], "style": "primary"}])
            
            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns: 
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
            
            kb.append([{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
            
            # ✅ F1: Populate instant owner map (search-number state path)
            for _fn_s in fetched_nums:
                number_to_owner_map[str(_fn_s).replace("+","").strip()] = chat_id
            if wait_msg_id:
                edit_message(chat_id, wait_msg_id, ".", reply_markup={"inline_keyboard": kb})
                user_active_sessions[chat_id] = {"msg_id": wait_msg_id, "nums": fetched_nums}
            else:
                msg_res = send_message(chat_id, ".", reply_markup={"inline_keyboard": kb})
                if msg_res and "result" in msg_res:
                    user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}
            return
            
        elif state == "wait_for_withdraw_amount" and text:
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            try:
                amount = float(text.strip())
                bal = temp_data[chat_id]["balance"]
                min_w = bot_settings['min_withdraw']
                
                if amount < min_w:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ Minimum withdrawal is {min_w} {get_currency_sym()}!\n💰 Balance: {bal} {get_currency_sym()}\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                if amount > bal:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ You don't have enough balance!\n💰 Balance: {bal} {get_currency_sym()}\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                    
                temp_data[chat_id]["amount"] = amount
                user_states[chat_id] = "wait_for_withdraw_number"
                if msg_id_to_edit:
                    edit_message(chat_id, msg_id_to_edit, render_body_text(f"✅ Amount: {amount} {get_currency_sym()}\n\n📱 Now send your <b>{temp_data[chat_id]['method']}</b> account number:"), reply_markup=get_cancel_kb())
            except ValueError:
                if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text("❌ Invalid amount!\n\n📝 Please send a valid number:"), reply_markup=get_cancel_kb())
            return
            

        elif state == "wait_for_bot_brand_footer":
            new_footer = text.strip()[:100] if text else ""
            bot_settings["bot_brand_footer"] = new_footer
            save_db()
            _mid = temp_data.get(chat_id, {}).get("msg_id")
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            _resp = render_body_text(f"✅ <b>Bot Footer Updated!</b>\n\n<code>{html.escape(new_footer) if new_footer else '(Disabled)'}</code>")
            if _mid:
                try: edit_message(chat_id, _mid, _resp, reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_bot_brand", "style": "primary"}]]})
                except: send_message(chat_id, _resp)
            else: send_message(chat_id, _resp)
            return

        elif state == "wait_for_otp_mask":
            # 🌟 Premium Emoji Support in Mask: reconstruct with <tg-emoji> HTML tags
            raw_mask = msg.get("text", "").strip()
            entities = msg.get("entities", [])
            new_mask = raw_mask
            if entities:
                result_parts = []
                last_offset = 0
                for ent in sorted(entities, key=lambda e: e.get("offset", 0)):
                    if ent.get("type") == "custom_emoji":
                        offset = ent.get("offset", 0)
                        length = ent.get("length", 1)
                        emoji_id = ent.get("custom_emoji_id", "")
                        emoji_char = raw_mask[offset:offset+length]
                        result_parts.append(raw_mask[last_offset:offset])
                        result_parts.append(f'<tg-emoji emoji-id="{emoji_id}">{emoji_char}</tg-emoji>')
                        last_offset = offset + length
                result_parts.append(raw_mask[last_offset:])
                reconstructed = "".join(result_parts)
                if "<tg-emoji" in reconstructed:
                    new_mask = reconstructed
            if not new_mask: send_message(chat_id, "❌ Mask cannot be empty!"); return
            bot_settings["otp_mask"] = new_mask
            save_db()
            mid = temp_data.get(chat_id, {}).get("msg_id")
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>OTP Mask changed!</b>\n\nNew Mask: {new_mask}\nPreview: +880{new_mask}XXX")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_grp_body":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "1")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            body = extract_premium_html(msg)
            if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["group_body"] = body
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Group Body updated!</b>\n\nPreview:\n{body[:200]}")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_prv_body":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "1")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            body = extract_premium_html(msg)
            if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["private_body"] = body
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Private Body updated!</b>\n\nPreview:\n{body[:200]}")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_btn_text":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "1")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_text = text.strip()
            if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["btn_text"] = new_text
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Button text updated!</b>\nNew: {new_text}")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_btn_emoji":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "1")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            eid = extract_emoji_id_from_msg(msg) or text.strip()
            if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["btn_emoji"] = eid
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Button emoji updated!</b>\nID: <code>{eid}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_number_link":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "16")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_link = text.strip()
            if "otp_templates" not in bot_settings:
                bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]:
                bot_settings["otp_templates"][tpl_key] = {}
            if new_link.lower() in {"default", "clear", "off"}:
                bot_settings["otp_templates"][tpl_key].pop("number_button_link", None)
                saved_label = "built-in Fresh Number → Get Number link"
            else:
                bot_settings["otp_templates"][tpl_key]["number_button_link"] = new_link
                saved_label = new_link
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Number button link updated!</b>\n<code>{saved_label}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_proxy_link":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "1")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_link = text.strip()
            if new_link.upper() == "DEFAULT":
                new_link = ""
            bot_settings.setdefault("otp_templates", {}).setdefault(tpl_key, {})
            bot_settings["otp_templates"][tpl_key]["proxy_button_link"] = new_link
            save_db()
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            resp = render_body_text(
                f"✅ <b>Proxy button link updated!</b>\n<code>{new_link or 'default bot link'}</code>"
            )
            _edit_or_send(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))

        elif state == "wait_for_tpl_proxy_text":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "1")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_text = text.strip() or "PROXY"
            bot_settings.setdefault("otp_templates", {}).setdefault(tpl_key, {})
            bot_settings["otp_templates"][tpl_key]["proxy_button_text"] = new_text
            gb = bot_settings["otp_templates"][tpl_key].get("group_buttons")
            if isinstance(gb, list):
                for b in gb:
                    if b.get("url_key") == "proxy":
                        b["text"] = new_text
            save_db()
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            resp = render_body_text(f"✅ <b>Proxy button name updated!</b>\n<code>{new_text}</code>")
            _edit_or_send(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))

        elif state == "wait_for_tpl_channel_link":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "16")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_link = text.strip()
            if "otp_templates" not in bot_settings:
                bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]:
                bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["channel_button_link"] = new_link
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Channel button link updated!</b>\n<code>{new_link}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_number_text":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "16")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_text = text.strip()[:80] if text else ""
            if not new_text:
                send_message(chat_id, "❌ Button name cannot be empty!")
                return
            if "otp_templates" not in bot_settings:
                bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]:
                bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["fresh_number_button_text"] = new_text
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Fresh Number button name updated!</b>\n<code>{html.escape(new_text)}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_channel_text":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "16")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_text = text.strip()[:80] if text else ""
            if not new_text:
                send_message(chat_id, "❌ Button name cannot be empty!")
                return
            if "otp_templates" not in bot_settings:
                bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]:
                bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["otp_group_button_text"] = new_text
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>OTP Group button name updated!</b>\n<code>{html.escape(new_text)}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_number_emoji":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "16")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            eid = extract_emoji_id_from_msg(msg) or text.strip()
            if not eid:
                send_message(chat_id, "❌ Could not detect emoji ID. Send a numeric ID or Premium Emoji.")
                return
            if "otp_templates" not in bot_settings:
                bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]:
                bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["fresh_number_button_emoji"] = eid
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Fresh Number emoji updated!</b>\nID: <code>{html.escape(str(eid))}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_tpl_channel_emoji":
            tpl_key = temp_data.get(chat_id, {}).get("tpl_key", "16")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            eid = extract_emoji_id_from_msg(msg) or text.strip()
            if not eid:
                send_message(chat_id, "❌ Could not detect emoji ID. Send a numeric ID or Premium Emoji.")
                return
            if "otp_templates" not in bot_settings:
                bot_settings["otp_templates"] = {}
            if tpl_key not in bot_settings["otp_templates"]:
                bot_settings["otp_templates"][tpl_key] = {}
            bot_settings["otp_templates"][tpl_key]["otp_group_button_emoji"] = eid
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>OTP Group emoji updated!</b>\nID: <code>{html.escape(str(eid))}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=otp_template_view_keyboard(tpl_key))
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_custom_tpl_name":
            name = text.strip()
            if not name: send_message(chat_id, "❌ Name cannot be empty!"); return
            mid = temp_data.get(chat_id, {}).get("msg_id")
            before = get_effective_otp_templates()
            existing = [int(k) for k in before.keys() if str(k).isdigit()]
            new_key = str(max(existing + [0]) + 1)
            if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
            bot_settings["otp_templates"][new_key] = {
                "name": name,
                "group_body": "{app} {flag} {masked_num} {lang}\n\n🔑 <b>OTP:</b> <code>{otp}</code>",
                "private_body": "{app} {flag} {number} {lang}",
                "btn_emoji": "5258476306152038031", "btn_text": "🔑 Copy OTP: {otp}", "use_mask": True, "show_full_msg_btn": False
            }
            if not before:
                bot_settings["otp_group_template"] = new_key
                bot_settings["otp_private_template"] = new_key
            save_db()
            user_states[chat_id] = "wait_for_tpl_grp_body"
            temp_data[chat_id] = {"msg_id": mid, "tpl_key": new_key}
            resp = render_body_text(f"✅ Template <b>{name}</b> created (key {new_key})!\n\nStep 2/2: Send Group Body or skip:")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup={"inline_keyboard": [[{"text": "Skip (default)", "callback_data": f"otp_tpl_view_{new_key}", "style": "primary"}, {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_templates", "style": "danger"}]]})
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_btn_new_emoji":
            btn_key = temp_data.get(chat_id, {}).get("btn_key", "")
            mid = temp_data.get(chat_id, {}).get("msg_id")
            eid = extract_emoji_id_from_msg(msg) or text.strip()
            if not eid: send_message(chat_id, "❌ Could not detect emoji ID. Send numeric ID or premium emoji."); return
            if "button_emojis" not in bot_settings: bot_settings["button_emojis"] = {}
            bot_settings["button_emojis"][btn_key] = eid
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Button emoji updated!</b>\nButton: {btn_key.upper()}\nID: <code>{eid}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=btn_emojis_keyboard())
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        # 🌟 Full Message Button label edit
        elif state == "wait_full_msg_btn_text":
            raw_new = msg.get("text", "").strip()
            entities = msg.get("entities", [])
            new_label = raw_new
            if entities:
                parts = []
                last_off = 0
                for ent in sorted(entities, key=lambda e: e.get("offset", 0)):
                    if ent.get("type") == "custom_emoji":
                        off = ent.get("offset", 0)
                        ln  = ent.get("length", 1)
                        eid = ent.get("custom_emoji_id", "")
                        ec  = raw_new[off:off+ln]
                        parts.append(raw_new[last_off:off])
                        parts.append(f'<tg-emoji emoji-id="{eid}">{ec}</tg-emoji>')
                        last_off = off + ln
                parts.append(raw_new[last_off:])
                reconstructed = "".join(parts)
                if "<tg-emoji" in reconstructed:
                    new_label = reconstructed
            if not new_label: send_message(chat_id, "❌ Label cannot be empty!"); return
            bot_settings["full_msg_btn_text"] = new_label
            save_db()
            mid = temp_data.get(chat_id, {}).get("msg_id")
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Full Message Button label updated to:</b> {new_label}")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_full_msg_btn", "style": "primary"}]]})
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        # 🌟 Full Message Button emoji edit
        elif state == "wait_full_msg_btn_emoji":
            eid = extract_emoji_id_from_msg(msg) or text.strip()
            if not eid: send_message(chat_id, "❌ Could not detect emoji ID. Send a premium emoji or its numeric ID."); return
            bot_settings["full_msg_btn_emoji"] = eid
            save_db()
            mid = temp_data.get(chat_id, {}).get("msg_id")
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Full Message Button emoji updated!</b>\nNew Emoji ID: <code>{eid}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_full_msg_btn", "style": "primary"}]]})
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        # 🌟 Subscription payment method address entry
        elif state == "wait_sub_method_address" and text:
            address = text.strip()
            if not address: send_message(chat_id, "❌ Address cannot be empty!"); return
            new_method = temp_data.get(chat_id, {}).get("new_method", {})
            new_method["address"] = address
            mid = temp_data.get(chat_id, {}).get("msg_id")
            user_states[chat_id] = "wait_sub_method_name"
            temp_data[chat_id]["new_method"] = new_method
            if mid:
                try: edit_message(chat_id, mid, render_body_text("📝 Send a display name for this method (e.g. 'My UPI', 'Binance Pay'):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}]]})
                except: send_message(chat_id, render_body_text("📝 Send a display name for this method:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_sub_method_name" and text:
            name = text.strip()
            new_method = temp_data.get(chat_id, {}).get("new_method", {})
            new_method["name"] = name
            bot_settings.setdefault("sub_payment_methods", []).append(new_method)
            save_db()
            mid = temp_data.get(chat_id, {}).get("msg_id")
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Payment Method Added!</b>\n\nName: {name}\nType: {new_method.get('type','?')}\nAddress: <code>{new_method.get('address','?')}</code>")
            if mid:
                try: edit_message(chat_id, mid, resp, reply_markup=subscription_keyboard())
                except: send_message(chat_id, resp)
            else: send_message(chat_id, resp)

        elif state == "wait_for_btn_new_name":
            btn_key = canonical_menu_key(
                temp_data.get(chat_id, {}).get("btn_key", "")
            )
            mid = temp_data.get(chat_id, {}).get("msg_id")
            new_name = text.strip()[:20]
            if btn_key not in _MENU_DEFAULTS:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                send_message(chat_id, render_body_text("❌ Invalid menu button."))
                return
            if not new_name:
                send_message(chat_id, render_body_text("❌ Button name cannot be empty."))
                return
            if "menu_btn_names" not in bot_settings: bot_settings["menu_btn_names"] = {}
            bot_settings["menu_btn_names"][btn_key] = new_name
            save_db()
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            resp = render_body_text(f"✅ <b>Button renamed to: {new_name}</b>")
            try: edit_message(chat_id, mid, resp, reply_markup=menu_btn_names_keyboard())
            except: send_message(chat_id, resp)
            # Reply keyboards are only replaced when a new message is sent.
            # Refresh it now so the renamed button is visible immediately.
            send_message(
                chat_id,
                render_body_text("✅ Menu updated."),
                reply_markup=main_menu(chat_id),
            )


        elif state == "wait_private_otp_btn" and text:
            if text.strip().upper() == "CLEAR":
                bot_settings["private_otp_buttons"] = []; save_db()
                send_message(chat_id, render_body_text("✅ Private OTP buttons cleared."))
            elif "|" in text:
                p2=text.strip().split("|",1); bt=p2[0].strip(); tgt=p2[1].strip()
                nb={"text":bt,"url":tgt,"style":"primary"} if tgt.startswith("http") else {"text":bt,"callback_data":tgt,"style":"primary"}
                bot_settings.setdefault("private_otp_buttons",[]).append(nb); save_db()
                send_message(chat_id, render_body_text(f"✅ Button added: <b>{bt}</b>"))
            else: send_message(chat_id, render_body_text("❌ Format: <code>text|url_or_callback</code>"))
            user_states.pop(chat_id, None)
        elif state == "wait_waiting_text" and text:
            t=text.strip().upper()
            if t=="HIDE": bot_settings["num_waiting_hidden"]=True; save_db(); send_message(chat_id,render_body_text("✅ Waiting row hidden."))
            elif t=="SHOW": bot_settings["num_waiting_hidden"]=False; save_db(); send_message(chat_id,render_body_text("✅ Waiting row visible."))
            elif t=="RESET": bot_settings["num_waiting_text"]=""; bot_settings["num_waiting_hidden"]=False; save_db(); send_message(chat_id,render_body_text("✅ Waiting text reset."))
            else: bot_settings["num_waiting_text"]=text.strip(); save_db(); send_message(chat_id,render_body_text(f"✅ Waiting text: <code>{text.strip()}</code>"))
            user_states.pop(chat_id, None)
        elif state == "wait_for_2fa_key" and text:
            msg_id_to_edit = temp_data.get(chat_id, {}).get("msg_id")
            delete_message(chat_id, msg.get("message_id")) # ইউজারের মেসেজ ডিলিট

            if not msg_id_to_edit:
                send_message(chat_id, render_body_text("❌ Error: Message not found. Try again."))
                del user_states[chat_id]
                return

            try:
                secret = text.strip().replace(" ", "")
                totp = pyotp.TOTP(secret)
                code = totp.now()
                remaining_time = 30 - (int(time.time()) % 30)
                # ══════════════════════════════════════════════════
                # FIX: Save 2FA secret to Firestore so it persists after bot restart.
                # Before this fix, secret was RAM-only — lost every time bot restarted.
                # Now user's saved key is loaded automatically next time they open 2FA.
                # ══════════════════════════════════════════════════
                if db:
                    try:
                        db.collection('users').document(str(chat_id)).set(
                            {"totp_secret": secret}, merge=True)
                    except Exception: pass
                # Also cache in user_cache
                if chat_id in user_cache:
                    user_cache[chat_id]["totp_secret"] = secret
                success_txt = (
                    f"━━━━━━━━━━━━━━━\n"
                    f"《 🔐 <b>2FA CODE</b> 》\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"<i>✅ Secret key saved — won't ask again!</i>"
                )
                kb = [[{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5258476306152038031", "copy_text": {"text": code}, "style": "success"}],
                      [{"text": "Refresh", "icon_custom_emoji_id": "5258216851472654189", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                       {"text": "Change Key", "icon_custom_emoji_id": "5258185631355378853", "callback_data": "gen_2fa", "style": "danger"}],
                      [{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}]]
                
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
                del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            except Exception:
                error_txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━\n❌ <b>Invalid Secret Key! Try again.</b>\n━━━━━━━━━━━━━━━"
                cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
                edit_message(chat_id, msg_id_to_edit, render_body_text(error_txt), reply_markup=cancel_kb)
            return

        elif state == "wait_for_withdraw_number":
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            
            method = temp_data[chat_id]["method"]
            amount = temp_data[chat_id]["amount"]
            number = text
            req_id = f"W_{str(uuid.uuid4())[:6].upper()}"
            
            first_name = msg.get("from", {}).get("first_name", "User")
            last_name = msg.get("from", {}).get("last_name", "")
            full_name = f"{first_name} {last_name}".strip()
            
            update_balance(chat_id, -amount)
            pending_withdrawals[req_id] = {"user_id": chat_id, "amount": amount, "method": method, "number": number, "full_name": full_name}
            
            # Save to Firestore for History
            if db:
                try:
                    db.collection('withdrawals').document(req_id).set({
                        "user_id": str(chat_id),
                        "amount": amount,
                        "method": method,
                        "status": "pending",
                        "timestamp": firestore.SERVER_TIMESTAMP
                    })
                except: pass
                
            if bot_settings["w_group"]:
                admin_msg = f"🎙 <b>NEW WITHDRAWAL REQUEST</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={chat_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amount} {get_currency_sym()}\n🍏 <b>NUMBER:</b> <code>{number}</code>\n🏦 <b>METHOD:</b> {method}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"
                kb = {"inline_keyboard": [[{"text": "✅ APPROVE", "icon_custom_emoji_id": "5462919317832082236", "callback_data": f"wapp_{req_id}", "style": "success"}, {"text": "❌ REJECT", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"wrej_{req_id}", "style": "danger"}]]}
                # ── PART 5 FIX: Robust group notification with ID resolution ──
                _w_grp_raw = str(bot_settings["w_group"]).strip()
                _w_grp_id = _w_grp_raw
                # If stored value looks like a link (contains t.me/ or http), try to resolve it to a numeric ID
                if "t.me/" in _w_grp_raw or _w_grp_raw.startswith("http"):
                    # Extract @username or invite hash from link and use it as chat_id directly
                    _w_parts = _w_grp_raw.rstrip("/").split("/")
                    _w_slug = _w_parts[-1] if _w_parts else ""
                    if _w_slug and not _w_slug.startswith("+"): # + prefix = private invite hash (can't be used as id)
                        _w_grp_id = f"@{_w_slug}" if not _w_slug.startswith("@") else _w_slug
                    else:
                        log_admin_error("withdrawal_group_notify", "w_group is a private invite link — cannot resolve to chat ID. Set a public @username or numeric chat ID instead.")
                        _w_grp_id = None
                if _w_grp_id:
                    try:
                        _wg_res = send_message(_w_grp_id, render_body_text(admin_msg), reply_markup=kb)
                        if not (_wg_res or {}).get("ok"):
                            _wg_err = (_wg_res or {}).get("description", "Unknown error")
                            log_admin_error("withdrawal_group_notify", f"Failed to send to group '{_w_grp_id}': {_wg_err}. Make sure the bot is an admin in the group and the chat ID is numeric or a public @username.")
                    except Exception as _wg_ex:
                        log_admin_error("withdrawal_group_notify", _wg_ex)
            
            kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}]]}
            success_text = f"{PEM['ok']} Your withdrawal request has been submitted!\n\n🧾 <b>Req ID:</b> {req_id}\n💰 <b>Amount:</b> {amount} {get_currency_sym()}\n🏦 <b>Method:</b> {method}\n📱 <b>Number:</b> <code>{number}</code>"
            
            if msg_id_to_edit:
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_text), reply_markup=kb)
            else:
                send_message(chat_id, render_body_text(success_text), reply_markup=kb)
                
            del user_states[chat_id]
            del temp_data[chat_id]
            return

    # --- Regular Commands ---
    # 🌟 v2 BUG FIX: subscription check for text commands (fixes bypass)
    _SUB_GUARDED = {"GET NUMBER", "Search Number", "WITHDRAWAL", "Refer", "TRAFFIC", "SUPPORT", "2FA ONLINE", "🔐 2FA ONLINE"}
    if text in _SUB_GUARDED and not is_admin(chat_id):
        if not check_and_prompt_subscription(chat_id):
            return

    # 🌟 NEW ADMIN COMMANDS
    if text == "/panel_status" and is_admin(chat_id):
        _psp = bot_settings.get("panels", [])
        if not _psp:
            send_message(chat_id, render_body_text("⚠️ No panels configured.")); return
        _pst = f"📊 <b>Panel Status Dashboard</b>\n{'━'*22}\n"
        for _pi, _pp in enumerate(_psp):
            _icon = "🟢" if _pp.get("status") == "ON" else "🔴"
            _pst += f"\n{_icon} <b>{html.escape(_pp['name'])}</b>\n   Type: {_pp.get('type','API Panel')}\n   {_pp.get('login_status','Unknown')}\n"
        send_message(chat_id, render_body_text(_pst)); return

    elif text == "/admin_errors" and is_admin(chat_id):
        if not admin_error_log:
            send_message(chat_id, render_body_text("✅ <b>No errors logged yet.</b>")); return
        _ert = "⚠️ <b>Admin Error Log (last 20):</b>\n\n"
        for _ei in reversed(admin_error_log):
            _ert += f"<code>{html.escape(_ei)}</code>\n"
        send_message(chat_id, render_body_text(_ert[:4000])); return

    elif text in ["/profile", "My Profile", "👤 My Profile", "MY PROFILE"] or text == get_menu_btn_name("profile", chat_id):
        u_data = get_user(chat_id)
        bal    = u_data.get("balance", 0.0)
        totals = u_data.get("total_otps", 0)
        refs   = u_data.get("total_refers", 0)
        banned = "🚫 Banned" if u_data.get("banned") else "✅ Active"
        sub_exp = float(bot_settings.get("user_subscriptions", {}).get(str(chat_id), 0))
        if sub_exp > time.time():
            from datetime import datetime as _pdt
            sub_str = f"✅ Valid till {_pdt.fromtimestamp(sub_exp).strftime('%d %b %Y')}"
        elif bot_settings.get("subscription_required"):
            sub_str = "❌ Not subscribed"
        else:
            sub_str = "🔓 Free access"
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        profile_txt = (
            f"◈━━━━━━━━━━━━━━━━◈\n"
            f"👤 <b>YOUR PROFILE</b>\n"
            f"◈━━━━━━━━━━━━━━━━◈\n"
            f"🆔 <b>User ID:</b> <code>{chat_id}</code>\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"💰 <b>Balance:</b> {bal} {get_currency_sym()}\n"
            f"📊 <b>Total OTPs:</b> {totals}\n"
            f"👥 <b>Referrals:</b> {refs}\n"
            f"━━━━━━━━━━━━━━━━\n"
            f"💳 <b>Subscription:</b> {sub_str}\n"
            f"🛡 <b>Status:</b> {banned}\n"
            f"◈━━━━━━━━━━━━━━━━◈"
        )
        kb = [
            [{"text": "🔗 My Referral Link", "icon_custom_emoji_id": "5260730055880876557",
              "copy_text": {"text": ref_link}, "style": "success"}],
            [{"text": "❌ Close", "icon_custom_emoji_id": "5258226313285607065",
              "callback_data": "close_msg", "style": "danger"}]
        ]
        send_message(chat_id, render_body_text(profile_txt), reply_markup={"inline_keyboard": kb})
        return

    elif text in ["/my_otps", "/history"]:
        # 📜 User OTP history — last 10 OTPs from Firestore
        if not db:
            send_message(chat_id, render_body_text("❌ Database not connected.")); return
        try:
            u_data = get_user(chat_id)
            total = u_data.get("total_otps", 0)
            _hist = (
                f"━━━━━━━━━━━━━━━\n"
                f"📜 <b>YOUR OTP HISTORY</b>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"📊 <b>Total OTPs Received:</b> {total}\n"
                f"━━━━━━━━━━━━━━━\n"
                f"<i>Detailed history is kept in your OTP group.\nUse /start to go back to the main menu.</i>"
            )
            send_message(chat_id, render_body_text(_hist),
                         reply_markup={"inline_keyboard": [[{"text": "🏠 Main Menu", "callback_data": "close_msg", "style": "primary"}]]})
        except Exception as _he:
            send_message(chat_id, render_body_text(f"❌ Error: {html.escape(str(_he))}"))
        return

    elif text == "/lang":
        # ══════════════════════════════════════════════════════
        # FIX: /lang command — user kisi bhi waqt language change kar sakta hai
        # Pehle sirf /start ke time ek baar language select hoti thi, change ka
        # koi option nahi tha. Ab /lang type karo — selector fir se aayega.
        # ══════════════════════════════════════════════════════
        cur_lang = get_user_lang(chat_id) or "en"
        lang_name = {"en":"English","hi":"हिंदी","bn":"বাংলা","ar":"Arabic","ur":"اردو","tr":"Türkçe","ru":"Русский","es":"Español"}.get(cur_lang, cur_lang.upper())
        send_message(chat_id, render_body_text(
            f"🌍 <b>{tr(chat_id, 'select_lang')}</b>\n\n"
            f"Current / अभी: <b>{lang_name}</b>\n\n"
            f"Select a new language below:"
        ), reply_markup=lang_selection_keyboard())
        return

    elif text.startswith("/start"):
        get_user(chat_id)
        
        # --- PROCESS PENDING REFERRAL ---
        process_pending_referral(chat_id)

        # --- DEEP LINK: getnum_ServiceName_RangeOrCountry ---
        # Jab user OTP Group mein "Get Number" link click karta hai, bot yahan
        # /start getnum_<service>_<range_or_iso> receive karta hai.
        # Is block mein payload parse karke seedha c_n_s_ ya g_c_ callback trigger
        # hota hai — user ko manually service/range select nahi karna padta.
        _start_parts = text.split(None, 1)
        _start_param = _start_parts[1] if len(_start_parts) > 1 else ""
        if _start_param == "wa_checker":
            try:
                delete_message(chat_id, msg.get("message_id"))
            except Exception:
                pass
            _wa_do_check(chat_id)
            return

        if _start_param == "fresh_number":
            # Fresh Number is a deep-link version of the normal GET NUMBER
            # button, so it opens the identical service/country assignment
            # flow instead of showing a dead or separate menu.
            if not is_admin(chat_id) and not check_and_prompt_subscription(chat_id):
                return
            send_get_number_menu(chat_id)
            return

        if _start_param.startswith("getnum_"):
            _param_body = _start_param[len("getnum_"):]
            _us_idx = _param_body.rfind("_")
            if _us_idx > 0:
                _dl_service = _param_body[:_us_idx]
                _dl_country = _param_body[_us_idx + 1:]
                _proc_res = send_message(chat_id, render_body_text(f"⌛ <i>Getting number for {_dl_service} — {_dl_country}...</i>"))
                _proc_msg_id = _proc_res.get("result", {}).get("message_id") if _proc_res else None
                if _proc_msg_id:
                    # Provider-tagged links preserve the exact console source,
                    # so Fresh Number never falls back to the wrong panel.
                    # Format: getnum_{TAG}_{ServiceName}_{Range}
                    if _dl_service.startswith("VTX_"):
                        _dl_real_service = _dl_service[4:]
                        _dl_data = f"c_n_s_{_dl_country}_{_dl_real_service}_vtx"
                    elif _dl_service.startswith("ZNXR_"):
                        _dl_real_service = _dl_service[5:]
                        _dl_data = f"c_n_s_{_dl_country}_{_dl_real_service}_znx"
                    elif _dl_service.startswith("STXR_"):
                        _dl_real_service = _dl_service[5:]
                        _dl_data = f"c_n_s_{_dl_country}_{_dl_real_service}_stx"
                    # --- YEHUB provider-tagged deep link: service starts with "YHBR_" ---
                    # Format: getnum_YHBR_{ServiceName}_{RangeID}
                    # RangeID is preserved exactly (X characters NOT removed)
                    elif _dl_service.startswith("YHBR_"):
                        _yhb_real_service = _dl_service[5:]  # strip "YHBR_" prefix
                        _yhb_range_id = _dl_country  # exact YEHUB range ID (e.g. 880X01)
                        _dl_data = f"c_n_s_{_yhb_range_id}_{_yhb_real_service}_yhb"
                    else:
                        # Range stripped (digits only) hai to direct panel pe jao
                        _dl_country_stripped = _dl_country.replace("X", "").replace("x", "")
                        if _dl_country_stripped.isdigit():
                            # find_service_range se panel detect karo (voltx/zenex/stex)
                            _rng_chk, _srv_chk, _panel_chk = find_service_range(_dl_service, _dl_country)
                            if _panel_chk == "voltx":
                                _dl_data = f"c_n_s_{_dl_country}_{_dl_service}_vtx"
                            elif _panel_chk == "zenex":
                                _dl_data = f"c_n_s_{_dl_country}_{_dl_service}_znx"
                            else:
                                # Default: Stex panel (_stx suffix taaki restriction bypass ho)
                                _dl_data = f"c_n_s_{_dl_country}_{_dl_service}_stx"
                        else:
                            # ISO country code hai — g_c_ se service+country selection flow
                            _dl_data = f"g_c_{_dl_service}_{_dl_country}"
                    _fake_call = {
                        "message": {"chat": {"id": chat_id}, "message_id": _proc_msg_id},
                        "data": _dl_data,
                        "id": "deeplink_internal",
                        "from": {"id": chat_id}
                    }
                    handle_callback(_fake_call)
                return

        if not is_admin(chat_id) and not get_user_lang(chat_id):
            send_message(chat_id, render_body_text("🌍 <b>Choose Your Language</b>\n\nSelect the bot language:"), reply_markup=lang_selection_keyboard())
            return

        c_msg = bot_settings["custom_messages"].get("start", {})
        txt = render_start_text(chat_id, (msg.get("from") or {}).get("first_name", ""))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        
        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))
            
    elif text == "TRAFFIC":
        txt, markup = build_traffic_ui()
        send_message(chat_id, txt, reply_markup=markup)
        
    elif text == "Refer":
        u_data = get_user(chat_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        c_msg = bot_settings["custom_messages"].get("refer", {})
        
        raw_txt = c_msg.get("text", f"{PEM['gift']} Refer").replace("{ref_link}", ref_link).replace("{total_ref}", str(u_data.get('total_refers', 0))).replace("{ref_reward}", str(bot_settings['refer_reward']))
        txt = render_body_text(raw_txt)
        
        kb = [[{"text": "COPY LINK", "icon_custom_emoji_id": "5258331647358540449", "copy_text": {"text": ref_link}, "style": "success"}]]
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "CLOSE", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
        
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "WITHDRAWAL":
        if not bot_settings["withdraw_on"]:
            send_message(chat_id, render_body_text(f"{PEM['no']} Withdrawals are currently disabled."))
            return
        
        u_data = get_user(chat_id)
        bal = u_data.get('balance', 0.0)
        
        c_msg = bot_settings["custom_messages"].get("withdrawal", {})
        _ulang = get_user_lang(chat_id) or "en"
        _ldata = TRANSLATIONS.get(_ulang, TRANSLATIONS["en"])
        _curr = _ldata.get("curr_sym", "TK"); _rate = float(_ldata.get("curr_rate", 1.0))
        _local_bal = round(bal * _rate, 2) if _rate != 1.0 else bal
        _bal_str = f"{bal} TK" + (f" ≈ {_local_bal} {_curr}" if _rate != 1.0 else f" {_curr}")
        raw_txt = c_msg.get("text", "Withdrawal").replace("{bal}", _bal_str).replace("{total_otp}", str(u_data.get('total_otps', 0))).replace("{total_ref}", str(u_data.get('total_refers', 0))).replace("{min_w}", str(bot_settings['min_withdraw']))
        txt = render_body_text(raw_txt)
        
        kb = []
        for m in bot_settings["w_methods"]:
            kb.append([{"text": m.strip(), "icon_custom_emoji_id": W_METHOD_EMOJIS.get(m.strip().lower(), DEFAULT_W_METHOD_EMOJI), "callback_data": f"sel_wm_{m.strip()}", "style": "primary"}])
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Cancel", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Admin Panel" and is_admin(chat_id):
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard())

    elif text == "GET NUMBER":
        send_get_number_menu(chat_id)

    elif text == "Search Number":
        user_states[chat_id] = "wait_for_search"
        c_msg = bot_settings["custom_messages"].get("search_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['num']} Search Number"))
        kb = [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "2FA ONLINE" or text == "🔐 2FA ONLINE" or text == get_menu_btn_name("two_fa", chat_id):
        # FIX: Also check Button Studio renamed version of 2FA button
        # FIX: If user has a saved TOTP secret, offer to use it directly (no need to re-enter)
        _saved_secret = None
        if db:
            try:
                _ud = db.collection('users').document(str(chat_id)).get()
                if _ud.exists: _saved_secret = _ud.to_dict().get("totp_secret")
            except: pass
        if not _saved_secret and chat_id in user_cache:
            _saved_secret = user_cache[chat_id].get("totp_secret")
        txt = "━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━"
        if _saved_secret:
            kb = [[{"text": "⚡ Use Saved Key", "icon_custom_emoji_id": "5258476306152038031", "callback_data": f"ref_2fa_{_saved_secret}", "style": "success"}],
                  [{"text": "🔄 Change Key", "icon_custom_emoji_id": "5258185631355378853", "callback_data": "gen_2fa", "style": "primary"}],
                  [{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}]]
        else:
            kb = [[{"text": "Generate 2fa code", "icon_custom_emoji_id": "5258476306152038031", "callback_data": "gen_2fa", "style": "success"}],
                  [{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}]]
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif text == "SUPPORT":
        c_msg = bot_settings["custom_messages"].get("support", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['msg']} Support"))
        if not txt.strip(): txt = render_body_text(f"{PEM['msg']} Support")
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        sup_link = bot_settings.get("support_link", "")
        if sup_link:
            kb.insert(0, [{"text": "Contact Support", "icon_custom_emoji_id": "5429151133899695790", "url": sup_link, "style": "success"}])
            
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb} if kb else None)

def expire_previous_number(chat_id):
    # 🌟 U2: Multi-number mode — if enabled, do NOT expire the previous session
    if bot_settings.get("allow_multi_number", False):
        return
    if chat_id in user_active_sessions:
        prev_data = user_active_sessions[chat_id]
        prev_msg_id = prev_data["msg_id"]
        nums = prev_data["nums"]
        
        # StexSMS সিস্টেম থেকে রিমুভ করা যাতে ইনবক্সে আর মেসেজ না যায়
        for num in nums:
            if num in stex_assigned_numbers:
                del stex_assigned_numbers[num]
            if num in voltx_assigned_numbers:
                del voltx_assigned_numbers[num]
            if num in zenex_assigned_numbers:
                del zenex_assigned_numbers[num]
            if num in yehub_assigned_numbers:
                del yehub_assigned_numbers[num]
            if num in nexusx_assigned_numbers:
                del nexusx_assigned_numbers[num]
            if num in numpanel_assigned_numbers:
                _nmp_data = numpanel_assigned_numbers[num]
                # Docs: POST /api/release_number body = {"number": "6288269202428"} — no + sign
                _nmp_clean = num.replace("+", "")
                _nmp_payload = {"number": _nmp_clean}
                try:
                    for _nmp_key in bot_settings.get("numpanel_keys", []):
                        try:
                            _nmp_r = requests.post(f"{NUMPANEL_BASE_URL}/api/release_number", json=_nmp_payload, headers={"Authorization": f"Bearer {_nmp_key}"}, timeout=5)
                            if _nmp_r.status_code == 200:
                                try:
                                    if _nmp_r.json().get("success"): break
                                except: break
                        except: continue
                except: pass
                del numpanel_assigned_numbers[num]
            if num in fastx_assigned_numbers:
                del fastx_assigned_numbers[num]
            if num in nexaotp_assigned_numbers:
                del nexaotp_assigned_numbers[num]
        save_db()
        
        # আগের মেসেজ ইডিট করে Expired বাটন বসানো
        kb = [[{"text": "⚡ Number Released", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "ignore", "style": "danger"}]]
        try:
            edit_message(chat_id, prev_msg_id, ".", reply_markup={"inline_keyboard": kb})
        except:
            pass
        # 🌟 v2 BUG FIX: keep number→uid mapping 30 min for late OTPs
        _exp_ts = time.time() + 1800
        for _en in nums:
            _ek = str(_en).replace("+", "").strip()
            expired_sessions[_ek] = {"uid": chat_id, "exp": _exp_ts}
            # 🌟 F1: clear instant lookup map
            number_to_owner_map.pop(_ek, None)
        del user_active_sessions[chat_id]

# ==========================================
# Callback Query Handler
# ==========================================
def handle_callback(call):
    global total_assigned_stats
    chat_id = call["message"]["chat"]["id"]
    chat_type = call["message"]["chat"].get("type", "private")
    data = call.get("data", "")

    if data in ("wa_checker", "wa_checker_info", "wa_checker_on", "wa_qr", "wa_link",
                "wa_status", "wa_check", "wa_close", "wa_unlink"):
        try:
            _wa_handle_callback(call)
        except Exception as e:
            print(f"⚠️ WhatsApp checker callback error: {e}")
        return

    # 🌟 Button Loading Fix: বাটন চাপার সাথে সাথেই টেলিগ্রামকে Response দিয়ে দেওয়া, যাতে বাটন আটকে না থাকে!
    if not data.startswith("test_p_conn_") and not data.startswith("c_n_") and not data.startswith("g_c_"):
        try: threading.Thread(target=answer_callback, args=(call["id"],)).start()
        except: pass

    if chat_type != "private" and not (data.startswith("wapp_") or data.startswith("wrej_")):
        return

    msg_id = call["message"]["message_id"]

    if chat_type == "private":
        if is_user_banned(chat_id):
            answer_callback(call["id"], "🚫 You are banned from using this bot!", show_alert=True)
            return

        if _v21_handle_callback(data, chat_id, msg_id, call["id"]):
            return

        if not check_force_join(chat_id) and data != "check_fj":
            send_force_join_msg(chat_id)
            return

        # 🌟 Subscription check — skip for admins, system callbacks, and sub-related callbacks
        _SUB_SKIP = {"check_fj", "cancel_state", "close_msg", "ignore", "dummy_alert",
                     "sub_toggle_required", "sub_add", "sub_add_method", "sub_view_pending",
                     "manage_subscriptions", "back_to_admin", "system_settings"}
        _is_admin = chat_id in bot_settings.get("admins", [OWNER_ID])
        _sub_exempt = (data in _SUB_SKIP or data.startswith("buy_sub_") or
                       data.startswith("sub_pay_method_") or data.startswith("approve_sub_") or
                       data.startswith("reject_sub_") or data.startswith("sub_tog_") or
                       data.startswith("sub_del") or data.startswith("sub_view_method_") or
                       data.startswith("lang_"))
        if not _is_admin and not _sub_exempt:
            if not check_and_prompt_subscription(chat_id, msg_id=msg_id):
                return

    if is_admin(chat_id):
        print(f"[cb] {chat_id} {data}")

    if data in _OTP_TEMPLATE_MANAGER_ALIASES and is_admin(chat_id):
        open_otp_template_manager(chat_id, msg_id)
        return

    if data == "check_fj":
        if check_force_join(chat_id):
            delete_message(chat_id, msg_id)
            if not get_user_lang(chat_id):
                send_message(chat_id, render_body_text(f"🌍 <b>Choose Your Language</b>\n\nSelect the bot language:"), reply_markup=lang_selection_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['ok']} {tr(chat_id, 'welcome')}"), reply_markup=main_menu(chat_id))
            
            # --- PROCESS PENDING REFERRAL ---
            process_pending_referral(chat_id)
        else:
            answer_callback(call["id"], "❌ You haven't joined all channels yet!", show_alert=True)
        return

    if data == "close_msg":
        delete_message(chat_id, msg_id)
        
    elif data == "cancel_state":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        delete_message(chat_id, msg_id)

    elif data == "cancel_2fa":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        txt = "━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━"
        kb = [[{"text": "Generate 2fa code", "icon_custom_emoji_id": "5258476306152038031", "callback_data": "gen_2fa", "style": "success"}],
              [{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])

    elif data == "gen_2fa":
        user_states[chat_id] = "wait_for_2fa_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━"
        kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=kb)
        answer_callback(call["id"])

    elif data.startswith("ref_2fa_"):
        secret = data.replace("ref_2fa_", "")
        try:
            totp = pyotp.TOTP(secret)
            code = totp.now()
            remaining_time = 30 - (int(time.time()) % 30)
            
            success_txt = (
                f"━━━━━━━━━━━━━━━\n"
                f"《 🔐 <b>2FA CODE</b> 》\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                f"━━━━━━━━━━━━━━━"
            )
            kb = [[{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5258476306152038031", "copy_text": {"text": code}, "style": "success"}],
                  [{"text": "Refresh", "icon_custom_emoji_id": "5258216851472654189", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                   {"text": "New Code", "icon_custom_emoji_id": "5258185631355378853", "callback_data": "gen_2fa", "style": "danger"}],
                  [{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}]]
            
            edit_message(chat_id, msg_id, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
        except:
            answer_callback(call["id"], "❌ Error refreshing code!", show_alert=True)

    elif data == "cancel_dxa_edit":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text(f"🐉 <b>{bot_settings.get('dxa_label','Dragon').upper()} CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())
        
    elif data == "dummy_alert":
        answer_callback(call["id"], "⚠️ This option is not configured yet. Contact the bot owner.", show_alert=True)
        
    elif data == "refresh_traffic":
        txt, markup = build_traffic_ui()
        edit_message(chat_id, msg_id, txt, reply_markup=markup)
        answer_callback(call["id"], "✅ Traffic Refreshed!", show_alert=False)

    elif data.startswith("exp_rng_"):
        srv_query = data.replace("exp_rng_", "")
        
        country_stats = {}
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query):
                    iso = t.get("iso", "XX")
                    flag = t.get("flag", "🌍")
                    if iso not in country_stats:
                        country_stats[iso] = {"count": 0, "flag": flag}
                    country_stats[iso]["count"] += 1
        
        if not country_stats:
            answer_callback(call["id"], "❌ No recent traffic found for this service!", show_alert=True)
            return
            
        kb = []
        for iso, c_data in sorted(country_stats.items(), key=lambda x: x[1]["count"], reverse=True):
            count = c_data["count"]
            c_name = iso
            emoji_id = "5780471598922337683"
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    if "id" in fdata: emoji_id = fdata["id"]
                    break
            
            btn_text = f"{c_name} ({iso}) - {count} OTP"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"exp_c_{srv_query}_{iso}", "style": "primary"}])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "refresh_traffic", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Explore Service: {prem_app_html} {app_full_name}</b>\n\nSelect a country to view available ranges:"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])

    elif data.startswith("exp_c_"):
        parts = data.split("_")
        srv_query = parts[2]
        iso_query = parts[3]
        
        nums = []
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query) and t.get("iso") == iso_query:
                    num = t.get("number", "").replace("+", "").strip()
                    if num: nums.append(num)
        
        if not nums:
            answer_callback(call["id"], "❌ No recent numbers found for this country!", show_alert=True)
            return
            
        # শুধুমাত্র StexSMS Services থেকে রেঞ্জ নিবো (Search Countries নিবো না, কারণ ওগুলোতে শুধু দেশের কোড থাকে)
        known_ranges = set()
        for s_name, c_dict in bot_settings.get("stex_services", {}).items():
            for c_name, r_list in c_dict.items():
                for r in r_list:
                    known_ranges.add(r)
                    
        sorted_known = sorted(list(known_ranges), key=len, reverse=True)
        
        r_counts = Counter()
        for num in nums:
            matched = False
            for r in sorted_known:
                if num.startswith(r):
                    r_counts[r] += 1
                    matched = True
                    break
            if not matched:
                if len(num) >= 7:
                    r_counts[num[:7]] += 1
                else:
                    r_counts[num] += 1
                    
        r_list = r_counts.most_common(12)
        
        kb = []
        for r, count in r_list:
            # এক লাইনে একটা করে বাটন
            kb.append([{"text": f"{r} ({count})", "icon_custom_emoji_id": "5226513232549664618", "copy_text": {"text": r}, "style": "primary"}])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"exp_rng_{srv_query}", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        prem_flag_html = get_flag_info_html(iso_query)
        
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Ranges for {prem_app_html} {app_full_name} - {prem_flag_html} {iso_query}</b>\n\nClick on any range to copy it."), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])

    # --- User Management Flows Integration ---
    elif data == "user_management":
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard())

    elif data == "um_manage_balance":
        user_states[chat_id] = "wait_for_um_bal_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Manage Balance:"), reply_markup=get_cancel_kb())
        
    elif data == "um_ban_unban":
        user_states[chat_id] = "wait_for_um_ban_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Ban or Unban:"), reply_markup=get_cancel_kb())

    elif data == "um_user_profile":
        user_states[chat_id] = "wait_for_um_prof_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to View Profile:"), reply_markup=get_cancel_kb())

    # --- Menu Design Integration ---
    elif data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())

    elif data == "md_reset_defaults":
        bot_settings["custom_messages"] = DEFAULT_CUSTOM_MESSAGES.copy()
        save_db()
        answer_callback(call["id"], "✅ Resetted to Premium Defaults!", show_alert=True)

    elif data.startswith("md_edit_"):
        answer_callback(call["id"])
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_edit_", "")
        cm_text = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        try:
            edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Editing: {key.upper()}</b>\n\nPreview of current Text:\n{cm_text}"), reply_markup=menu_edit_options_keyboard(key))
        except: pass

    elif data.startswith("md_text_"):
        key = data.replace("md_text_", "")
        user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 <b>Edit Body: {key.upper()}</b>\n\nSend the new text. You can use Premium Emojis directly here.\n(Use standard HTML like <b>bold</b>, <i>italic</i> for formatting)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{key}", "style": "danger"}]]})

    elif data.startswith("md_btns_"):
        answer_callback(call["id"]) 
        if chat_id in user_states: del user_states[chat_id] 
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_btns_", "")
        try:
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        except: pass

    elif data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", "")
        user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ <b>Add Button: {key.upper()}</b>\n\nSend custom button in this format:\n<code>Button Text - https://link.com</code>\n\n<i>(Only normal Emojis supported here!)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_btns_{key}", "style": "danger"}]]})

    elif data.startswith("md_delbtn_"):
        parts = data.split("_")
        key = parts[2]
        b_idx = int(parts[3])
        if b_idx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][b_idx]
            save_db()
            answer_callback(call["id"], "✅ Button Deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))

    elif data.startswith("sel_wm_"):
        method = data.replace("sel_wm_", "")
        bal = get_user(chat_id).get('balance', 0.0)
        min_w = bot_settings['min_withdraw']
        
        if bal < min_w:
            answer_callback(call["id"], f"❌ Insufficient balance! Minimum {min_w} {get_currency_sym()} required.", show_alert=True)
            return
            
        temp_data[chat_id] = {"method": method, "balance": bal, "msg_id": msg_id}
        user_states[chat_id] = "wait_for_withdraw_amount"
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Method: {method}\n💰 Available Balance: {bal} {get_currency_sym()}\n\n📝 Enter the amount you want to withdraw (Min: {min_w} {get_currency_sym()}):"), reply_markup=get_cancel_kb())
        answer_callback(call["id"])


    elif data == "manage_otp_templates":
        open_otp_template_manager(chat_id, msg_id)

    elif data.startswith("otp_tpl_demo_"):
        tpl_key = data[len("otp_tpl_demo_"):]
        demo_tpl = get_effective_otp_templates().get(tpl_key, {})
        samples = [
            ("249127250692", "483920", "WhatsApp", "Your WhatsApp code is 483920. Do not share it."),
            ("8801700000000", "771234", "Telegram", "Your Telegram code is 771234"),
        ]
        for num, otp, app, text in samples:
            send_message(chat_id, render_otp_msg(num, otp, app, text, True, tpl=demo_tpl),
                         reply_markup={"inline_keyboard": build_otp_kb(otp, full_msg=text, tpl=demo_tpl, app_name=app)})
        answer_callback(call["id"], "👁 Demo pathano hoyeche!", show_alert=False)

    elif data.startswith("otp_tpl_view_"):
        tpl_key = data[len("otp_tpl_view_"):]
        try:
            _edit_or_send(chat_id, msg_id, otp_template_details_text(tpl_key),
                          reply_markup=otp_template_view_keyboard(tpl_key))
        except Exception as exc:
            print(f"[otp_tpl_view] {tpl_key} failed: {exc}")
            name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
            _edit_or_send(chat_id, msg_id, render_body_text(f"📋 <b>{name}</b>"),
                          reply_markup=otp_template_view_keyboard(tpl_key))

    elif data.startswith("otp_tpl_set_grp_"):
        tpl_key = data[len("otp_tpl_set_grp_"):]
        bot_settings["otp_group_template"] = tpl_key
        save_db()
        name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
        answer_callback(call["id"], f"✅ Group template → {name}", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text(f"✅ <b>Group OTP Template:</b> {name}"), reply_markup=otp_template_view_keyboard(tpl_key))

    elif data.startswith("otp_tpl_set_prv_"):
        tpl_key = data[len("otp_tpl_set_prv_"):]
        bot_settings["otp_private_template"] = tpl_key
        save_db()
        name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
        answer_callback(call["id"], f"✅ Private template → {name}", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text(f"✅ <b>Private OTP Template:</b> {name}"), reply_markup=otp_template_view_keyboard(tpl_key))


    elif data.startswith("otp_tpl_toggle_mask_"):
        tpl_key = data[len("otp_tpl_toggle_mask_"):]
        if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
        if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
        current = get_effective_otp_templates().get(tpl_key, {}).get("use_mask", True)
        bot_settings["otp_templates"][tpl_key]["use_mask"] = not current
        save_db()
        state = "ON" if not current else "OFF"
        answer_callback(call["id"], f"\u2705 Mask \u2192 {state}", show_alert=False)
        tpl_name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
        try: edit_message(chat_id, msg_id, render_body_text(f"\U0001f512 <b>{tpl_name}</b>\nMask: <b>{state}</b>"), reply_markup=otp_template_view_keyboard(tpl_key))
        except: pass

    elif data.startswith("otp_tpl_toggle_fullmsg_"):
        tpl_key = data[len("otp_tpl_toggle_fullmsg_"):]
        if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
        if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
        current = get_effective_otp_templates().get(tpl_key, {}).get("show_full_msg_btn", False)
        bot_settings["otp_templates"][tpl_key]["show_full_msg_btn"] = not current
        save_db()
        state = "ON" if not current else "OFF"
        answer_callback(call["id"], f"\U0001f440 Full Msg Btn \u2192 {state}", show_alert=False)
        tpl_name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
        try: edit_message(chat_id, msg_id, render_body_text(f"\U0001f440 <b>{tpl_name}</b>\nFull Msg Btn: <b>{state}</b>"), reply_markup=otp_template_view_keyboard(tpl_key))
        except: pass

    elif data.startswith("otp_tpl_cycle_dispmode_"):
        tpl_key = data[len("otp_tpl_cycle_dispmode_"):]
        if "otp_templates" not in bot_settings: bot_settings["otp_templates"] = {}
        if tpl_key not in bot_settings["otp_templates"]: bot_settings["otp_templates"][tpl_key] = {}
        current = get_effective_otp_templates().get(tpl_key, {}).get("otp_display_mode", "otp_only")
        order = ["otp_only", "full", "both"]
        nxt = order[(order.index(current) + 1) % len(order)] if current in order else "otp_only"
        bot_settings["otp_templates"][tpl_key]["otp_display_mode"] = nxt
        save_db()
        labels = {"otp_only": "OTP ONLY", "full": "FULL MESSAGE", "both": "BOTH (OTP + Full Message)"}
        answer_callback(call["id"], f"✅ Group Message Mode → {labels.get(nxt)}", show_alert=True)
        tpl_name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
        try: edit_message(chat_id, msg_id, render_body_text(f"📩 <b>{tpl_name}</b>\nGroup Message Mode: <b>{labels.get(nxt)}</b>"), reply_markup=otp_template_view_keyboard(tpl_key))
        except: pass

    elif data.startswith("otp_tpl_enl_"):
        tpl_key = data[len("otp_tpl_enl_"):]
        user_states[chat_id] = "wait_for_tpl_number_link"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = (
            tpl.get("number_button_link")
            or bot_settings.get("fresh_number_link")
            or f"https://t.me/{str(BOT_USERNAME).lstrip('@')}?start=fresh_number"
        )
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"🔗 <b>Edit Number Button Link — Template {tpl_key}</b>\n\n"
                f"Current:\n<code>{current}</code>\n\n"
                "Send the new link. Send <code>default</code> to use the "
                "built-in Fresh Number → Get Number link."
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_ecl_"):
        tpl_key = data[len("otp_tpl_ecl_"):]
        user_states[chat_id] = "wait_for_tpl_channel_link"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("channel_button_link") or bot_settings.get("otp_link", "")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"🔗 <b>Edit Channel Button Link — Template {tpl_key}</b>\n\n"
                f"Current:\n<code>{current or 'Not configured'}</code>\n\n"
                "Send the new OTP Group/channel link."
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_epl_"):
        tpl_key = data[len("otp_tpl_epl_"):]
        user_states[chat_id] = "wait_for_tpl_proxy_link"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("proxy_button_link") or bot_settings.get("proxy_bot_link", "")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"🔗 <b>Edit Proxy Bot Link — Template {tpl_key}</b>\n\n"
                f"Current:\n<code>{current or 'Not configured'}</code>\n\n"
                "Send the proxy bot link (e.g. https://t.me/your_proxy_bot).\n"
                "Send <code>DEFAULT</code> to fall back to the bot start link."
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_ept_"):
        tpl_key = data[len("otp_tpl_ept_"):]
        user_states[chat_id] = "wait_for_tpl_proxy_text"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("proxy_button_text", "PROXY")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"✏️ <b>Edit Proxy Button Name — Template {tpl_key}</b>\n\n"
                f"Current: <code>{current}</code>\n\nSend the new button name."
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_ent_"):
        tpl_key = data[len("otp_tpl_ent_"):]
        user_states[chat_id] = "wait_for_tpl_number_text"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("fresh_number_button_text", "𝗙𝗿𝗲𝘀𝗵 𝗡𝘂𝗺𝗯𝗲𝗿")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"✏️ <b>Edit Fresh Number Button Name — Template {tpl_key}</b>\n\n"
                f"Current: <code>{html.escape(str(current))}</code>\n\n"
                "Send the new button name:"
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_egt_"):
        tpl_key = data[len("otp_tpl_egt_"):]
        user_states[chat_id] = "wait_for_tpl_channel_text"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("otp_group_button_text", "𝗢𝗧𝗣 𝗚𝗿𝗼𝘂𝗽")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"✏️ <b>Edit OTP Group Button Name — Template {tpl_key}</b>\n\n"
                f"Current: <code>{html.escape(str(current))}</code>\n\n"
                "Send the new button name:"
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_ene_"):
        tpl_key = data[len("otp_tpl_ene_"):]
        user_states[chat_id] = "wait_for_tpl_number_emoji"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("fresh_number_button_emoji", "5433878454078556670")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"🎨 <b>Edit Fresh Number Emoji — Template {tpl_key}</b>\n\n"
                f"Current ID: <code>{html.escape(str(current))}</code>\n\n"
                "Send a Premium Emoji or its numeric emoji ID:"
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_ege_"):
        tpl_key = data[len("otp_tpl_ege_"):]
        user_states[chat_id] = "wait_for_tpl_channel_emoji"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        tpl = get_effective_otp_templates().get(tpl_key, {})
        current = tpl.get("otp_group_button_emoji", "5285087932107989972")
        edit_message(
            chat_id, msg_id,
            render_body_text(
                f"🎨 <b>Edit OTP Group Emoji — Template {tpl_key}</b>\n\n"
                f"Current ID: <code>{html.escape(str(current))}</code>\n\n"
                "Send a Premium Emoji or its numeric emoji ID:"
            ),
            reply_markup={"inline_keyboard": [[
                {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
                 "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}
            ]]}
        )

    elif data.startswith("otp_tpl_cycle_btn_style_"):
        _style_payload = data[len("otp_tpl_cycle_btn_style_"):]
        _style_tpl_key, _style_target = _style_payload.rsplit("_", 1)
        if _style_target not in {"fresh", "group"}:
            answer_callback(call["id"], "❌ Invalid button target.", show_alert=True)
        else:
            _style_key = "fresh_number_button_style" if _style_target == "fresh" else "otp_group_button_style"
            _style_tpl = get_effective_otp_templates().get(_style_tpl_key, {})
            _current_style = get_otp_group_button_style(
                _style_tpl, "fresh_number" if _style_target == "fresh" else "otp_group"
            )
            _style_order = ["primary", "success", "danger"]
            _next_style = _style_order[(_style_order.index(_current_style) + 1) % len(_style_order)]
            bot_settings.setdefault("otp_templates", {}).setdefault(str(_style_tpl_key), {})[_style_key] = _next_style
            save_db()
            _style_names = {"primary": "Blue", "success": "Green", "danger": "Red"}
            answer_callback(call["id"], f"✅ Button color → {_style_names[_next_style]}", show_alert=False)
            edit_message(
                chat_id, msg_id,
                render_body_text(
                    f"🎨 <b>Button color updated</b>\n"
                    f"{'Fresh Number' if _style_target == 'fresh' else 'OTP Group'}: "
                    f"<b>{_style_names[_next_style]}</b>"
                ),
                reply_markup=otp_template_view_keyboard(_style_tpl_key)
            )

    elif data.startswith("otp_tpl_move_up_") or data.startswith("otp_tpl_move_down_"):
        _move_up = data.startswith("otp_tpl_move_up_")
        _move_prefix = "otp_tpl_move_up_" if _move_up else "otp_tpl_move_down_"
        _move_payload = data[len(_move_prefix):]
        _move_tpl_key, _move_target = _move_payload.rsplit("_", 1)
        _target_url_key = "fresh_number" if _move_target == "fresh" else "otp_group"
        _tpl = get_effective_otp_templates().get(str(_move_tpl_key), {})
        # Older templates inherit the default two-button layout; materialize
        # it on first reorder so every template supports the same controls.
        _buttons = [dict(b) for b in get_template_group_buttons(_tpl)]
        _move_index = next((i for i, b in enumerate(_buttons) if b.get("url_key") == _target_url_key), -1)
        _swap_index = _move_index - 1 if _move_up else _move_index + 1
        if _move_index < 0 or _swap_index < 0 or _swap_index >= len(_buttons):
            answer_callback(call["id"], "⚠️ This button is already at the edge.", show_alert=True)
        else:
            _buttons[_move_index], _buttons[_swap_index] = _buttons[_swap_index], _buttons[_move_index]
            bot_settings.setdefault("otp_templates", {}).setdefault(str(_move_tpl_key), {})["group_buttons"] = _buttons
            save_db()
            answer_callback(call["id"], "✅ Button order updated.", show_alert=False)
            edit_message(
                chat_id, msg_id,
                render_body_text(f"✅ <b>Button order updated — Template {_move_tpl_key}</b>"),
                reply_markup=otp_template_view_keyboard(str(_move_tpl_key))
            )

    elif data.startswith("otp_tpl_eg_"):
        tpl_key = data[len("otp_tpl_eg_"):]
        user_states[chat_id] = "wait_for_tpl_grp_body"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        cur = get_effective_otp_templates().get(tpl_key, {}).get("group_body", "")[:200]
        edit_message(chat_id, msg_id, render_body_text(f"✏️ <b>Edit Group Body — Template {tpl_key}</b>\n\nVars: {{app}} {{flag}} {{country}} {{country_bold}} {{number}} {{masked_num}} {{ellipsis_num_bold}} {{range_bold}} {{otp}} {{otp_spaced_bold}} {{lang}}\n\nCurrent:\n<pre>{cur}</pre>\n\nSend new group body text:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}]]})

    elif data.startswith("otp_tpl_ep_"):
        tpl_key = data[len("otp_tpl_ep_"):]
        user_states[chat_id] = "wait_for_tpl_prv_body"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        cur = get_effective_otp_templates().get(tpl_key, {}).get("private_body", "")[:200]
        edit_message(chat_id, msg_id, render_body_text(f"✏️ <b>Edit Private Body — Template {tpl_key}</b>\n\nVars: {{app}} {{flag}} {{number}} {{lang}} {{otp}}\n\nCurrent:\n<pre>{cur}</pre>\n\nSend new private body text:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}]]})

    elif data.startswith("otp_tpl_ebt_"):
        tpl_key = data[len("otp_tpl_ebt_"):]
        user_states[chat_id] = "wait_for_tpl_btn_text"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        cur = get_effective_otp_templates().get(tpl_key, {}).get("btn_text", "")
        edit_message(chat_id, msg_id, render_body_text(f"✏️ <b>Edit Button Text — Template {tpl_key}</b>\n\nUse {{otp}} for OTP value\nCurrent: {cur}\n\nSend new button text:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}]]})

    elif data.startswith("otp_tpl_ebe_"):
        tpl_key = data[len("otp_tpl_ebe_"):]
        user_states[chat_id] = "wait_for_tpl_btn_emoji"
        temp_data[chat_id] = {"msg_id": msg_id, "tpl_key": tpl_key}
        cur = get_effective_otp_templates().get(tpl_key, {}).get("btn_emoji", "5258476306152038031")
        edit_message(chat_id, msg_id, render_body_text(f"✏️ <b>Edit Button Emoji — Template {tpl_key}</b>\n\nCurrent ID: <code>{cur}</code>\n\nSend numeric emoji ID or send a Premium Emoji:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"otp_tpl_view_{tpl_key}", "style": "danger"}]]})

    elif data.startswith("otp_tpl_del_"):
        tpl_key = data[len("otp_tpl_del_"):]
        if str(tpl_key) in DEFAULT_OTP_TEMPLATES_DATA:
            answer_callback(call["id"], "❌ Cannot delete built-in templates!", show_alert=True)
        else:
            if "otp_templates" in bot_settings and tpl_key in bot_settings["otp_templates"]:
                del bot_settings["otp_templates"][tpl_key]
                remaining = sorted(get_effective_otp_templates().keys(),
                                   key=lambda x: int(x) if str(x).isdigit() else 999)
                fallback = str(remaining[0]) if remaining else ""
                if str(bot_settings.get("otp_group_template")) == str(tpl_key): bot_settings["otp_group_template"] = fallback
                if str(bot_settings.get("otp_private_template")) == str(tpl_key): bot_settings["otp_private_template"] = fallback
                save_db()
            answer_callback(call["id"], "✅ Custom template deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("📋 <b>OTP Template Manager</b>"), reply_markup=otp_templates_keyboard())

    elif data == "otp_tpl_add_custom":
        user_states[chat_id] = "wait_for_custom_tpl_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("➕ <b>Add Custom Template</b>\n\nStep 1/2: Send a name for your template:\n(e.g. My Dragon VIP Style)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_templates", "style": "danger"}]]})

    elif data == "change_otp_mask":
        user_states[chat_id] = "wait_for_otp_mask"
        temp_data[chat_id] = {"msg_id": msg_id}
        cur_mask = bot_settings.get("otp_mask", "❖DRGN❖")
        edit_message(chat_id, msg_id, render_body_text(f"🔑 <b>Change OTP Mask</b>\n\nCurrent: <code>{cur_mask}</code>\nExample: +201{cur_mask}875\n\nSend new mask text:"), reply_markup={"inline_keyboard": [[{"text": "Reset to ❖DRGN❖", "callback_data": "reset_otp_mask", "style": "primary"}, {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "reset_otp_mask":
        bot_settings["otp_mask"] = "❖DRGN❖"
        save_db()
        answer_callback(call["id"], "✅ Mask reset to ❖DRGN❖!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("✅ <b>OTP Mask reset to: ❖DRGN❖</b>"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "manage_btn_visibility":
        edit_message(chat_id, msg_id, render_body_text("👁 <b>Menu Button Visibility</b>\n\nToggle any button to show/hide it from user menu:"), reply_markup=btn_visibility_keyboard())

    elif data.startswith("toggle_menu_btn_"):
        btn_key = data[len("toggle_menu_btn_"):]
        hidden = list(bot_settings.get("hidden_buttons", []))
        if btn_key in hidden:
            hidden.remove(btn_key)
            toast = "🟢 Button is now VISIBLE to users!"
        else:
            hidden.append(btn_key)
            toast = "🔴 Button is now HIDDEN from users!"
        bot_settings["hidden_buttons"] = hidden
        save_db()
        answer_callback(call["id"], toast, show_alert=False)
        edit_message(chat_id, msg_id, render_body_text("👁 <b>Menu Button Visibility</b>\n\nToggle any button to show/hide it from user menu:"), reply_markup=btn_visibility_keyboard())

    elif data.startswith("set_lang_"):
        lang_code = data[len("set_lang_"):]
        if lang_code in TRANSLATIONS:
            set_user_lang(chat_id, lang_code)
            answer_callback(call["id"], tr(chat_id, "lang_set"), show_alert=False)
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_start_text(chat_id, (call.get("from") or {}).get("first_name", "")), reply_markup=main_menu(chat_id))
        else:
            answer_callback(call["id"], "Unknown language", show_alert=True)

    elif data == "manage_lang_settings":
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Language Settings</b>\n\nUsers choose their own language after joining.\nAdmin can also reset a user's language by removing their entry."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "manage_btn_names":
        edit_message(chat_id, msg_id, render_body_text("✏️ <b>Rename Menu Buttons</b>\n\nClick any button to rename it:"), reply_markup=menu_btn_names_keyboard())

    elif data.startswith("edit_btn_name_"):
        btn_key = canonical_menu_key(data[len("edit_btn_name_"):])
        if btn_key not in _MENU_DEFAULTS:
            answer_callback(call["id"], "❌ Unknown menu button.", show_alert=True)
            return
        user_states[chat_id] = "wait_for_btn_new_name"
        temp_data[chat_id] = {"msg_id": msg_id, "btn_key": btn_key}
        defaults = {"get_number":"GET NUMBER","search_number":"Search Number","traffic":"TRAFFIC","two_fa":"2FA ONLINE","refer":"Refer","withdrawal":"WITHDRAWAL","support":"SUPPORT","profile":"MY PROFILE"}
        cur = bot_settings.get("menu_btn_names", {}).get(btn_key, defaults.get(btn_key, btn_key))
        edit_message(chat_id, msg_id, render_body_text(f"✏️ <b>Rename: {cur}</b>\n\nSend the new button name (max 20 chars):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_btn_names", "style": "danger"}]]})

    elif data == "reset_btn_names":
        bot_settings["menu_btn_names"] = {}
        save_db()
        answer_callback(call["id"], "✅ Button names reset to default!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("✅ <b>All button names reset to default!</b>"), reply_markup=menu_btn_names_keyboard())

    elif data.startswith("otp_tpl_set_both_"):
        tpl_key = data[len("otp_tpl_set_both_"):]
        bot_settings["otp_group_template"] = tpl_key
        bot_settings["otp_private_template"] = tpl_key
        save_db()
        name = get_effective_otp_templates().get(tpl_key, {}).get("name", f"Template {tpl_key}")
        answer_callback(call["id"], f"✅ Active: {name}", show_alert=True)
        try: edit_message(chat_id, msg_id, render_body_text(f"✅ <b>Active Template:</b> {name}\n🟢 Group + 🔵 Private"), reply_markup=otp_template_view_keyboard(tpl_key))
        except: pass

    elif data == "manage_btn_emojis":
        edit_message(chat_id, msg_id, render_body_text("✏️ <b>Button Emoji Customizer</b>\n\nClick any button to change its premium emoji:"), reply_markup=btn_emojis_keyboard())

    elif data.startswith("change_menu_btn_emoji_"):
        btn_key = data[len("change_menu_btn_emoji_"):]
        user_states[chat_id] = "wait_for_btn_new_emoji"
        temp_data[chat_id] = {"msg_id": msg_id, "btn_key": btn_key}
        cur = bot_settings.get("button_emojis", {}).get(btn_key, "default")
        edit_message(chat_id, msg_id, render_body_text(f"✏️ <b>Change Emoji: {btn_key.upper()}</b>\n\nCurrent ID: <code>{cur}</code>\n\nSend numeric Premium Emoji ID (e.g. 5258331647358540449) or send a Premium Emoji:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_btn_emojis", "style": "danger"}]]})

    elif data == "reset_btn_emojis":
        bot_settings["button_emojis"] = {}
        save_db()
        answer_callback(call["id"], "✅ All button emojis reset!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("✅ <b>All button emojis reset to default!</b>"), reply_markup=btn_emojis_keyboard())

    elif data == "manage_otp_template":
        open_otp_template_manager(chat_id, msg_id)

    elif data == "test_message_flow":
        user_states[chat_id] = "wait_for_test_service"
        temp_data[chat_id] = {}
        edit_message(chat_id, msg_id, render_body_text("🧪 <b>Test Mode</b>\n\n📝 Send the Service Name (e.g., IG):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji Management</b>\n\nUpload your TXT files or manually add them below:"), reply_markup=emoji_settings_keyboard())

    elif data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Flag Emojis</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Service Apps</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 যেকোনো একটি Premium Emoji সেন্ড করুন (যেমন: 🇧🇩 বা 🚫):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "dl_flags_txt":
        content = generate_emoji_txt("flags")
        if content:
            send_document(chat_id, "Flag_Emojis.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No Flag Emojis found!", show_alert=True)

    elif data == "dl_apps_txt":
        content = generate_emoji_txt("apps")
        if content:
            send_document(chat_id, "Service_Apps.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No App Emojis found!", show_alert=True)

    elif data == "del_all_flags":
        bot_settings["premium_flags"] = {}
        save_db()
        answer_callback(call["id"], "✅ All Premium Flags Deleted Successfully!", show_alert=True)

    elif data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the numbers in a <b>.txt</b> file."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "delete_files":
        kb = []
        for b_id, b_data in number_batches.items():
            kb.append([{"text": f"{b_data['filename']} ({len(b_data['numbers'])})", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"del_b_{b_id}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}])
        txt = "🗑 Select a file to delete:" if len(kb) > 1 else f"{PEM['no']} No files found."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_b_"):
        b_id = data.split("del_b_")[1]
        if b_id in number_batches:
            del number_batches[b_id]
            save_db()
            answer_callback(call["id"], "✅ File deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": call["id"]})

    elif data == "show_used":
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)

    elif data == "show_unused":
        unused_count = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)

    elif data == "dl_used":
        if not used_numbers_list:
            answer_callback(call["id"], "❌ No used numbers found!", show_alert=True)
            return
        content = "\n".join(used_numbers_list).encode('utf-8')
        send_document(chat_id, "used_numbers.txt", content)
        answer_callback(call["id"])

    elif data == "dl_unused":
        unused_list = [n["num"] for b in number_batches.values() for n in b["numbers"]]
        if not unused_list:
            answer_callback(call["id"], "❌ No unused numbers found!", show_alert=True)
            return
        content = "\n".join(unused_list).encode('utf-8')
        send_document(chat_id, "unused_numbers.txt", content)
        answer_callback(call["id"])

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5258513401784573443", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5431757002227326599", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5460978422111021593", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⚡ <i>Loading data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if sub == "top_refs":
                title, field, limit, icon = "TOP 5 REFERRERS", "total_refers", 5, PEM.get('user', '👥')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')
                ws = db.collection('withdrawals').order_by('timestamp', direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for w in ws:
                    d = w.to_dict()
                    s = str(d.get('status','Pending')).lower()
                    stat_icon = PEM.get('ok','✅') if s in ["approved","success"] else PEM.get('no','❌') if s=="rejected" else "⏳"
                    uid = d.get('user_id','User')
                    p = "└" if count == limit else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{d.get('amount',0)}{get_currency_sym()}</b> {stat_icon}\n"
                    count += 1
                if not res_txt: res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5258216851472654189", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data in ["test_all_panels", "test_all_panels_refresh"]:
        # 🧪 Test All Panels — ping every panel and show status
        from datetime import datetime as _tpdt
        panels = bot_settings.get("panels", [])
        if not panels:
            answer_callback(call["id"], "⚠️ No panels configured!", show_alert=True)
            return
        edit_message(chat_id, msg_id, render_body_text("⚡ <b>Panel test in progress — stand by...</b>"))

        def _run_all_tests():
            results = []
            for _idx, _p in enumerate(panels):
                _name = _p.get("name", f"Panel {_idx}")
                _ptype = _p.get("type", "API Panel")
                try:
                    if _ptype == "Auto Captcha Panel":
                        _sess = panel_sessions.get(_idx)
                        if not _sess:
                            _ok = attempt_auto_login(_p, _idx)
                            _sess = panel_sessions.get(_idx) if _ok else None
                        if not _sess:
                            results.append(f"🔴 <b>{html.escape(_name)}</b> — Login Failed")
                            continue
                        _login_url = _p.get("login_url", "").strip()
                        if not _login_url.startswith("http"): _login_url = "http://" + _login_url
                        _tc_base = _login_url.split("/login")[0].strip()
                        _check = _p.get("msg_link") or f"{_tc_base}/client/SMSCDRStats"
                        _parsed, _ = fetch_cpt_panel_cdrs(_p, _sess, _check)
                        results.append(f"🟢 <b>{html.escape(_name)}</b> — ✅ {len(_parsed)} record(s)")
                    elif _ptype == "Web Login Panel":
                        _sess = panel_sessions.get(_idx)
                        if _sess:
                            results.append(f"🟢 <b>{html.escape(_name)}</b> — Web Logged In ({_p.get('login_status','?')})")
                        else:
                            results.append(f"🔴 <b>{html.escape(_name)}</b> — Not Logged In")
                    else:
                        _full_url = _p.get("full_api_url", "").strip()
                        _url = _p.get("api_url", "").strip()
                        _token = _p.get("token", "").strip()
                        if not _full_url and not _url:
                            results.append(f"⚠️ <b>{html.escape(_name)}</b> — No URL configured")
                            continue
                        _try_urls = [_full_url] if _full_url else []
                        if not _full_url:
                            _sep = '&' if '?' in _url else '?'
                            _try_urls = [f"{_url}{_sep}token={_token}", f"{_url}{_sep}key={_token}&start=0"]
                        _ok = False
                        for _tu in _try_urls:
                            try:
                                _r = requests.get(_tu, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                                _parsed = parse_panel_response(_r.text, _p)
                                if _parsed:
                                    results.append(f"🟢 <b>{html.escape(_name)}</b> — ✅ {len(_parsed)} record(s)")
                                    _ok = True; break
                            except Exception as _te:
                                continue
                        if not _ok:
                            results.append(f"🔴 <b>{html.escape(_name)}</b> — ❌ No response / no data")
                except Exception as _ex:
                    results.append(f"⚠️ <b>{html.escape(_name)}</b> — Error: {html.escape(str(_ex)[:80])}")

            _now_str = _tpdt.now().strftime("%H:%M:%S")
            _txt = (
                "━━━━━━━━━━━━━━━\n"
                "🧪 <b>TEST ALL PANELS RESULT</b>\n"
                "━━━━━━━━━━━━━━━\n"
                + "\n".join(results) + "\n"
                "━━━━━━━━━━━━━━━\n"
                f"<i>Tested at {_now_str}</i>"
            )
            _kb = [
                [{"text": "🔄 Re-Test", "callback_data": "test_all_panels_refresh", "style": "success"},
                 {"text": "📊 Dashboard", "callback_data": "panel_dashboard", "style": "primary"}],
                [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
            ]
            edit_message(chat_id, msg_id, render_body_text(_txt), reply_markup={"inline_keyboard": _kb})

        threading.Thread(target=_run_all_tests, daemon=True).start()

    elif data in ["manage_bot_brand", "save_bot_brand_off"]:
        # 🤖 Bot Branding — custom footer in OTP messages
        if data == "save_bot_brand_off":
            bot_settings["bot_brand_footer"] = ""
            save_db()
            answer_callback(call["id"], "✅ Footer disabled!", show_alert=True)
        cur_footer = bot_settings.get("bot_brand_footer", "")
        _brand_txt = (
            "🤖 <b>Bot Branding / OTP Footer</b>\n"
            "━━━━━━━━━━━━━━━\n"
            f"<b>Current Footer:</b>\n"
            f"<code>{html.escape(cur_footer) if cur_footer else '(None — disabled)'}</code>\n\n"
            "This text is appended to every OTP message sent to users.\n"
            "<i>Example: @YourBotName | Fast OTP Service</i>\n\n"
            "Send new footer text to change it."
        )
        _bkb = [
            [{"text": "✏️ Change Footer", "callback_data": "set_bot_brand_footer", "style": "success"}],
            [{"text": "🗑 Disable Footer", "callback_data": "save_bot_brand_off", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(_brand_txt), reply_markup={"inline_keyboard": _bkb})

    elif data == "set_bot_brand_footer":
        user_states[chat_id] = "wait_for_bot_brand_footer"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            "✏️ <b>Send New OTP Footer Text:</b>\n\n"
            "Example: <code>⚡ @YourBotName — Fast OTP Service</code>\n\n"
            "<i>Max 100 characters. This will appear at the bottom of every OTP message.</i>"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_bot_brand", "style": "danger"}]]})

    elif data in ["panel_dashboard", "panel_dashboard_refresh"]:
        # 📊 Panel Live Dashboard — shows all panels' real-time status
        from datetime import datetime as _pdt
        panels = bot_settings.get("panels", [])
        voltx_keys = bot_settings.get("voltx_keys", [])
        zenex_keys = bot_settings.get("zenex_keys", [])
        yehub_keys = bot_settings.get("yehub_keys", [])
        nexusx_keys = bot_settings.get("nexusx_keys", [])
        numpanel_svcs = bot_settings.get("numpanel_services", {})
        fastx_keys = bot_settings.get("fastx_keys", [])
        nexaotp_keys = bot_settings.get("nexaotp_keys", [])
        xeron_keys = bot_settings.get("xeron_keys", [])
        stex_keys = bot_settings.get("stex_keys", [])

        # Count total unused numbers in stock
        total_stock = sum(len(b["numbers"]) for b in number_batches.values())

        txt = (
            "━━━━━━━━━━━━━━━\n"
            f"📊 <b>PANEL LIVE DASHBOARD</b>\n"
            "━━━━━━━━━━━━━━━\n"
            f"🗂 <b>Total Panels:</b> {len(panels)}\n"
            f"📦 <b>Numbers In Stock:</b> {total_stock}\n"
            f"📈 <b>Total Assigned (session):</b> {total_assigned_stats}\n"
            "━━━━━━━━━━━━━━━\n"
            "<b>🔌 API Providers:</b>\n"
        )

        # API-based providers
        api_rows = [
            ("StexSMS", len(stex_keys), bot_settings.get("stex_services", {})),
            ("Voltx", len(voltx_keys), bot_settings.get("voltx_services", {})),
            ("Zenex", len(zenex_keys), bot_settings.get("zenex_services", {})),
            ("YEHUB", len(yehub_keys), bot_settings.get("yehub_services", {})),
            ("NEXUS2.0", len(nexusx_keys), bot_settings.get("nexusx_services", {})),
            ("FASTX", len(fastx_keys), bot_settings.get("fastx_services", {})),
            ("NexaOTP", len(nexaotp_keys), bot_settings.get("nexaotp_services", {})),
            ("MINO SMS", len(xeron_keys), bot_settings.get("xeron_services", {})),
        ]
        for _name, _keys, _svcs in api_rows:
            if _keys > 0 or _svcs:
                _icon = "🟢" if _keys > 0 else "🔴"
                _svc_count = len(_svcs)
                txt += f"├ {_icon} <b>{_name}</b> — {_keys} key(s), {_svc_count} service(s)\n"

        # NumPanel
        if numpanel_svcs:
            txt += f"├ 🟢 <b>NumPanel</b> — {len(numpanel_svcs)} service(s)\n"

        txt += "━━━━━━━━━━━━━━━\n<b>🖥 Panel Providers:</b>\n"

        # Panel-based providers
        on_count = 0
        off_count = 0
        for _p in panels:
            _st = _p.get("status", "OFF")
            _icon = "🟢" if _st == "ON" else "🔴"
            _ptype = _p.get("type", "API Panel")
            _login_st = _p.get("login_status", "")
            _login_info = f" | <i>{_login_st}</i>" if _login_st else ""
            txt += f"├ {_icon} <b>{_p['name']}</b> ({_ptype}){_login_info}\n"
            if _st == "ON": on_count += 1
            else: off_count += 1

        if not panels:
            txt += "└ <i>No panels configured.</i>\n"

        now_str = _pdt.now().strftime("%H:%M:%S")
        txt += (
            "━━━━━━━━━━━━━━━\n"
            f"🟢 ON: {on_count}  🔴 OFF: {off_count}\n"
            f"<i>Last updated: {now_str}</i>\n"
            "━━━━━━━━━━━━━━━"
        )

        kb = [
            [{"text": "🔄 Refresh", "icon_custom_emoji_id": "5258216851472654189", "callback_data": "panel_dashboard_refresh", "style": "success"},
             {"text": "⚙️ Manage Panels", "icon_custom_emoji_id": "5429151133899695790", "callback_data": "manage_panels", "style": "primary"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data == "back_to_admin":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, get_admin_text(), reply_markup=admin_panel_keyboard())
        
    elif data == "system_settings":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())

    elif data.startswith("backup_"):
        if chat_id not in bot_settings.get("admins", [OWNER_ID]):
            answer_callback(call["id"], "Admin access required.", show_alert=True)
            return
        if data == "backup_control":
            edit_message(
                chat_id,
                msg_id,
                render_body_text(
                    "💾 <b>BACKUP & RESTORE</b>\n\n"
                    "Download a complete bot settings/local-data snapshot, or upload a "
                    "<code>.json</code> backup to restore it.\n\n"
                    "⚠️ The backup contains API keys. Keep the file private.\n"
                    "A safety copy is created automatically before every restore."
                ),
                reply_markup={"inline_keyboard": [
                    [{"text": "Download Backup", "icon_custom_emoji_id": "5257965810634202885", "callback_data": "backup_download", "style": "success"}],
                    [{"text": "Restore from File", "icon_custom_emoji_id": "5431757002227326599", "callback_data": "backup_restore", "style": "primary"}],
                    [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}],
                ]},
            )
        elif data == "backup_download":
            send_bot_backup(chat_id)
        elif data == "backup_restore":
            user_states[chat_id] = "wait_for_backup_restore"
            temp_data[chat_id] = {"msg_id": msg_id}
            edit_message(
                chat_id,
                msg_id,
                render_body_text(
                    "📤 <b>RESTORE BACKUP</b>\n\n"
                    "Send the downloaded <code>.json</code> backup file here.\n"
                    "The current state will be saved first as a safety backup.\n\n"
                    "Send <code>/cancel</code> to stop."
                ),
                reply_markup={"inline_keyboard": [[
                    {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "backup_cancel", "style": "danger"}
                ]]},
            )
        elif data == "backup_cancel":
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            edit_message(
                chat_id,
                msg_id,
                render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"),
                reply_markup=system_settings_keyboard(),
            )

    # ⚡ Daily Report ON/OFF toggle
    elif data == "toggle_daily_report":
        bot_settings["daily_report_on"] = not bot_settings.get("daily_report_on", True)
        save_db()
        state = "ON ✅" if bot_settings["daily_report_on"] else "OFF ❌"
        answer_callback(call["id"], f"Daily Report: {state}", show_alert=False)
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())

    elif data == "set_report_time":
        user_states[chat_id] = "wait_for_report_time"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            "◈━━━━━━━━━━━━━━━◈\n"
            "⏰ <b>SET DAILY REPORT TIME</b>\n"
            "◈━━━━━━━━━━━━━━━◈\n"
            "📝 Send time in <b>HH:MM</b> format (24-hour)\n"
            "━━━━━━━━━━━━━━━\n"
            "<b>Examples:</b>\n"
            "▸ <code>00:00</code> — Midnight\n"
            "▸ <code>09:00</code> — 9 AM\n"
            "▸ <code>21:30</code> — 9:30 PM\n"
            "━━━━━━━━━━━━━━━\n"
            f"Current: <b>{bot_settings.get('daily_report_hour',0):02d}:{bot_settings.get('daily_report_minute',0):02d}</b>"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "set_report_interval":
        user_states[chat_id] = "wait_for_report_interval"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            "◈━━━━━━━━━━━━━━━◈\n"
            "📊 <b>SET REPORT INTERVAL</b>\n"
            "◈━━━━━━━━━━━━━━━◈\n"
            "📝 Send interval in <b>hours</b> (1–24)\n"
            "━━━━━━━━━━━━━━━\n"
            "<b>Examples:</b>\n"
            "▸ <code>2</code> — Every 2 hours\n"
            "▸ <code>4</code> — Every 4 hours (recommended)\n"
            "▸ <code>12</code> — Twice daily\n"
            "▸ <code>24</code> — Once daily\n"
            "━━━━━━━━━━━━━━━\n"
            f"Current: Every <b>{bot_settings.get('report_interval_hours',4)}h</b>"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "stex_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())

    elif data == "add_stex_key":
        user_states[chat_id] = "wait_for_add_stex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new StexSMS API Key (e.g. nxa_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}]]})

    elif data == "view_stex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("stex_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_stexkey_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select StexSMS Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_stexkey_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("stex_keys", [])):
            del bot_settings["stex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ StexSMS Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_stex_keys", "id": call["id"]})

    elif data == "stex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_sc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_search_country":
        user_states[chat_id] = "wait_for_add_sc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Country Code (e.g. 880 or 92):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_search_country", "style": "danger"}]]})

    elif data.startswith("del_sc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("search_countries", [])):
            del bot_settings["search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Country Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "stex_search_country", "id": call["id"]})

    elif data.startswith("console_services_"):
        _console_provider = data[len("console_services_"):]
        _console_info = _CONSOLE_SERVICE_PROVIDER_SETTINGS.get(_console_provider)
        if _console_info:
            _console_name = _console_info[0]
            _console_services = sorted(
                bot_settings.get(_console_info[1], {}).keys(),
                key=lambda s: str(s).lower()
            )
            edit_message(
                chat_id, msg_id,
                render_body_text(
                    f"🎛 <b>{_console_name} Console OTP Services</b>\n\n"
                    "শুধু ON করা service-এর OTP forward group-এ যাবে.\n"
                    "নতুন service default ভাবে ON থাকবে."
                ),
                reply_markup=console_forward_services_keyboard(_console_provider)
            )
        else:
            answer_callback(call["id"], "⚠️ Unknown console provider.", show_alert=True)

    elif data.startswith("console_svc_toggle_"):
        _toggle_rest = data[len("console_svc_toggle_"):]
        if "_" in _toggle_rest:
            _console_provider, _encoded_service = _toggle_rest.split("_", 1)
            _console_info = _CONSOLE_SERVICE_PROVIDER_SETTINGS.get(_console_provider)
            if _console_info:
                _service_name = unquote(_encoded_service)
                _provider_settings = bot_settings.setdefault(
                    "console_forward_services", {}
                ).setdefault(_console_provider, {})
                _existing_key = next(
                    (
                        key for key in _provider_settings
                        if _console_service_norm(key) == _console_service_norm(_service_name)
                    ),
                    _service_name
                )
                _was_enabled = console_forward_service_enabled(
                    _console_provider, _service_name
                )
                _provider_settings[_existing_key] = not _was_enabled
                save_db()
                answer_callback(
                    call["id"],
                    f"✅ {_service_name}: {'ON' if not _was_enabled else 'OFF'}",
                    show_alert=False
                )
                edit_message(
                    chat_id, msg_id,
                    render_body_text(
                        f"🎛 <b>{_console_info[0]} Console OTP Services</b>\n\n"
                        "শুধু ON করা service-এর OTP forward group-এ যাবে."
                    ),
                    reply_markup=console_forward_services_keyboard(_console_provider)
                )

    elif data == "manage_stex_srv":
        kb = []
        srvs = bot_settings.get("stex_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "nx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("📦 <b>StexSMS Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "nx_add_srv":
        user_states[chat_id] = "wait_nx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("nx_srv_"):
        srv = data.replace("nx_srv_", "")
        kb = []
        countries = bot_settings["stex_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_stex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nx_add_cnt_"):
        srv = data.replace("nx_add_cnt_", "")
        user_states[chat_id] = "wait_nx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("nx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["stex_services"][srv].get(cnt, [])
        
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"nx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nx_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"nx_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>StexSMS | {srv} → {cnt}</b>\n\n📊 <b>Total Ranges:</b> {len(ranges)}\n💸 <b>Reward:</b> {cur_reward} {get_currency_sym()}\n<i>Click a range to delete, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_nx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 88017):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("nx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["stex_services"].get(srv, {}).get(cnt, []):
            bot_settings["stex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("nx_del_srv_"):
        srv = data.replace("nx_del_srv_", "")
        if srv in bot_settings["stex_services"]: del bot_settings["stex_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_stex_srv", "id": call["id"]})

    elif data.startswith("nx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["stex_services"].get(srv, {}): del bot_settings["stex_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_srv_{srv}", "id": call["id"]})

    elif data.startswith("nx_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_nx_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 for global default:"), reply_markup=get_cancel_kb())

    elif data == "voltx_control":
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())

    elif data == "toggle_stex_auto":
        bot_settings["stex_auto"] = not bot_settings.get("stex_auto", False)
        if not bot_settings["stex_auto"]:
            # Auto Range turned OFF → wipe all auto-added services and search countries immediately
            bot_settings["stex_services"] = {}
            bot_settings["stex_search_countries"] = []
        else:
            # Auto Range turned ON → trigger immediate sync (within next loop ~10s)
            _auto_force_sync["stex"] = True
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"📡 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())
        answer_callback(call["id"], f"✅ StexSMS Auto Range is now {'ON' if bot_settings['stex_auto'] else 'OFF'}!", show_alert=False)

    elif data == "toggle_stex_console_fwd":
        bot_settings["stex_console_forward"] = not bot_settings.get("stex_console_forward", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"📡 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())
        answer_callback(call["id"], f"✅ StexSMS Console Forward is now {'ON' if bot_settings['stex_console_forward'] else 'OFF'}!", show_alert=False)

    elif data == "toggle_voltx_console_fwd":
        bot_settings["voltx_console_forward"] = not bot_settings.get("voltx_console_forward", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())
        answer_callback(call["id"], f"✅ Voltx Console Forward is now {'ON' if bot_settings['voltx_console_forward'] else 'OFF'}!", show_alert=False)

    elif data == "toggle_voltx_auto":
        bot_settings["voltx_auto"] = not bot_settings.get("voltx_auto", False)
        if not bot_settings["voltx_auto"]:
            # Auto Range turned OFF → wipe all auto-added services and search countries immediately
            bot_settings["voltx_services"] = {}
            bot_settings["voltx_search_countries"] = []
        else:
            # Auto Range turned ON → trigger immediate sync (within next loop ~10s)
            _auto_force_sync["voltx"] = True
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())
        answer_callback(call["id"], f"✅ Voltx Auto Range is now {'ON' if bot_settings['voltx_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_voltx_key":
        user_states[chat_id] = "wait_for_add_voltx_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Voltx API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}]]})

    elif data == "view_voltx_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("voltx_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_vtx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Voltx Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_vtx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_keys", [])):
            del bot_settings["voltx_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_voltx_keys", "id": call["id"]})

    elif data == "voltx_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("voltx_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_vsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_voltx_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Voltx Allowed Ranges:</b>\nOnly these ranges/codes will be allowed in Voltx Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_voltx_search_country":
        user_states[chat_id] = "wait_for_add_vsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Voltx Range Code (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_search_country", "style": "danger"}]]})

    elif data.startswith("del_vsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_search_countries", [])):
            del bot_settings["voltx_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "voltx_search_country", "id": call["id"]})

    elif data == "manage_voltx_srv":
        kb = []
        srvs = bot_settings.get("voltx_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "vx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("⚡ <b>Voltx Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "vx_add_srv":
        user_states[chat_id] = "wait_vx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("vx_srv_"):
        srv = data.replace("vx_srv_", "")
        kb = []
        countries = bot_settings["voltx_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"vx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"vx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_voltx_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("vx_add_cnt_"):
        srv = data.replace("vx_add_cnt_", "")
        user_states[chat_id] = "wait_vx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("vx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["voltx_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"vx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"vx_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"vx_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"vx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Voltx | {srv} → {cnt}</b>\n\n📊 <b>Total Ranges:</b> {len(ranges)}\n💸 <b>Reward:</b> {cur_reward} {get_currency_sym()}\n<i>Click a range to delete, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("vx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_vx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("vx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["voltx_services"].get(srv, {}).get(cnt, []):
            bot_settings["voltx_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("vx_del_srv_"):
        srv = data.replace("vx_del_srv_", "")
        if srv in bot_settings["voltx_services"]: del bot_settings["voltx_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_voltx_srv", "id": call["id"]})

    elif data.startswith("vx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["voltx_services"].get(srv, {}): del bot_settings["voltx_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_srv_{srv}", "id": call["id"]})

    
    elif data.startswith("vx_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_vx_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
        answer_callback(call["id"])
    elif data == "zenex_control":
        edit_message(chat_id, msg_id, render_body_text(f"🔷 <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())

    elif data == "toggle_zenex_auto":
        bot_settings["zenex_auto"] = not bot_settings.get("zenex_auto", False)
        if not bot_settings["zenex_auto"]:
            # Auto Range turned OFF → wipe all auto-added services and search countries immediately
            bot_settings["zenex_services"] = {}
            bot_settings["zenex_search_countries"] = []
        else:
            # Auto Range turned ON → trigger immediate sync (within next loop ~15s)
            _auto_force_sync["zenex"] = True
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())
        answer_callback(call["id"], f"✅ Zenex Auto Range is now {'ON' if bot_settings['zenex_auto'] else 'OFF'}!", show_alert=False)

    elif data == "toggle_zenex_console_fwd":
        bot_settings["zenex_console_forward"] = not bot_settings.get("zenex_console_forward", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())
        answer_callback(call["id"], f"✅ Zenex Console Forward is now {'ON' if bot_settings['zenex_console_forward'] else 'OFF'}!", show_alert=False)

    elif data == "toggle_zenex_random_otp":
        bot_settings["zenex_random_otp"] = not bot_settings.get("zenex_random_otp", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())
        answer_callback(call["id"], f"✅ Zenex Random OTP is now {'ON' if bot_settings['zenex_random_otp'] else 'OFF'}!", show_alert=False)

    # ─── YEHUB Auto Range / Console Forward toggles ───────────────────────────
    elif data == "toggle_yehub_auto":
        bot_settings["yehub_auto"] = not bot_settings.get("yehub_auto", False)
        if not bot_settings["yehub_auto"]:
            # Auto Range turned OFF → wipe all auto-added services and search countries immediately
            bot_settings["yehub_services"] = {}
            bot_settings["yehub_search_countries"] = []
        else:
            # Auto Range turned ON → trigger immediate sync (within next loop ~15s)
            _auto_force_sync["yehub"] = True
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>YEHUB Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('yehub_keys', []))}\nManage your YEHUB API Keys below:"), reply_markup=yehub_control_keyboard())
        answer_callback(call["id"], f"✅ YEHUB Auto Range is now {'ON' if bot_settings['yehub_auto'] else 'OFF'}!", show_alert=False)

    elif data == "toggle_yehub_console_fwd":
        bot_settings["yehub_console_forward"] = not bot_settings.get("yehub_console_forward", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>YEHUB Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('yehub_keys', []))}\nManage your YEHUB API Keys below:"), reply_markup=yehub_control_keyboard())
        answer_callback(call["id"], f"✅ YEHUB Console Forward is now {'ON' if bot_settings['yehub_console_forward'] else 'OFF'}!", show_alert=False)
    # ─────────────────────────────────────────────────────────────────────────

    elif data == "add_zenex_key":
        user_states[chat_id] = "wait_for_add_zenex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Zenex API Key (e.g. ZNX_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}]]})

    elif data == "view_zenex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("zenex_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_znx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Zenex Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_znx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_keys", [])):
            del bot_settings["zenex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_zenex_keys", "id": call["id"]})

    elif data == "zenex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("zenex_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_znxsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_znx_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Zenex Allowed Ranges:</b>\nOnly these ranges/codes will be allowed in Zenex Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_znx_sc":
        user_states[chat_id] = "wait_for_add_znxsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Zenex Range Code (e.g. 880):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_search_country", "style": "danger"}]]})

    elif data.startswith("del_znxsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_search_countries", [])):
            del bot_settings["zenex_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "zenex_search_country", "id": call["id"]})

    elif data == "manage_zenex_srv":
        kb = []
        srvs = bot_settings.get("zenex_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"znx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "znx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🔷 <b>Zenex Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "znx_add_srv":
        user_states[chat_id] = "wait_znx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("znx_srv_"):
        srv = data.replace("znx_srv_", "")
        kb = []
        countries = bot_settings["zenex_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"znx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"znx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"znx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_zenex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("znx_add_cnt_"):
        srv = data.replace("znx_add_cnt_", "")
        user_states[chat_id] = "wait_znx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("znx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["zenex_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"znx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"znx_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"znx_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"znx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"znx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Zenex | {srv} → {cnt}</b>\n\n📊 <b>Total Ranges:</b> {len(ranges)}\n💸 <b>Reward:</b> {cur_reward} {get_currency_sym()}\n<i>Click a range to delete, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("znx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_znx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 880):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"znx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("znx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["zenex_services"].get(srv, {}).get(cnt, []):
            bot_settings["zenex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"znx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("znx_del_srv_"):
        srv = data.replace("znx_del_srv_", "")
        if srv in bot_settings["zenex_services"]: del bot_settings["zenex_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_zenex_srv", "id": call["id"]})

    elif data.startswith("znx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["zenex_services"].get(srv, {}): del bot_settings["zenex_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"znx_srv_{srv}", "id": call["id"]})


    elif data.startswith("znx_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_znx_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
    # ==================== YEHUB PANEL ====================
    elif data == "yehub_control":
        edit_message(chat_id, msg_id, render_body_text(f"🟡 <b>YEHUB Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('yehub_keys', []))}\nManage your YEHUB API Keys below:"), reply_markup=yehub_control_keyboard())

    elif data == "add_yehub_key":
        user_states[chat_id] = "wait_for_add_yehub_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new YEHUB API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yehub_control", "style": "danger"}]]})

    elif data == "view_yehub_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("yehub_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_yhb_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yehub_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select YEHUB Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_yhb_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("yehub_keys", [])):
            del bot_settings["yehub_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ YEHUB Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_yehub_keys", "id": call["id"]})

    elif data == "yehub_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("yehub_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_yhbsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_yhb_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yehub_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>YEHUB Allowed Ranges:</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "add_yhb_sc":
        user_states[chat_id] = "wait_for_add_yhbsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the YEHUB Range Code (e.g. 880):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yehub_search_country", "style": "danger"}]]})

    elif data.startswith("del_yhbsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("yehub_search_countries", [])):
            del bot_settings["yehub_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ YEHUB Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "yehub_search_country", "id": call["id"]})

    elif data == "manage_yehub_srv":
        kb = []
        srvs = bot_settings.get("yehub_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"yhb_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "yhb_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yehub_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🟡 <b>YEHUB Services Manager</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "yhb_add_srv":
        user_states[chat_id] = "wait_yhb_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("yhb_srv_"):
        srv = data.replace("yhb_srv_", "")
        kb = []
        countries = bot_settings["yehub_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"yhb_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"yhb_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"yhb_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_yehub_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>YEHUB Service: {srv}</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("yhb_add_cnt_"):
        srv = data.replace("yhb_add_cnt_", "")
        user_states[chat_id] = "wait_yhb_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())

    elif data.startswith("yhb_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["yehub_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"yhb_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"yhb_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"yhb_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"yhb_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"yhb_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>YEHUB | {srv} → {cnt}</b>\n📊 Ranges: {len(ranges)} | 💸 Reward: {cur_reward} {get_currency_sym()}"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("yhb_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_yhb_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send Range ID for <b>{cnt}</b>:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"yhb_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("yhb_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["yehub_services"].get(srv, {}).get(cnt, []):
            bot_settings["yehub_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"yhb_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("yhb_del_srv_"):
        srv = data.replace("yhb_del_srv_", "")
        if srv in bot_settings["yehub_services"]: del bot_settings["yehub_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_yehub_srv", "id": call["id"]})

    elif data.startswith("yhb_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["yehub_services"].get(srv, {}): del bot_settings["yehub_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"yhb_srv_{srv}", "id": call["id"]})


    elif data.startswith("yhb_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_yhb_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
    # ==================== NEXUS2.0 PANEL ====================
    elif data == "nexusx_control":
        edit_message(chat_id, msg_id, render_body_text(f"🔵 <b>NEXUS2.0 Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('nexusx_keys', []))}\nManage your NEXUS2.0 API Keys below:"), reply_markup=nexusx_control_keyboard())

    elif data == "add_nexusx_key":
        user_states[chat_id] = "wait_for_add_nexusx_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new NEXUS2.0 API Key (nx_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexusx_control", "style": "danger"}]]})

    elif data == "view_nexusx_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("nexusx_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nxs_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexusx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select NEXUS2.0 Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_nxs_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("nexusx_keys", [])):
            del bot_settings["nexusx_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ NEXUS2.0 Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_nexusx_keys", "id": call["id"]})

    elif data == "nexusx_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("nexusx_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nxssc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_nxs_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexusx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>NEXUS2.0 Allowed Ranges:</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "add_nxs_sc":
        user_states[chat_id] = "wait_for_add_nxssc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the NEXUS2.0 Range Code:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexusx_search_country", "style": "danger"}]]})

    elif data.startswith("del_nxssc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("nexusx_search_countries", [])):
            del bot_settings["nexusx_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ NEXUS2.0 Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "nexusx_search_country", "id": call["id"]})

    elif data == "manage_nexusx_srv":
        kb = []
        srvs = bot_settings.get("nexusx_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nxs_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "nxs_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexusx_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🔵 <b>NEXUS2.0 Services Manager</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "nxs_add_srv":
        user_states[chat_id] = "wait_nxs_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name:"), reply_markup=get_cancel_kb())

    elif data.startswith("nxs_srv_"):
        srv = data.replace("nxs_srv_", "")
        kb = []
        countries = bot_settings["nexusx_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nxs_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nxs_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nxs_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_nexusx_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>NEXUS2.0 Service: {srv}</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nxs_add_cnt_"):
        srv = data.replace("nxs_add_cnt_", "")
        user_states[chat_id] = "wait_nxs_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())

    elif data.startswith("nxs_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["nexusx_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"nxs_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nxs_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"nxs_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nxs_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nxs_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>NexusX | {srv} → {cnt}</b>\n📊 Ranges: {len(ranges)} | 💸 Reward: {cur_reward} {get_currency_sym()}"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nxs_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_nxs_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send Range for <b>{cnt}</b>:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nxs_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("nxs_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["nexusx_services"].get(srv, {}).get(cnt, []):
            bot_settings["nexusx_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nxs_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("nxs_del_srv_"):
        srv = data.replace("nxs_del_srv_", "")
        if srv in bot_settings["nexusx_services"]: del bot_settings["nexusx_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_nexusx_srv", "id": call["id"]})

    elif data.startswith("nxs_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["nexusx_services"].get(srv, {}): del bot_settings["nexusx_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nxs_srv_{srv}", "id": call["id"]})


    elif data.startswith("nxs_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_nxs_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
    # ==================== NUMBERPANEL PANEL ====================
    elif data == "numpanel_control":
        pub_status = "🟢 ON" if bot_settings.get("numpanel_public_forward") else "🔴 OFF"
        manual_count = len(bot_settings.get("numpanel_manual_numbers", []))
        edit_message(chat_id, msg_id, render_body_text(
            f"🟠 <b>NumberPanel Control Panel</b>\n\n"
            f"🔑 API Keys: {len(bot_settings.get('numpanel_keys', []))}\n"
            f"📱 Manual Numbers: {manual_count}\n"
            f"📡 Public OTP Forward: {pub_status}\n\n"
            f"<i>Public Forward = sends ALL panel OTPs to fw_groups (no auth needed)\nManual Numbers = add your own numbers to monitor</i>"
        ), reply_markup=numpanel_control_keyboard())

    elif data == "add_numpanel_key":
        user_states[chat_id] = "wait_for_add_numpanel_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new NumberPanel API Key (np_live_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_control", "style": "danger"}]]})

    elif data == "view_numpanel_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("numpanel_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nmp_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select NumberPanel Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_nmp_") and not data.startswith("del_nmp_manual_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("numpanel_keys", [])):
            del bot_settings["numpanel_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ NumberPanel Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_numpanel_keys", "id": call["id"]})

    elif data == "numpanel_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("numpanel_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nmpsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_nmp_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>NumberPanel Allowed Ranges:</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "add_nmp_sc":
        user_states[chat_id] = "wait_for_add_nmpsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the NumberPanel Range Code:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_search_country", "style": "danger"}]]})

    elif data.startswith("del_nmpsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("numpanel_search_countries", [])):
            del bot_settings["numpanel_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ NumberPanel Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "numpanel_search_country", "id": call["id"]})

    elif data == "manage_numpanel_srv":
        kb = []
        srvs = bot_settings.get("numpanel_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            cnt_list = srvs[srv] if isinstance(srvs[srv], list) else list(srvs[srv].keys())
            kb.append([{"text": f"{srv} ({len(cnt_list)} countries)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nmp_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "nmp_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text(
            "🟠 <b>NumberPanel Services Manager</b>\n\n"
            "<i>ℹ️ NumPanel mein koi range nahi hoti.\n"
            "Sirf service + country select karo — bot API se number le lega.\n"
            "Use Fetch Services from API to auto-add countries.</i>"
        ), reply_markup={"inline_keyboard": kb})

    elif data == "nmp_add_srv":
        user_states[chat_id] = "wait_nmp_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. WHATSAPP):"), reply_markup=get_cancel_kb())

    elif data.startswith("nmp_srv_"):
        srv = data.replace("nmp_srv_", "")
        kb = []
        svc_data = bot_settings.get("numpanel_services", {}).get(srv, [])
        # Migrate old dict format to list on the fly
        if isinstance(svc_data, dict): svc_data = list(svc_data.keys())
        flags_db = bot_settings.get("premium_flags", {})
        for c in svc_data:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"🗑 {c}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nmp_del_cnt_{srv}_{c}", "style": "danger"}])
        kb.append([{"text": "➕ Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nmp_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "🗑 Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nmp_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_numpanel_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(
            f"📂 <b>NumberPanel — {srv}</b>\n\n"
            f"Enabled countries: {len(svc_data)}\n"
            f"<i>Click country to delete it. Add more below.</i>"
        ), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nmp_add_cnt_"):
        srv = data.replace("nmp_add_cnt_", "")
        user_states[chat_id] = "wait_nmp_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:\n\n<i>Example: Indonesia</i>"), reply_markup=get_cancel_kb())

    elif data.startswith("nmp_del_srv_"):
        srv = data.replace("nmp_del_srv_", "")
        if srv in bot_settings.get("numpanel_services", {}): del bot_settings["numpanel_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_numpanel_srv", "id": call["id"]})

    elif data.startswith("nmp_del_cnt_"):
        # Format: nmp_del_cnt_{srv}_{cnt}  (cnt may contain underscores — rejoin)
        parts = data.split("_", 4)
        srv = parts[3]
        cnt = parts[4] if len(parts) > 4 else ""
        svc_entry = bot_settings.get("numpanel_services", {}).get(srv, [])
        if isinstance(svc_entry, list) and cnt in svc_entry:
            svc_entry.remove(cnt)
            save_db()
            answer_callback(call["id"], f"✅ {cnt} removed!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nmp_srv_{srv}", "id": call["id"]})

    # --- NumPanel: Toggle Public OTP Forward ---
    elif data == "nmp_toggle_pub_fwd":
        current = bot_settings.get("numpanel_public_forward", False)
        bot_settings["numpanel_public_forward"] = not current
        save_db()
        status = "🟢 ON" if not current else "🔴 OFF"
        answer_callback(call["id"], f"Public OTP Forward: {status}", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "numpanel_control", "id": "internal"})

    # --- NumPanel: My Numbers (Manual Monitoring) ---
    elif data == "nmp_my_numbers":
        nums = bot_settings.get("numpanel_manual_numbers", [])
        kb = []
        for idx, n in enumerate(nums):
            kb.append([{"text": f"🗑 Delete +{n}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nmp_manual_{idx}", "style": "danger"}])
        kb.append([{"text": "➕ Add Number", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_nmp_manual_num", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_control", "style": "primary"}])
        txt = (f"📱 <b>My Manual Numbers</b>\n\n"
               f"Yahan add karo apne numbers — jab bhi NumberPanel par in par OTP aayega, "
               f"bot automatically fw_groups mein forward kar dega.\n\n"
               f"Total: {len(nums)} numbers")
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data == "add_nmp_manual_num":
        user_states[chat_id] = "wait_nmp_manual_num"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            "📝 <b>Number(s) bhejo:</b>\n\n"
            "• Single number: <code>6288269202428</code>\n"
            "• Ya phir .txt / .csv file upload karo (bulk numbers)"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nmp_my_numbers", "style": "danger"}]]})

    elif data.startswith("del_nmp_manual_"):
        idx = int(data.replace("del_nmp_manual_", ""))
        nums = bot_settings.get("numpanel_manual_numbers", [])
        if 0 <= idx < len(nums):
            removed = nums[idx]
            del bot_settings["numpanel_manual_numbers"][idx]
            # Also remove from active monitoring
            if removed in numpanel_assigned_numbers:
                del numpanel_assigned_numbers[removed]
            save_db()
            answer_callback(call["id"], f"✅ +{removed} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "nmp_my_numbers", "id": call["id"]})

    # --- NumPanel: Fetch Services from API ---
    elif data == "nmp_fetch_services":
        try:
            res = requests.get(f"{NUMPANEL_BASE_URL}/api/services", timeout=10)
            svc_data = res.json()
            services_list = svc_data.get("services", [])
            if not services_list:
                answer_callback(call["id"], "❌ No services found or API error!", show_alert=True)
            else:
                kb = []
                for svc in services_list[:20]:  # max 20
                    srv_name = str(svc.get("name", "")).upper()
                    cnt_count = svc.get("count", "?")
                    if srv_name:
                        kb.append([{"text": f"{srv_name} ({cnt_count} numbers)", "icon_custom_emoji_id": "5258331647358540449", "callback_data": f"nmp_api_srv_{srv_name}", "style": "primary"}])
                kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "numpanel_control", "style": "primary"}])
                edit_message(chat_id, msg_id, render_body_text("🔄 <b>NumberPanel Services (Live)</b>\n\nClick a service to fetch countries:"), reply_markup={"inline_keyboard": kb})
        except Exception as e:
            answer_callback(call["id"], f"❌ API Error: {str(e)[:50]}", show_alert=True)

    elif data.startswith("nmp_api_srv_"):
        srv_name = data.replace("nmp_api_srv_", "")
        try:
            res = requests.get(f"{NUMPANEL_BASE_URL}/api/countries", params={"service": srv_name}, timeout=10)
            cnt_data = res.json()
            countries_list = cnt_data.get("countries", [])
            if not countries_list:
                answer_callback(call["id"], "❌ No countries found for this service!", show_alert=True)
            else:
                if "numpanel_services" not in bot_settings: bot_settings["numpanel_services"] = {}
                if srv_name not in bot_settings["numpanel_services"]: bot_settings["numpanel_services"][srv_name] = []
                svc_entry = bot_settings["numpanel_services"][srv_name]
                # Migrate old dict format to list
                if isinstance(svc_entry, dict):
                    bot_settings["numpanel_services"][srv_name] = list(svc_entry.keys())
                    svc_entry = bot_settings["numpanel_services"][srv_name]
                kb = []
                for c in countries_list[:40]:
                    cnt_name = str(c.get("name", ""))
                    cnt_count = c.get("count", "?")
                    if not cnt_name: continue
                    is_on = cnt_name in svc_entry
                    # Toggle button: green=ON (click to remove), grey=OFF (click to add)
                    btn_text = f"✅ {cnt_name} ({cnt_count})" if is_on else f"➕ {cnt_name} ({cnt_count})"
                    btn_style = "success" if is_on else "primary"
                    kb.append([{"text": btn_text, "callback_data": f"nmp_api_toggle_{srv_name}_{cnt_name}", "style": btn_style}])
                kb.append([{"text": "✅ Done", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_numpanel_srv", "style": "success"}])
                kb.append([{"text": "Back to Services", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nmp_fetch_services", "style": "primary"}])
                enabled = len(svc_entry)
                edit_message(chat_id, msg_id, render_body_text(
                    f"🌍 <b>{srv_name} — Countries</b>\n\n"
                    f"✅ = Enabled (click to disable)\n➕ = Disabled (click to enable)\n\n"
                    f"Enabled: {enabled}/{len(countries_list)}"
                ), reply_markup={"inline_keyboard": kb})
        except Exception as e:
            answer_callback(call["id"], f"❌ API Error: {str(e)[:50]}", show_alert=True)

    elif data.startswith("nmp_api_toggle_"):
        # Format: nmp_api_toggle_{srv}_{cnt}
        rest = data.replace("nmp_api_toggle_", "", 1)
        # srv_name could contain underscores — we stored all services uppercase so split carefully
        # srv is always uppercase with no spaces; country name may have spaces but not underscores
        # Use the known service names to split correctly
        srv_name = None
        cnt_name = None
        for s in bot_settings.get("numpanel_services", {}).keys():
            if rest.startswith(s + "_"):
                srv_name = s
                cnt_name = rest[len(s)+1:]
                break
        if not srv_name:
            # fallback: split on first underscore
            parts = rest.split("_", 1)
            srv_name, cnt_name = parts[0], parts[1] if len(parts) > 1 else ""
        if "numpanel_services" not in bot_settings: bot_settings["numpanel_services"] = {}
        if srv_name not in bot_settings["numpanel_services"]: bot_settings["numpanel_services"][srv_name] = []
        svc_entry = bot_settings["numpanel_services"][srv_name]
        if isinstance(svc_entry, dict):
            bot_settings["numpanel_services"][srv_name] = list(svc_entry.keys())
            svc_entry = bot_settings["numpanel_services"][srv_name]
        if cnt_name in svc_entry:
            svc_entry.remove(cnt_name)
            answer_callback(call["id"], f"❌ {cnt_name} disabled!", show_alert=False)
        else:
            svc_entry.append(cnt_name)
            answer_callback(call["id"], f"✅ {cnt_name} enabled!", show_alert=False)
        save_db()
        # Refresh the country toggle page
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nmp_api_srv_{srv_name}", "id": "internal"})

    # ==================== FASTXOTP PANEL ====================
    elif data == "fastx_control":
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>FASTXOTP Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('fastx_keys', []))}\nManage your FASTXOTP API Keys below:"), reply_markup=fastx_control_keyboard())

    elif data == "add_fastx_key":
        user_states[chat_id] = "wait_for_add_fastx_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new FASTXOTP API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fastx_control", "style": "danger"}]]})

    elif data == "view_fastx_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("fastx_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_fxt_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fastx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select FASTXOTP Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_fxt_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("fastx_keys", [])):
            del bot_settings["fastx_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ FASTXOTP Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_fastx_keys", "id": call["id"]})

    elif data == "fastx_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("fastx_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_fxtsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_fxt_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fastx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>FASTXOTP Allowed Ranges:</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "add_fxt_sc":
        user_states[chat_id] = "wait_for_add_fxtsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the FASTXOTP Range Code:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fastx_search_country", "style": "danger"}]]})

    elif data.startswith("del_fxtsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("fastx_search_countries", [])):
            del bot_settings["fastx_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ FASTXOTP Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "fastx_search_country", "id": call["id"]})

    elif data == "manage_fastx_srv":
        kb = []
        srvs = bot_settings.get("fastx_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"fxt_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "fxt_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fastx_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("⚡ <b>FASTXOTP Services Manager</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "fxt_add_srv":
        user_states[chat_id] = "wait_fxt_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name:"), reply_markup=get_cancel_kb())

    elif data.startswith("fxt_srv_"):
        srv = data.replace("fxt_srv_", "")
        kb = []
        countries = bot_settings["fastx_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"fxt_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"fxt_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"fxt_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fastx_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>FASTXOTP Service: {srv}</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("fxt_add_cnt_"):
        srv = data.replace("fxt_add_cnt_", "")
        user_states[chat_id] = "wait_fxt_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())

    elif data.startswith("fxt_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["fastx_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"fxt_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"fxt_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"fxt_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"fxt_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"fxt_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>FastXOTP | {srv} → {cnt}</b>\n📊 Ranges: {len(ranges)} | 💸 Reward: {cur_reward} {get_currency_sym()}"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("fxt_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_fxt_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send Range for <b>{cnt}</b> (format: 88017XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"fxt_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("fxt_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["fastx_services"].get(srv, {}).get(cnt, []):
            bot_settings["fastx_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"fxt_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("fxt_del_srv_"):
        srv = data.replace("fxt_del_srv_", "")
        if srv in bot_settings["fastx_services"]: del bot_settings["fastx_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_fastx_srv", "id": call["id"]})

    elif data.startswith("fxt_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["fastx_services"].get(srv, {}): del bot_settings["fastx_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"fxt_srv_{srv}", "id": call["id"]})


    elif data.startswith("fxt_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_fxt_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
    # ==================== NEXA OTP PANEL ====================
    elif data == "nexaotp_control":
        edit_message(chat_id, msg_id, render_body_text(f"🔮 <b>Nexa OTP Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('nexaotp_keys', []))}\nManage your Nexa OTP API Keys below:"), reply_markup=nexaotp_control_keyboard())

    elif data == "add_nexaotp_key":
        user_states[chat_id] = "wait_for_add_nexaotp_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Nexa OTP API Key (nxa_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexaotp_control", "style": "danger"}]]})

    elif data == "view_nexaotp_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("nexaotp_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nxa_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexaotp_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Nexa OTP Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_nxa_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("nexaotp_keys", [])):
            del bot_settings["nexaotp_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Nexa OTP Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_nexaotp_keys", "id": call["id"]})

    elif data == "nexaotp_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("nexaotp_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_nxasc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_nxa_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexaotp_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Nexa OTP Allowed Ranges:</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "add_nxa_sc":
        user_states[chat_id] = "wait_for_add_nxasc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Nexa OTP Range Code:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexaotp_search_country", "style": "danger"}]]})

    elif data.startswith("del_nxasc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("nexaotp_search_countries", [])):
            del bot_settings["nexaotp_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Nexa OTP Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "nexaotp_search_country", "id": call["id"]})

    elif data == "manage_nexaotp_srv":
        kb = []
        srvs = bot_settings.get("nexaotp_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nxa_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "nxa_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "nexaotp_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🔮 <b>Nexa OTP Services Manager</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "nxa_add_srv":
        user_states[chat_id] = "wait_nxa_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name:"), reply_markup=get_cancel_kb())

    elif data.startswith("nxa_srv_"):
        srv = data.replace("nxa_srv_", "")
        kb = []
        countries = bot_settings["nexaotp_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nxa_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nxa_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nxa_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_nexaotp_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Nexa OTP Service: {srv}</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nxa_add_cnt_"):
        srv = data.replace("nxa_add_cnt_", "")
        user_states[chat_id] = "wait_nxa_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())

    elif data.startswith("nxa_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["nexaotp_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"nxa_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"nxa_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"nxa_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"nxa_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nxa_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>NexaOTP | {srv} → {cnt}</b>\n📊 Ranges: {len(ranges)} | 💸 Reward: {cur_reward} {get_currency_sym()}"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nxa_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_nxa_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send Range/Country Code for <b>{cnt}</b>:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nxa_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("nxa_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["nexaotp_services"].get(srv, {}).get(cnt, []):
            bot_settings["nexaotp_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nxa_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("nxa_del_srv_"):
        srv = data.replace("nxa_del_srv_", "")
        if srv in bot_settings["nexaotp_services"]: del bot_settings["nexaotp_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_nexaotp_srv", "id": call["id"]})

    elif data.startswith("nxa_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["nexaotp_services"].get(srv, {}): del bot_settings["nexaotp_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nxa_srv_{srv}", "id": call["id"]})


    elif data.startswith("nxa_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_nxa_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
    # ==================== MINO SMS PANEL ====================
    elif data == "xeron_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>MINO SMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('xeron_keys', []))}\nManage your MINO SMS API Keys below:"), reply_markup=xeron_control_keyboard())

    elif data == "add_xeron_key":
        user_states[chat_id] = "wait_for_add_xeron_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new MINO SMS API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "xeron_control", "style": "danger"}]]})

    elif data == "view_xeron_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("xeron_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_xrn_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "xeron_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select MINO SMS Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_xrn_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("xeron_keys", [])):
            del bot_settings["xeron_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ MINO SMS Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_xeron_keys", "id": call["id"]})

    elif data == "xeron_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("xeron_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"del_xrnsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Range Code", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "add_xrn_sc", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "xeron_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>MINO SMS Allowed Ranges:</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "add_xrn_sc":
        user_states[chat_id] = "wait_for_add_xrnsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the MINO SMS Range Code:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "xeron_search_country", "style": "danger"}]]})

    elif data.startswith("del_xrnsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("xeron_search_countries", [])):
            del bot_settings["xeron_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ MINO SMS Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "xeron_search_country", "id": call["id"]})

    # ==================== IVASMS PANEL ====================
    elif data == "iva_control":
        edit_message(chat_id, msg_id, render_body_text(
            f"Total Panels: <b>{len(panels)}</b>\n\n"
            f"Format: <code>PanelName | cookie_string</code>\n"
        ), reply_markup={"inline_keyboard": [[{"text": "◄ Back", "callback_data": "back_to_admin", "style": "primary"}]]})

    elif data == "oc_control":
        edit_message(chat_id, msg_id, render_body_text(
            f"Total Panels: <b>{len(panels)}</b>\n\n"
            f"Format: <code>PanelName | email | password</code>\n"
            f"Custom URL: <code>PanelName | email | password | https://url.com</code>"
        ), reply_markup={"inline_keyboard": [[{"text": "◄ Back", "callback_data": "back_to_admin", "style": "primary"}]]})

    elif data == "sv_control":
        keys = bot_settings.setdefault("sv_keys", [])
        edit_message(chat_id, msg_id, render_body_text(
            f"\U0001f7e3 <b>SMS Valley Control Panel</b>\n\n"
            f"Total API Keys: <b>{len(keys)}</b>\n\n"
            f"<i>Add your SMS Valley API key to start receiving OTPs.</i>"
        ), reply_markup={"inline_keyboard": [[{"text": "◄ Back", "callback_data": "back_to_admin", "style": "primary"}]]})

    elif data == "add_sv_key":
        user_states[chat_id] = "wait_for_add_sv_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("\U0001f4dd Send your <b>SMS Valley API Key</b>:"), reply_markup={"inline_keyboard": [[{"text": "❌ Cancel", "callback_data": "sv_control", "style": "danger"}]]})

    elif data == "view_sv_keys":
        keys = bot_settings.setdefault("sv_keys", [])
        kb = []
        for idx2, key in enumerate(keys):
            safe = key[:14] + "..." if len(key) > 14 else key
            kb.append([{"text": f"\U0001f5d1 Delete: {safe}", "callback_data": f"del_sv_{idx2}", "style": "danger"}])
        kb.append([{"text": "◄ Back", "callback_data": "sv_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("\U0001f7e3 <b>SMS Valley API Keys:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_sv_"):
        keys = bot_settings.setdefault("sv_keys", [])
        idx2 = int(data.split("_")[2])
        if 0 <= idx2 < len(keys):
            del keys[idx2]; save_db()
            answer_callback(call["id"], "✅ SMS Valley Key Deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_sv_keys", "id": call["id"]})

    # ==================== SMS HADI PANEL ====================
    elif data == "sh_control":
        keys = bot_settings.setdefault("sh_keys", [])
        edit_message(chat_id, msg_id, render_body_text(
            f"\U0001f4e1 <b>SMS Hadi Control Panel</b>\n\n"
            f"Total Tokens: <b>{len(keys)}</b>\n\n"
            f"CR API: <code>http://147.135.212.197/crapi/had/viewstats</code>\n"
            f"<i>Enter your CR API token from your SMS Hadi manager.</i>"
        ), reply_markup={"inline_keyboard": [[{"text": "◄ Back", "callback_data": "back_to_admin", "style": "primary"}]]})

    elif data == "add_sh_key":
        user_states[chat_id] = "wait_for_add_sh_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("\U0001f4dd Send your <b>SMS Hadi CR API Token</b>:"), reply_markup={"inline_keyboard": [[{"text": "❌ Cancel", "callback_data": "sh_control", "style": "danger"}]]})

    elif data == "view_sh_keys":
        keys = bot_settings.setdefault("sh_keys", [])
        kb = []
        for idx2, key in enumerate(keys):
            safe = key[:14] + "..." if len(key) > 14 else key
            kb.append([{"text": f"\U0001f5d1 Delete: {safe}", "callback_data": f"del_sh_{idx2}", "style": "danger"}])
        kb.append([{"text": "◄ Back", "callback_data": "sh_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("\U0001f4e1 <b>SMS Hadi CR API Tokens:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_sh_"):
        keys = bot_settings.setdefault("sh_keys", [])
        idx2 = int(data.split("_")[2])
        if 0 <= idx2 < len(keys):
            del keys[idx2]; save_db()
            answer_callback(call["id"], "✅ SMS Hadi Token Deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_sh_keys", "id": call["id"]})
    elif data == "manage_xeron_srv":
        kb = []
        srvs = bot_settings.get("xeron_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            _pack_app = find_pack_app(srv)
            if _pack_app and _pack_app.get("id"):
                emoji_id = _pack_app["id"]
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"xrn_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "xrn_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "xeron_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🌐 <b>MINO SMS Services Manager</b>"), reply_markup={"inline_keyboard": kb})

    elif data == "xrn_add_srv":
        user_states[chat_id] = "wait_xrn_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name:"), reply_markup=get_cancel_kb())

    elif data.startswith("xrn_srv_"):
        srv = data.replace("xrn_srv_", "")
        kb = []
        countries = bot_settings["xeron_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"xrn_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"xrn_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"xrn_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275276", "callback_data": "manage_xeron_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>MINO SMS Service: {srv}</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("xrn_add_cnt_"):
        srv = data.replace("xrn_add_cnt_", "")
        user_states[chat_id] = "wait_xrn_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())

    elif data.startswith("xrn_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["xeron_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"xrn_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        cur_reward = get_country_reward(srv, cnt)
        kb.append([{"text": "➕ Add Range", "icon_custom_emoji_id": "5429450987041463356", "callback_data": f"xrn_addr_{srv}_{cnt}", "style": "success"},
                   {"text": f"💸 Reward: {cur_reward}{get_currency_sym()}", "icon_custom_emoji_id": get_money_emoji_id(), "callback_data": f"xrn_set_rw_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Country", "icon_custom_emoji_id": "5258130763148172425", "callback_data": f"xrn_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"xrn_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>MINO SMS | {srv} → {cnt}</b>\n📊 Ranges: {len(ranges)} | 💸 Reward: {cur_reward} {get_currency_sym()}"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("xrn_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_xrn_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send Range for <b>{cnt}</b> (format: 44740XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"xrn_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("xrn_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["xeron_services"].get(srv, {}).get(cnt, []):
            bot_settings["xeron_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"xrn_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("xrn_del_srv_"):
        srv = data.replace("xrn_del_srv_", "")
        if srv in bot_settings["xeron_services"]: del bot_settings["xeron_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_xeron_srv", "id": call["id"]})

    elif data.startswith("xrn_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["xeron_services"].get(srv, {}): del bot_settings["xeron_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"xrn_srv_{srv}", "id": call["id"]})


    elif data.startswith("xrn_set_rw_"):
        parts = data.split("_"); srv, cnt = parts[3], parts[4]
        user_states[chat_id] = "wait_xrn_set_rw"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        cur = get_country_reward(srv, cnt)
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Set Reward: {srv} → {cnt}</b>\n\nCurrent: <b>{cur} {get_currency_sym()}</b>\n\nSend new reward (e.g. 0.15) or 0 to use global default:"), reply_markup=get_cancel_kb())
    elif data == "manage_fj":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "toggle_fj":
        bot_settings["fj_on"] = not bot_settings["fj_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "add_fj":
        user_states[chat_id] = "wait_for_add_fj"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Channel Username or Invite Link:\n<i>(Note: For private channels, use the numeric ID like -100...)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    elif data.startswith("del_fj_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            ch_key = str(bot_settings["fj_channels"][idx])
            del bot_settings["fj_channels"][idx]
            # Clean up custom name for deleted channel
            bot_settings.setdefault("fj_channel_names", {}).pop(ch_key, None)
            save_db()
            answer_callback(call["id"], "✅ Channel deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    # ⚡ New: Rename FJ button label per channel
    elif data.startswith("fj_rename_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            ch = bot_settings["fj_channels"][idx]
            cur_name = bot_settings.get("fj_channel_names", {}).get(str(ch), "Join Channel")
            user_states[chat_id] = "wait_fj_rename"
            temp_data[chat_id] = {"msg_id": msg_id, "fj_idx": idx, "fj_ch": str(ch)}
            edit_message(chat_id, msg_id, render_body_text(
                f"✏️ <b>Rename Button for: {ch}</b>\n\n"
                f"Current name: <code>{cur_name}</code>\n\n"
                f"📝 Send the new button label:"
            ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    # ⚡ New: Edit FJ warning message text
    elif data == "fj_edit_msg":
        cur_msg = bot_settings.get("fj_msg_text", "Please join our channels to use the bot!")
        user_states[chat_id] = "wait_fj_edit_msg"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            f"✏️ <b>Edit Force Join Warning Message</b>\n\n"
            f"Current text:\n<code>{cur_msg}</code>\n\n"
            f"📝 Send the new warning message:"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    elif data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID of the new Admin:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_admins", "style": "danger"}]]})

    elif data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]):
            del bot_settings["admins"][idx]
            save_db()
            answer_callback(call["id"], "✅ Admin deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Group ID/Username to forward messages to:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Custom Inline Button format:\n<code>Button Text - https://link.com</code>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_fw_{idx}", "style": "danger"}]]})

    elif data.startswith("toggle_fwbtn_layout_"):
        idx = int(data[len("toggle_fwbtn_layout_"):])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            current = bot_settings["fw_groups"][idx].get("buttons_layout", "single")
            new_layout = "double" if current == "single" else "single"
            bot_settings["fw_groups"][idx]["buttons_layout"] = new_layout
            save_db()
            lbl = "One Per Row" if new_layout == "single" else "Side-by-Side (2 per row)"
            answer_callback(call["id"], f"✅ Button Layout → {lbl}", show_alert=False)
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("del_fwbtn_"):
        parts = data.split("_")
        idx, b_idx = int(parts[2]), int(parts[3])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            if 0 <= b_idx < len(bot_settings["fw_groups"][idx]["buttons"]):
                del bot_settings["fw_groups"][idx]["buttons"][b_idx]
                save_db()
                answer_callback(call["id"], "✅ Button deleted!", show_alert=True)
                edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            del bot_settings["fw_groups"][idx]
            save_db()
            answer_callback(call["id"], "✅ Group deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new OTP Group Link:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data == "manage_panels":
        api_count = len([p for p in bot_settings["panels"] if p.get("type") == "API Panel"])
        cpt_count = len([p for p in bot_settings["panels"] if p.get("type", "API Panel") == "Auto Captcha Panel"])
        web_count = len([p for p in bot_settings["panels"] if p.get("type") == "Web Login Panel"])
        text = f"{PEM['gear']} <b>Panel Management</b>\n\nSelect which type of panel system you want to manage:"
        kb = {"inline_keyboard": [
            [{"text": f"Manage API Panels ({api_count})", "icon_custom_emoji_id": "5463386283856373524", "callback_data": "manage_api_panels", "style": "primary"}],
            [{"text": f"Manage Auto Captcha Panels ({cpt_count})", "icon_custom_emoji_id": "5258476306152038031", "callback_data": "manage_cpt_panels", "style": "success"}],
            [{"text": f"🌐 Web Login Panels ({web_count})", "icon_custom_emoji_id": "5260730055880876557", "callback_data": "manage_web_panels", "style": "primary"}],
            [{"text": "Back to System", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=kb)

    elif data in ["manage_api_panels", "manage_cpt_panels"]:
        p_type = "API Panel" if data == "manage_api_panels" else "Auto Captcha Panel"
        p_list = [p for p in bot_settings["panels"] if p.get("type", "API Panel") == p_type]
        icon = f"{PEM['world']} API" if p_type == 'API Panel' else f"{PEM['lock']} Auto Captcha"
        
        text = f"{icon} <b>{p_type}s Management</b>\n\n👀 <b>Active Monitors:</b> {len(p_list)}\n\n🟢 <b>Available Providers:</b>\n"
        for p in p_list:
            status = "Monitoring" if p['status'] == 'ON' else "Stopped"
            login_state = p.get('login_status', '')
            if p['type'] == 'Auto Captcha Panel':
                conf = f" {login_state}" if login_state else f"{PEM['ok']} Configured"
            else:
                conf = f"{PEM['ok']} Configured" if p.get('api_url') else f"{PEM['no']} Not Configured"
            text += f"• {p['name']}: {PEM['ok'] if p['status']=='ON' else PEM['no']} {status} | {conf}\n"
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=typed_panels_list_keyboard(p_type))

    elif data.startswith("num_panel_sel_"):
        # 🌟 NEW: Link uploaded numbers to a specific panel
        _npsel = data[len("num_panel_sel_"):]
        _npcpt = [p for p in bot_settings.get("panels", []) if p.get("type") in ("Auto Captcha Panel", "Web Login Panel") and p.get("status") == "ON"]
        _np_idx = None if _npsel == "none" else (int(_npsel) if _npsel.isdigit() else None)
        _nptd = temp_data.get(chat_id, {})
        _np_country = _nptd.get("country", "UNKNOWN")
        _np_service  = _nptd.get("service", "UNKNOWN")
        _np_raw      = _nptd.get("numbers", [])
        _np_cln = []
        for _npn in _np_raw:
            _npn = _npn.strip()
            if _npn:
                if not _npn.startswith("+"): _npn = "+" + _npn
                _np_cln.append(_npn)
        _np_bid = str(uuid.uuid4())[:8]
        number_batches[_np_bid] = {
            "filename": _nptd.get("filename", "upload.txt"),
            "service": _np_service, "country": _np_country,
            "panel_idx": _np_idx,
            "numbers": [{"num": n, "shares": 0, "used_by": []} for n in _np_cln]
        }
        global total_uploaded_stats
        total_uploaded_stats += len(_np_cln)
        save_db()
        _np_name = _npcpt[_np_idx]["name"] if (_np_idx is not None and _np_idx < len(_npcpt)) else "None (manual stock)"
        _app_full, _prem_app_html = get_service_info_html(_np_service)
        _prem_flag_html = get_flag_info_html(_np_cln[0]) if _np_cln else f"{PEM['world']} "
        _np_bc_tpl = bot_settings.get("num_broadcast_template", "➖➖➖➖➖➖➖➖\n《 NEW NUMBERS 》\n➖➖➖➖➖➖➖➖\n{flag} {country} {app} {service}\n➖➖➖➖➖➖➖➖\n📤 Total Added: <b>{count}</b>\n➖➖➖➖➖➖➖➖\nUse /start to get your numbers!")
        _np_bc_txt = render_body_text(_np_bc_tpl.replace("{flag}", _prem_flag_html).replace("{country}", _np_country).replace("{app}", _prem_app_html).replace("{service}", _np_service).replace("{count}", str(len(_np_cln))))
        edit_message(chat_id, msg_id, render_body_text(f"✅ <b>{len(_np_cln)} numbers uploaded!</b>\n📡 Panel: <b>{html.escape(str(_np_name))}</b>\n🌍 Country: <b>{_np_country}</b>"))
        def _np_broadcast(txt):
            _s = requests.Session()
            _u = f"{BASE_URL}/sendMessage"
            for _uid in list(all_known_users):
                try: _s.post(_u, json={"chat_id": _uid, "text": txt, "parse_mode": "HTML", "disable_web_page_preview": True}, timeout=5)
                except: pass
                time.sleep(0.035)
        threading.Thread(target=_np_broadcast, args=(_np_bc_txt,)).start()
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]


    elif data == "manage_web_panels":
        web_list = [p for p in bot_settings["panels"] if p.get("type") == "Web Login Panel"]
        text = f"🌐 <b>Web Login Panels</b>\n\n👀 <b>Active:</b> {len(web_list)} panels\n\n"
        for p in web_list:
            status = "🟢 Monitoring" if p['status'] == 'ON' else "🔴 Stopped"
            conf = f"{PEM['ok']} Configured" if p.get('email') else f"{PEM['no']} Not Configured"
            text += f"• <b>{p['name']}</b>: {status} | {conf}\n"
        if not web_list:
            text += "<i>No Web Login Panels added yet.</i>"
        kb_rows = []
        for wi, wp in enumerate(bot_settings["panels"]):
            if wp.get("type") == "Web Login Panel":
                kb_rows.append([{"text": f"⚙️ {wp['name']}", "callback_data": f"conf_pnl_{wi}", "style": "primary"}])
        kb_rows.append([{"text": "➕ Add Web Login Panel", "callback_data": "add_web_panel", "style": "success"}])
        kb_rows.append([{"text": f"{PEM.get('trash','🗑')} Delete Panel", "callback_data": "list_del_web", "style": "danger"}])
        kb_rows.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup={"inline_keyboard": kb_rows})

    elif data == "add_web_panel":
        user_states[chat_id] = "wait_for_panel_name"
        temp_data[chat_id] = {"msg_id": msg_id, "add_type": "web"}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the name for this Web Login Panel:\n<i>(e.g. MKSms, SmsPva, etc.)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_web_panels", "style": "danger"}]]})

    elif data == "list_del_web":
        kb = []
        for idx, p in enumerate(bot_settings["panels"]):
            if p.get("type") == "Web Login Panel":
                kb.append([{"text": f"Delete {p['name']}", "callback_data": f"do_del_pnl_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_web_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM.get('trash','🗑')} <b>Select Web Panel to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data in ["add_api_panel", "add_cpt_panel"]:
        user_states[chat_id] = "wait_for_panel_name"
        p_type = "api" if data == "add_api_panel" else "logc"
        temp_data[chat_id] = {"msg_id": msg_id, "add_type": p_type}
        edit_message(chat_id, msg_id, render_body_text("📝 Please send the name of the New Provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{'api' if p_type=='api' else 'cpt'}_panels", "style": "danger"}]]})

    elif data.startswith("add_ptype_"):
        # Redirect to panel management — panel type is set during creation
        handle_callback({"message": call["message"], "data": "manage_panels", "id": call["id"]})

    elif data in ["list_del_api", "list_del_cpt"]:
        p_type = "API Panel" if data == "list_del_api" else "Auto Captcha Panel"
        kb = []
        for idx, p in enumerate(bot_settings["panels"]):
            if p.get("type", "API Panel") == p_type:
                kb.append([{"text": f"Delete {p['name']}", "icon_custom_emoji_id": "5258226313285607065", "callback_data": f"do_del_pnl_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{'api' if p_type=='API Panel' else 'cpt'}_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['trash']} <b>Select a Provider to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("do_del_pnl_"):
        idx = int(data.split("_")[3])
        if 0 <= idx < len(bot_settings["panels"]):
            p_type = bot_settings["panels"][idx].get("type", "API Panel")
            del bot_settings["panels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Provider Deleted!", show_alert=True)
            _back_data = "manage_api_panels" if p_type == "API Panel" else ("manage_web_panels" if p_type == "Web Login Panel" else "manage_cpt_panels")
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": _back_data, "id": "internal"})

    elif data.startswith("tog_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            
            p["status"] = "ON" if p["status"] == "OFF" else "OFF"
            save_db()
            
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))

    elif data.startswith("conf_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>\n<b>Num Col:</b> {p.get('num_col_name')} (Idx: {p.get('num_col_idx')})\n<b>Msg Col:</b> {p.get('msg_col_name')} (Idx: {p.get('msg_col_idx')})"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))

    elif data.startswith("set_p_api_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_api"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the API URL for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_wloginurl_"):
        _ix = int(data.split("_")[4])
        user_states[chat_id] = "wait_for_p_wloginurl"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": _ix}
        edit_message(chat_id, msg_id, render_body_text("🔗 Send the Login URL (e.g. https://mksms.net/login):"),
                     reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{_ix}", "style": "danger"}]]})

    elif data.startswith("set_p_wemail_"):
        _ix = int(data.split("_")[4])
        user_states[chat_id] = "wait_for_p_wemail"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": _ix}
        edit_message(chat_id, msg_id, render_body_text("📧 Send the Email or Username:"),
                     reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{_ix}", "style": "danger"}]]})

    elif data.startswith("set_p_wpass_"):
        _ix = int(data.split("_")[4])
        user_states[chat_id] = "wait_for_p_wpass"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": _ix}
        edit_message(chat_id, msg_id, render_body_text("🔑 Send the Password:"),
                     reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{_ix}", "style": "danger"}]]})

    elif data.startswith("set_p_wsms_"):
        _ix = int(data.split("_")[4])
        user_states[chat_id] = "wait_for_p_wsms"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": _ix}
        edit_message(chat_id, msg_id, render_body_text("🌐 Send the SMS Page URL, or type <code>auto</code> to auto-detect:"),
                     reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{_ix}", "style": "danger"}]]})

    elif data.startswith("set_p_tok_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_tok"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Token for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_fapi_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_fapi"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the FULL API URL (Example: http://api.com/get?key=YOUR_TOKEN&start=0):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_rec_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_rec"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the number of records to fetch (e.g. 10).\nType <code>0</code> for Unlimited:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("test_p_conn_"):
        idx = int(data.split("_")[3])
        p = bot_settings["panels"][idx]
        wait_msg = send_message(chat_id, render_body_text("⏳ Testing connection. Please wait..."))
        wait_msg_id = wait_msg.get("result", {}).get("message_id") if wait_msg else None
        answer_callback(call["id"])
        
        try:
            parsed = []
            raw_text = ""
            
            if p["type"] == "Auto Captcha Panel":
                sess = panel_sessions.get(idx)
                if not sess:
                    success = attempt_auto_login(p, idx)
                    if not success:
                        if wait_msg_id: delete_message(chat_id, wait_msg_id)
                        send_message(chat_id, render_body_text(f"❌ <b>Auto Login Failed!</b>\nReason: {html.escape(str(p.get('login_status', 'Unknown')))}"))
                        return
                    sess = panel_sessions.get(idx)
                    
                login_url = p.get("login_url", "").strip()
                if not login_url.startswith("http"): login_url = "http://" + login_url
                msg_link = p.get("msg_link", "").strip()
                if not msg_link.startswith("http") and msg_link != "": msg_link = "http://" + msg_link
                # 🌟 BUG FIX: auto-detect /agent/ vs /client/ path
                _tc_base = login_url.split("/login")[0].strip()
                check_url = msg_link if msg_link else f"{_tc_base}/client/SMSCDRStats"
                _tc_urls = [check_url]
                if "/client/" in check_url: _tc_urls.append(check_url.replace("/client/", "/agent/"))
                elif "/agent/" in check_url: _tc_urls.append(check_url.replace("/agent/", "/client/"))
                else: _tc_urls.append(f"{_tc_base}/agent/SMSCDRStats")
                
                # 🌟 test connection supports sAjaxSource & HTML table parser
                parsed, raw_text = [], ""
                for _tu in _tc_urls:
                    try:
                        parsed, raw_text = fetch_cpt_panel_cdrs(p, sess, _tu)
                        if parsed or raw_text:
                            if _tu != p.get("msg_link", "") and not p.get("msg_link"):
                                p["msg_link"] = _tu; save_db()
                            check_url = _tu; break
                    except Exception as _te:
                        if "Session expired" in str(_te): raise
                        continue
                
            else:
                full_url = p.get("full_api_url", "").strip()
                url = p.get("api_url", "").strip()
                token = p.get("token", "").strip()
                if not full_url and not url:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Please Set API URL or Full API URL first!"))
                    return
                
                urls_to_try = []
                if full_url:
                    urls_to_try.append(full_url)
                else:
                    if "{token}" in url or "{key}" in url:
                        urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                    elif "token=" in url or "key=" in url:
                        urls_to_try.append(url)
                    else:
                        sep = '&' if '?' in url else '?'
                        urls_to_try.append(f"{url}{sep}token={token}")
                        urls_to_try.append(f"{url}{sep}key={token}&start=0")
                        urls_to_try.append(f"{url}{sep}key={token}")
                    
                parsed = []
                raw_text = ""
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                for try_url in urls_to_try:
                    try:
                        res = requests.get(try_url, headers=headers, timeout=10)
                        raw_text = res.text
                        parsed = parse_panel_response(raw_text, p)
                        if parsed:
                            if not full_url and try_url != url and token:
                                p["api_url"] = try_url.replace(token, "{token}")
                                save_db()
                            break
                    except: pass
                 
            if wait_msg_id: delete_message(chat_id, wait_msg_id)
                 
            if parsed:
                txt = f"✅ <b>Connection Successful!</b>\n\n🎯 <b>Parsed Data Sample (Max 3):</b>\n\n"
                
                for i, sample in enumerate(parsed[:3]):
                    num = sample['number']
                    msg = sample['message']
                    otp = sample['otp']
                    
                    detected_app = detect_service(msg)
                    app_name = detected_app if detected_app else p.get("name", "Unknown")
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg)
                    
                    txt += f"<b>{i+1}.</b> {prem_app_html} <b>{app_full_name}</b>\n"
                    txt += f"📱 Number: <code>{num}</code>\n"
                    txt += f"📝 Full Msg: <code>{html.escape(msg)}</code>\n"
                    txt += f"🔐 OTP: <code>{otp}</code>\n"
                    txt += "➖" * 12 + "\n"
                
                # 🌟 IMPROVEMENT: Latest OTP + Full History quick buttons for Auto Captcha Panel
                _extra_kb = []
                if p["type"] == "Auto Captcha Panel":
                    _extra_kb = [[{"text": "🔔 Latest OTP", "callback_data": f"cpt_latest_{idx}", "style": "success"},
                                   {"text": "📜 Full History", "callback_data": f"cpt_history_{idx}", "style": "primary"}]]
                send_message(chat_id, render_body_text(txt),
                             reply_markup={"inline_keyboard": _extra_kb} if _extra_kb else None)
            else:
                if p["type"] == "Auto Captcha Panel":
                    try:
                        soup = BeautifulSoup(raw_text, 'html.parser')
                        tables = soup.find_all('table')
                        if tables:
                            full_table_data = "🔍 FULL TABLE DATA (A-Z)\n" + "="*50 + "\n\n"
                            for t_idx, table in enumerate(tables):
                                full_table_data += f"--- Table {t_idx+1} ---\n"
                                rows = table.find_all('tr')
                                for r_idx, row in enumerate(rows):
                                    cols = row.find_all(['th', 'td'])
                                    col_texts = [f"[{c_idx+1}] {c.get_text(separator=' ', strip=True)}" for c_idx, c in enumerate(cols)]
                                    full_table_data += f"Row {r_idx+1}: {' | '.join(col_texts)}\n"
                                full_table_data += "\n" + "="*50 + "\n"
                            
                            send_document(chat_id, f"Full_Panel_Data_{idx}.txt", full_table_data.encode('utf-8'))
                            fail_txt = f"⚠️ <b>Connected, but couldn't parse OTP data!</b>\n\n<i>আমি ওই লিংকের সম্পূর্ণ (A-Z) ডাটা একটি Text File এ পাঠিয়েছি। ফাইলটি ওপেন করে সঠিক Column Number (যেমন: [1], [3]) চেক করে প্যানেলে আপডেট করে নাও।</i>"
                            send_message(chat_id, render_body_text(fail_txt))
                        else:
                            send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but no HTML Table found!</b>\nMake sure the message link is correct."))
                    except Exception as e:
                        send_message(chat_id, render_body_text(f"❌ <b>Error parsing HTML:</b> {html.escape(str(e))}"))
                else:
                    safe_html = html.escape(str(raw_text)[:300])
                    send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but couldn't find/parse OTP data.</b>\n\n<i>Make sure your API config is correct.</i>\n\nRaw HTML/Data (excerpt):\n<code>{safe_html}...</code>"))
        except Exception as e:
            if wait_msg_id: delete_message(chat_id, wait_msg_id)
            send_message(chat_id, render_body_text(f"❌ <b>Connection Failed!</b>\nError: {html.escape(str(e))}"))

    elif data.startswith("cpt_latest_"):
        _cidx = int(data.split("_")[2])
        if 0 <= _cidx < len(bot_settings["panels"]):
            _cp = bot_settings["panels"][_cidx]
            _csess = panel_sessions.get(_cidx)
            if not _csess:
                answer_callback(call["id"], "⚠️ Panel not logged in yet. Press Test Connection first.", show_alert=True)
            else:
                try:
                    _curl = _cp.get("msg_link", "") or (_cp.get("login_url", "").split("/login")[0] + "/client/SMSCDRStats")
                    _cparsed, _ = fetch_cpt_panel_cdrs(_cp, _csess, _curl)
                    if _cparsed:
                        _last = _cparsed[0]
                        send_message(chat_id, render_body_text(f"🔔 <b>Latest OTP — {html.escape(_cp['name'])}</b>\n\n📱 <code>{_last.get('number','')}</code>  🔐 <code>{_last.get('otp','')}</code>\n📝 {html.escape(str(_last.get('message',''))[:200])}"))
                    else:
                        answer_callback(call["id"], "⚠️ No OTP data found right now.", show_alert=True)
                except Exception as _ce:
                    answer_callback(call["id"], f"❌ Error: {str(_ce)[:80]}", show_alert=True)

    elif data.startswith("cpt_history_"):
        _cidx2 = int(data.split("_")[2])
        if 0 <= _cidx2 < len(bot_settings["panels"]):
            _cp2 = bot_settings["panels"][_cidx2]
            _csess2 = panel_sessions.get(_cidx2)
            if not _csess2:
                answer_callback(call["id"], "⚠️ Panel not logged in yet.", show_alert=True)
            else:
                try:
                    _curl2 = _cp2.get("msg_link", "") or (_cp2.get("login_url", "").split("/login")[0] + "/client/SMSCDRStats")
                    _cparsed2, _ = fetch_cpt_panel_cdrs(_cp2, _csess2, _curl2)
                    if _cparsed2:
                        _ht = f"📜 <b>OTP History — {html.escape(_cp2['name'])}</b> ({len(_cparsed2)} records)\n\n"
                        for _hi, _row in enumerate(_cparsed2[:15]):
                            _ht += f"<b>{_hi+1}.</b> 📱 <code>{_row.get('number','')}</code>  🔐 <code>{_row.get('otp','')}</code>\n    {html.escape(str(_row.get('message',''))[:80])}\n\n"
                        if len(_cparsed2) > 15: _ht += f"<i>...and {len(_cparsed2)-15} more.</i>"
                        send_message(chat_id, render_body_text(_ht))
                    else:
                        answer_callback(call["id"], "⚠️ No data found.", show_alert=True)
                except Exception as _ce2:
                    answer_callback(call["id"], f"❌ Error: {str(_ce2)[:80]}", show_alert=True)

    elif data == "manage_subscriptions":
        sub_req = bot_settings.get("subscription_required", False)
        methods_count = len(bot_settings.get("sub_payment_methods", []))
        pending_count = len(bot_settings.get("pending_subs", []))
        status_txt = "🔐 REQUIRED" if sub_req else "🔓 FREE (OFF)"
        edit_message(chat_id, msg_id, render_body_text(
            f"💳 <b>Subscription Manager</b>\n\n"
            f"Status: <b>{status_txt}</b>\n"
            f"Payment Methods: <b>{methods_count}</b>\n"
            f"Pending Approvals: <b>{pending_count}</b>\n\n"
            f"Manage plans, payment methods, and pending approvals below:"
        ), reply_markup=subscription_keyboard())

    elif data == "sub_toggle_required":
        bot_settings["subscription_required"] = not bot_settings.get("subscription_required", False)
        save_db()
        status = "REQUIRED 🔐" if bot_settings["subscription_required"] else "FREE (OFF) 🔓"
        answer_callback(call["id"], f"✅ Subscription → {status}", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("💳 <b>Subscription Manager</b>"), reply_markup=subscription_keyboard())

    elif data == "sub_add":
        user_states[chat_id] = "wait_sub_name"
        temp_data[chat_id] = {"msg_id": msg_id, "new_plan": {}}
        edit_message(chat_id, msg_id, render_body_text("📝 <b>Add Subscription Plan</b>\n\nStep 1/3: Send the Plan Name:\n(e.g. Weekly VIP, Monthly Pro)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}]]})

    elif data.startswith("sub_tog_"):
        idx = int(data.split("_")[-1])
        plans = bot_settings.get("subscription_plans", [])
        if 0 <= idx < len(plans):
            plans[idx]["active"] = not plans[idx].get("active", True)
            save_db()
        edit_message(chat_id, msg_id, render_body_text("💳 <b>Subscription Manager</b>"), reply_markup=subscription_keyboard())

    elif data.startswith("sub_del_method_"):
        idx = int(data.split("_")[-1])
        methods = bot_settings.get("sub_payment_methods", [])
        if 0 <= idx < len(methods):
            del methods[idx]
            save_db()
        edit_message(chat_id, msg_id, render_body_text("💳 <b>Subscription Manager</b>"), reply_markup=subscription_keyboard())

    elif data.startswith("sub_view_method_"):
        idx = int(data.split("_")[-1])
        methods = bot_settings.get("sub_payment_methods", [])
        if 0 <= idx < len(methods):
            m = methods[idx]
            edit_message(chat_id, msg_id, render_body_text(
                f"💳 <b>Payment Method Details</b>\n\n"
                f"Name: <b>{m.get('name','')}</b>\n"
                f"Type: <b>{m.get('type','')}</b>\n"
                f"Address/ID: <code>{m.get('address','')}</code>"
            ), reply_markup={"inline_keyboard": [
                [{"text": "🗑 Delete", "callback_data": f"sub_del_method_{idx}", "style": "danger"}],
                [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "primary"}]
            ]})

    elif data.startswith("sub_del_") and not data.startswith("sub_del_method_"):
        idx = int(data.split("_")[-1])
        plans = bot_settings.get("subscription_plans", [])
        if 0 <= idx < len(plans):
            del plans[idx]
            save_db()
        edit_message(chat_id, msg_id, render_body_text("💳 <b>Subscription Manager</b>"), reply_markup=subscription_keyboard())

    elif data == "sub_add_method":
        user_states[chat_id] = "wait_sub_method_type"
        temp_data[chat_id] = {"msg_id": msg_id, "new_method": {}}
        kb = [
            [{"text": "💳 UPI", "callback_data": "sub_method_type_UPI", "style": "primary"},
             {"text": "🔶 Binance ID", "callback_data": "sub_method_type_Binance", "style": "primary"}],
            [{"text": "💰 USDT BEP20", "callback_data": "sub_method_type_USDT_BEP20", "style": "primary"},
             {"text": "🪙 USDT TRC20", "callback_data": "sub_method_type_USDT_TRC20", "style": "primary"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text("💳 <b>Add Payment Method</b>\n\nSelect the payment type:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("sub_method_type_"):
        ptype = data[len("sub_method_type_"):]
        if "new_method" not in temp_data.get(chat_id, {}):
            temp_data[chat_id] = {"msg_id": msg_id, "new_method": {}}
        temp_data[chat_id]["new_method"]["type"] = ptype
        user_states[chat_id] = "wait_sub_method_address"
        addr_hint = {"UPI": "UPI ID (e.g. user@upi)", "Binance": "Binance Pay ID or UID", "USDT_BEP20": "BEP20 Wallet Address", "USDT_TRC20": "TRC20 Wallet Address"}.get(ptype, "Address or ID")
        edit_message(chat_id, msg_id, render_body_text(f"💳 <b>Add {ptype} Method</b>\n\nSend your {addr_hint}:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}]]})

    elif data == "sub_view_pending":
        pending = bot_settings.get("pending_subs", [])
        if not pending:
            answer_callback(call["id"], "✅ No pending approvals!", show_alert=True)
        else:
            kb = []
            for ps in pending[:10]:
                rid      = ps.get("req_id", "")
                uname_p  = ps.get("user_name", str(ps.get("user_id", "?")))
                plan_n   = ps.get("plan_name", "?")
                kb.append([
                    {"text": f"👤 {uname_p} — {plan_n}", "callback_data": f"sub_show_pending_{rid}", "style": "primary"}
                ])
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "danger"}])
            edit_message(chat_id, msg_id, render_body_text(f"📋 <b>Pending Subscription Approvals ({len(pending)})</b>\n\nClick to review:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("sub_show_pending_"):
        # Lookup by stable req_id — immune to list reordering
        rid = data[len("sub_show_pending_"):]
        pending = bot_settings.get("pending_subs", [])
        ps = next((p for p in pending if p.get("req_id") == rid), None)
        if ps:
            uid       = ps.get("user_id", 0)
            uname     = ps.get("user_name", str(uid))
            plan_name = ps.get("plan_name", "?")
            plan_days = ps.get("plan_days", 0)
            plan_price = ps.get("plan_price", "?")
            ptype     = ps.get("payment_type", "?")
            paddr     = ps.get("payment_address", "?")
            scr_id    = ps.get("screenshot_file_id", "")
            ts        = ps.get("timestamp", 0)
            from datetime import datetime
            ts_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if ts else "?"
            txt = render_body_text(
                f"📋 <b>Pending Subscription</b>\n\n"
                f"👤 User: <b>{uname}</b> (<code>{uid}</code>)\n"
                f"📦 Plan: <b>{plan_name}</b> — {plan_price} / {plan_days} days\n"
                f"💳 Payment: <b>{ptype}</b>\n"
                f"📍 Address paid to: <code>{paddr}</code>\n"
                f"🕐 Submitted: {ts_str}"
            )
            kb = [
                *bs_group_layout("sub", {
                    "sub_approve": bs_button(
                        "sub_approve", f"✅ Approve ({plan_days}d)",
                        callback_data=f"approve_sub_{rid}", default_style="success"
                    ),
                    "sub_reject": bs_button(
                        "sub_reject", "❌ Reject",
                        callback_data=f"reject_sub_{rid}", default_style="danger"
                    ),
                }),
                [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "sub_view_pending", "style": "primary"}]
            ]
            if scr_id:
                try: send_photo(chat_id, scr_id, caption=f"💳 Screenshot from {uname} for {plan_name}")
                except: pass
            edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})
        else:
            answer_callback(call["id"], "⚠️ Request not found (already processed?).", show_alert=True)

    elif data.startswith("approve_sub_"):
        # approve_sub_{req_id}  — resolved by stable UUID, not list position
        rid = data[len("approve_sub_"):]
        pending = bot_settings.get("pending_subs", [])
        ps = next((p for p in pending if p.get("req_id") == rid), None)
        if ps:
            uid  = ps.get("user_id", 0)
            days = int(ps.get("plan_days", 0))
            # 🌟 BUG FIX: extend from current expiry, don't overwrite from now
            existing_expiry = float(bot_settings.get("user_subscriptions", {}).get(str(uid), 0))
            base_time = max(time.time(), existing_expiry)
            expiry = base_time + days * 86400
            bot_settings.setdefault("user_subscriptions", {})[str(uid)] = expiry
            bot_settings["pending_subs"] = [p for p in pending if p.get("req_id") != rid]
            save_db()
            from datetime import datetime
            exp_str = datetime.fromtimestamp(expiry).strftime("%Y-%m-%d %H:%M")
            answer_callback(call["id"], f"✅ Subscription approved! Expires: {exp_str}", show_alert=True)
            try:
                send_message(uid, render_body_text(
                    f"◈━━━━━━━━━━━━━━━◈\n"
                    f"⚡ <b>ACCESS GRANTED</b> ⚡\n"
                    f"◈━━━━━━━━━━━━━━━◈\n"
                    f"✅ Subscription activated!\n"
                    f"📅 Valid till: <b>{exp_str}</b>\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"Welcome to Sakil OTP & Verify Zone 🐉"
                ))
            except: pass
            edit_message(chat_id, msg_id, render_body_text("✅ <b>Subscription Approved!</b>"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "primary"}]]})
        else:
            answer_callback(call["id"], "⚠️ Request not found (may have already been processed).", show_alert=True)

    elif data.startswith("reject_sub_"):
        # reject_sub_{req_id}  — resolved by stable UUID, not list position
        rid = data[len("reject_sub_"):]
        pending = bot_settings.get("pending_subs", [])
        ps = next((p for p in pending if p.get("req_id") == rid), None)
        if ps:
            uid = ps.get("user_id", 0)
            bot_settings["pending_subs"] = [p for p in pending if p.get("req_id") != rid]
            save_db()
            answer_callback(call["id"], "❌ Subscription rejected!", show_alert=True)
            try:
                send_message(uid, render_body_text(
                    "❌ <b>Subscription Rejected</b>\n\n"
                    "Your payment screenshot was not approved. Please contact support if you believe this is a mistake."
                ))
            except: pass
            edit_message(chat_id, msg_id, render_body_text("❌ <b>Subscription Rejected!</b>"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_subscriptions", "style": "primary"}]]})
        else:
            answer_callback(call["id"], "⚠️ Request not found (may have already been processed).", show_alert=True)

    # 🌟 User: Buy subscription flow
    elif data.startswith("buy_sub_"):
        idx = int(data.split("_")[-1])
        plans = [p for p in bot_settings.get("subscription_plans", []) if p.get("active", True)]
        if 0 <= idx < len(plans):
            plan = plans[idx]
            methods = bot_settings.get("sub_payment_methods", [])
            if not methods:
                answer_callback(call["id"], "⚠️ No payment methods configured. Contact admin!", show_alert=True)
            else:
                temp_data[chat_id] = {"msg_id": msg_id, "selected_plan_idx": idx, "selected_plan": plan}
                kb = []
                for midx, m in enumerate(methods):
                    kb.append([{"text": f"💳 {m.get('name','Method')} ({m.get('type','')})", "callback_data": f"sub_pay_method_{midx}", "style": "success"}])
                kb.append([{"text": "❌ Cancel", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
                edit_message(chat_id, msg_id, render_body_text(
                    f"💳 <b>Plan: {plan.get('name')}</b>\n"
                    f"💰 Price: <b>{plan.get('price')}</b>\n"
                    f"📅 Duration: <b>{plan.get('days')} days</b>\n\n"
                    f"Select payment method:"
                ), reply_markup={"inline_keyboard": kb})

    elif data.startswith("sub_pay_method_"):
        midx = int(data.split("_")[-1])
        methods = bot_settings.get("sub_payment_methods", [])
        plan_data = temp_data.get(chat_id, {}).get("selected_plan", {})
        if 0 <= midx < len(methods) and plan_data:
            m = methods[midx]
            temp_data[chat_id]["selected_method_idx"] = midx
            temp_data[chat_id]["selected_method"] = m
            user_states[chat_id] = "wait_sub_screenshot"
            edit_message(chat_id, msg_id, render_body_text(
                f"💳 <b>Payment Instructions</b>\n\n"
                f"📦 Plan: <b>{plan_data.get('name')}</b> — {plan_data.get('price')}\n\n"
                f"💳 Pay via: <b>{m.get('name')} ({m.get('type')})</b>\n"
                f"📍 Address/ID:\n<code>{m.get('address', '')}</code>\n\n"
                f"✅ After payment, send your payment screenshot here."
            ), reply_markup={"inline_keyboard": [[{"text": "❌ Cancel", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "cancel_state", "style": "danger"}]]})
        else:
            answer_callback(call["id"], "⚠️ Invalid selection. Try again.", show_alert=True)

    # 🌟 Full Message Button management
    elif data == "manage_full_msg_btn":
        cur_text  = bot_settings.get("full_msg_btn_text",  "👀 FULL MESSAGE")
        cur_emoji = bot_settings.get("full_msg_btn_emoji", "5258331647358540449")
        cur_mode  = bot_settings.get("full_msg_btn_mode",  "full_msg")
        mode_lbl  = "📋 Copies: FULL MESSAGE" if cur_mode == "full_msg" else "🔑 Copies: OTP CODE"
        mode_style = "primary" if cur_mode == "full_msg" else "success"
        edit_message(chat_id, msg_id, render_body_text(
            f"💬 <b>Full Message Button Settings</b>\n\n"
            f"This controls the extra button shown below the OTP button\n"
            f"when the template has 'Full Msg Btn: ON'.\n\n"
            f"Current Label: <b>{cur_text}</b>\n"
            f"Current Emoji ID: <code>{cur_emoji}</code>\n"
            f"Copy Mode: <b>{'Full Message' if cur_mode == 'full_msg' else 'OTP Only'}</b>"
        ), reply_markup={"inline_keyboard": [
            [{"text": "✏️ Edit Button Label", "callback_data": "edit_full_msg_btn_text", "style": "primary"}],
            [{"text": "✏️ Edit Button Emoji", "callback_data": "edit_full_msg_btn_emoji", "style": "primary"}],
            [{"text": mode_lbl, "callback_data": "toggle_full_msg_btn_mode", "style": mode_style}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
        ]})

    elif data == "edit_full_msg_btn_text":
        user_states[chat_id] = "wait_full_msg_btn_text"
        temp_data[chat_id] = {"msg_id": msg_id}
        cur = bot_settings.get("full_msg_btn_text", "👀 FULL MESSAGE")
        edit_message(chat_id, msg_id, render_body_text(
            f"✏️ <b>Edit Full Message Button Label</b>\n\n"
            f"Current: <code>{cur}</code>\n\n"
            f"Send the new button label (you can include premium emoji):"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_full_msg_btn", "style": "danger"}]]})

    elif data == "edit_full_msg_btn_emoji":
        user_states[chat_id] = "wait_full_msg_btn_emoji"
        temp_data[chat_id] = {"msg_id": msg_id}
        cur = bot_settings.get("full_msg_btn_emoji", "5258331647358540449")
        edit_message(chat_id, msg_id, render_body_text(
            f"✏️ <b>Edit Full Message Button Emoji</b>\n\n"
            f"Current Emoji ID: <code>{cur}</code>\n\n"
            f"Send a message containing the premium emoji you want to use as the button icon.\n"
            f"(Just send the emoji character — the bot will extract its ID automatically)"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_full_msg_btn", "style": "danger"}]]})

    elif data == "toggle_full_msg_btn_mode":
        cur = bot_settings.get("full_msg_btn_mode", "full_msg")
        bot_settings["full_msg_btn_mode"] = "otp" if cur == "full_msg" else "full_msg"
        save_db()
        new_mode = bot_settings["full_msg_btn_mode"]
        answer_callback(call["id"], f"✅ Button now copies: {'OTP CODE' if new_mode == 'otp' else 'FULL MESSAGE'}", show_alert=True)
        # Refresh the manage page
        cur_text  = bot_settings.get("full_msg_btn_text",  "👀 FULL MESSAGE")
        cur_emoji = bot_settings.get("full_msg_btn_emoji", "5258331647358540449")
        mode_lbl  = "📋 Copies: FULL MESSAGE" if new_mode == "full_msg" else "🔑 Copies: OTP CODE"
        mode_style = "primary" if new_mode == "full_msg" else "success"
        try: edit_message(chat_id, msg_id, render_body_text(
            f"💬 <b>Full Message Button Settings</b>\n\n"
            f"Current Label: <b>{cur_text}</b>\n"
            f"Copy Mode: <b>{'Full Message' if new_mode == 'full_msg' else 'OTP Only'}</b>"
        ), reply_markup={"inline_keyboard": [
            [{"text": "✏️ Edit Button Label", "callback_data": "edit_full_msg_btn_text", "style": "primary"}],
            [{"text": "✏️ Edit Button Emoji", "callback_data": "edit_full_msg_btn_emoji", "style": "primary"}],
            [{"text": mode_lbl, "callback_data": "toggle_full_msg_btn_mode", "style": mode_style}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
        ]})
        except: pass

    elif data == "manage_maintenance":
        edit_message(chat_id, msg_id, render_body_text(f"🛠 <b>Maintenance Mode</b>\n\nCurrent Message:\n<code>{html.escape(bot_settings.get('maintenance_message', ''))}</code>"), reply_markup=maintenance_keyboard())

    elif data == "maint_toggle":
        bot_settings["maintenance_mode"] = not bot_settings.get("maintenance_mode", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🛠 <b>Maintenance Mode</b>"), reply_markup=maintenance_keyboard())

    elif data == "maint_set_msg":
        user_states[chat_id] = "wait_maint_msg"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new maintenance message:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_maintenance", "style": "danger"}]]})

    elif data == "manage_currency":
        edit_message(chat_id, msg_id, render_body_text(f"💴 <b>Currency</b>\n\nCurrent: <b>{bot_settings.get('currency_symbol', 'TK')}</b>"), reply_markup=currency_keyboard())

    elif data.startswith("cur_set_"):
        bot_settings["currency_symbol"] = data.replace("cur_set_", "")
        save_db()
        edit_message(chat_id, msg_id, render_body_text("💴 <b>Currency</b>"), reply_markup=currency_keyboard())

    elif data == "cur_custom":
        user_states[chat_id] = "wait_cur_custom"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the custom currency symbol (e.g. ₹, PKR):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_currency", "style": "danger"}]]})


    elif data == "edit_num_bc_template":
        cur_tpl = bot_settings.get("num_broadcast_template", "").replace("\n", "\\n")
        user_states[chat_id] = "wait_num_bc_template"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            f"📢 <b>Edit Upload Broadcast Template</b>\n\n"
            f"Variables: <code>{{flag}}</code> <code>{{country}}</code> <code>{{app}}</code> <code>{{service}}</code> <code>{{count}}</code>\n\n"
            f"Current:\n<code>{html.escape(cur_tpl)}</code>\n\n"
            f"Send new template (use \\n for newlines):"
        ), reply_markup={"inline_keyboard": [
            [{"text": "🔄 Reset to Default", "callback_data": "reset_num_bc_template", "style": "danger"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
        ]})

    elif data == "reset_num_bc_template":
        bot_settings["num_broadcast_template"] = "➖➖➖➖➖➖➖➖\n《 NEW NUMBERS 》\n➖➖➖➖➖➖➖➖\n{flag} {country} {app} {service}\n➖➖➖➖➖➖➖➖\n📤 Total Added: <b>{count}</b>\n➖➖➖➖➖➖➖➖\nUse /start to get your numbers!"
        save_db()
        answer_callback(call["id"], "✅ Template reset to default!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "system_settings", "id": "internal"})

    elif data == "fake_name_gen":
        answer_callback(call["id"], f"👤 {generate_fake_name()}", show_alert=True)

    elif data == "dxa_rename_label":
        user_states[chat_id] = "wait_dxa_label"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Current Label: <b>{bot_settings.get('dxa_label', 'Dragon')}</b>\n\nSend the new panel name (e.g. 'Dragon'):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "dxa_control", "style": "danger"}]]})

    elif data == "checker_settings":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>CHECKER SETTINGS</b>\n\nShows a colored status dot next to fetched numbers:\n🟢 Usable  •  🔵 Logged in elsewhere  •  🔴 Banned\n\nConfigure below:"), reply_markup=checker_settings_keyboard())

    elif data == "checker_toggle_enabled":
        bot_settings["checker_enabled"] = not bot_settings.get("checker_enabled", False)
        save_db()
        answer_callback(call["id"], f"✅ Checker: {'ON' if bot_settings['checker_enabled'] else 'OFF'}", show_alert=False)
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>CHECKER SETTINGS</b>"), reply_markup=checker_settings_keyboard())

    elif data == "checker_toggle_visible":
        bot_settings["checker_visible"] = not bot_settings.get("checker_visible", False)
        save_db()
        answer_callback(call["id"], f"✅ Status Dot: {'ON' if bot_settings['checker_visible'] else 'OFF'}", show_alert=False)
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>CHECKER SETTINGS</b>"), reply_markup=checker_settings_keyboard())

    elif data == "checker_set_api_url":
        user_states[chat_id] = "wait_checker_api_url"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Checker API URL (the number will be sent as a `number` query param):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "checker_settings", "style": "danger"}]]})

    elif data == "checker_set_api_key":
        user_states[chat_id] = "wait_checker_api_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Checker API Key (leave blank/send `-` if not needed):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "checker_settings", "style": "danger"}]]})

    elif data == "dxa_control":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, render_body_text(f"🐉 <b>{bot_settings.get('dxa_label','Dragon').upper()} CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())

    elif data == "dxa_toggle_w":
        bot_settings["withdraw_on"] = not bot_settings["withdraw_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🐉 <b>{bot_settings.get('dxa_label','Dragon').upper()} CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())

    elif data == "manage_w_methods":
        edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())

    elif data == "add_wm":
        user_states[chat_id] = "wait_for_add_wm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the name of the new Withdrawal Method:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_w_methods", "style": "danger"}]]})

    elif data.startswith("del_wm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["w_methods"]):
            del bot_settings["w_methods"][idx]
            save_db()
            answer_callback(call["id"], "✅ Method deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())

    # ─── PART 4: Processing Message Template editor ───────────────────
    elif data == "dxa_proc_template":
        cur_tpl = bot_settings.get("processing_msg_template", "").strip()
        preview = html.escape(cur_tpl) if cur_tpl else html.escape(_DEFAULT_PROCESSING_MSG)
        edit_message(chat_id, msg_id, render_body_text(
            "📋 <b>Processing Message Template</b>\n\n"
            f"Current message:\n<code>{preview}</code>\n\n"
            "This is shown while the bot is finding a number.\n"
            "HTML tags like &lt;b&gt;, &lt;i&gt;, &lt;code&gt; are supported.\n\n"
            "Tap <b>Edit Template</b> to change it, or <b>Restore Default</b> to reset:"
        ), reply_markup={"inline_keyboard": [
            [{"text": "🔄 Restore Default", "callback_data": "dxa_proc_template_reset", "style": "danger"}],
            [{"text": "✏️ Edit Template",   "callback_data": "dxa_proc_template_edit",  "style": "success"}],
            [{"text": "◀ Back", "icon_custom_emoji_id": "5267490665117275176",
              "callback_data": "btn_studio_main", "style": "danger"}],
        ]})

    elif data == "dxa_proc_template_reset":
        bot_settings["processing_msg_template"] = ""
        save_db()
        answer_callback(call["id"], "✅ Processing template restored to default!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text(
            "🎨 <b>Button Studio</b>\n\n"
            "Customize the name, emoji & color of every button in your bot.\n"
            "Changes apply bot-wide, instantly."
        ), reply_markup=btn_studio_main_keyboard())

    elif data == "dxa_proc_template_edit":
        user_states[chat_id] = "wait_proc_template"
        temp_data[chat_id]   = {"msg_id": msg_id}
        cur_tpl = bot_settings.get("processing_msg_template", "").strip() or _DEFAULT_PROCESSING_MSG
        edit_message(chat_id, msg_id, render_body_text(
            "✏️ <b>Edit Processing Template</b>\n\n"
            f"Current:\n<code>{html.escape(cur_tpl)}</code>\n\n"
            "Send the new template text (HTML supported).\n"
            "Example: <code>◈ PROCESSING ◈\n⚡ Allocating your number...</code>"
        ), reply_markup={"inline_keyboard": [[
            {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
             "callback_data": "dxa_proc_template", "style": "danger"}
        ]]})

    elif data.startswith("dxa_"):
        key = data.replace("dxa_", "")
        key_map = {"min_w": "min_withdraw", "otp_r": "otp_reward", "ref_r": "refer_reward", "cool": "cooldown", "num_req": "num_req", "num_share": "num_share", "sup_link": "support_link", "w_group": "w_group"}
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}
            user_states[chat_id] = "set_dxa"
            cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_dxa_edit", "style": "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>{key_map[key]}</code>:"), reply_markup=cancel_kb)
            answer_callback(call["id"])

    elif data == "dxa_money_emoji":
        user_states[chat_id] = "wait_money_emoji"
        temp_data[chat_id] = {"msg_id": msg_id}
        cur_char = bot_settings.get("money_emoji_char", "💸")
        cur_id = bot_settings.get("money_emoji_id", "5460978422111021593")
        edit_message(chat_id, msg_id, render_body_text(f"💸 <b>Money Emoji Setting</b>\n\nCurrent: <b>{cur_char}</b>\nEmoji ID: <code>{cur_id}</code>\n\nSend new emoji character (e.g. 💰💵🤑):"), reply_markup={"inline_keyboard": [
            [{"text": "Change Emoji ID", "callback_data": "dxa_money_emoji_id", "style": "primary"}],
            [{"text": "Cancel", "callback_data": "cancel_dxa_edit", "style": "danger"}]
        ]})
        answer_callback(call["id"])

    elif data == "dxa_money_emoji_id":
        user_states[chat_id] = "wait_money_emoji_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        cur_id = bot_settings.get("money_emoji_id", "5460978422111021593")
        edit_message(chat_id, msg_id, render_body_text(f"🆔 <b>Money Emoji ID</b>\n\nCurrent ID: <code>{cur_id}</code>\n\nSend new premium emoji ID (numeric):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": "cancel_dxa_edit", "style": "danger"}]]})
        answer_callback(call["id"])

    elif data == "dxa_toggle_blockquote":
        # PART 6 FIX: was routing to non-existent "dragon_exchange_panel" — fixed to "dxa_control"
        bot_settings["use_blockquote_in_group"] = not bot_settings.get("use_blockquote_in_group", True)
        save_db()
        status = "ON ✅" if bot_settings["use_blockquote_in_group"] else "OFF ❌"
        answer_callback(call["id"], f"💬 Group OTP Blockquote: {status}", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text(f"🐉 <b>{bot_settings.get('dxa_label','Dragon').upper()} CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())

    elif data.startswith("g_s_"):
        service = data.split("g_s_")[1]
        local_cnts = set([b["country"] for b in number_batches.values() if b["service"] == service and b["numbers"]])
        stex_cnts = set(bot_settings.get("stex_services", {}).get(service, {}).keys())
        voltx_cnts = set(bot_settings.get("voltx_services", {}).get(service, {}).keys())
        zenex_cnts = set(bot_settings.get("zenex_services", {}).get(service, {}).keys())
        yehub_cnts = set(bot_settings.get("yehub_services", {}).get(service, {}).keys())
        nexusx_cnts = set(bot_settings.get("nexusx_services", {}).get(service, {}).keys())
        _nmp_svc = bot_settings.get("numpanel_services", {}).get(service, [])
        numpanel_cnts = set(_nmp_svc) if isinstance(_nmp_svc, list) else set(_nmp_svc.keys())
        fastx_cnts = set(bot_settings.get("fastx_services", {}).get(service, {}).keys())
        nexaotp_cnts = set(bot_settings.get("nexaotp_services", {}).get(service, {}).keys())
        xeron_cnts = set(bot_settings.get("xeron_services", {}).get(service, {}).keys())
        all_countries = local_cnts.union(stex_cnts).union(voltx_cnts).union(zenex_cnts).union(yehub_cnts).union(nexusx_cnts).union(numpanel_cnts).union(fastx_cnts).union(nexaotp_cnts).union(xeron_cnts)
        
        c_msg = bot_settings["custom_messages"].get("select_country", {})
        raw_txt = c_msg.get("text", "📌 Select a country for {service}:").replace("{service}", service)
        txt = render_body_text(raw_txt)
        
        flags_db = bot_settings.get("premium_flags", {})
        money_char = get_money_emoji()
        money_eid = get_money_emoji_id()
        curr_sym = get_currency_sym()
        kb = []
        for c in sorted(all_countries):
            emoji_id = "5780471598922337683" # Default flag
            flag_char = ""
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                    flag_char = flag_data.get("char", "")
                    break
            reward = get_country_reward(service, c)
            reward_txt = f" {money_char}{reward}{curr_sym}" if reward > 0 else ""
            prefix = f"{flag_char} " if flag_char else ""
            btn_text = f"{prefix}{c}{reward_txt}"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"g_c_{service}_{c}", "style": "success"}])
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "get_number_menu", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data == "get_number_menu":
        # 🔙 Back button from country list → rebuild service list (edit in place, no new message)
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        yehub_srvs = set(bot_settings.get("yehub_services", {}).keys())
        nexusx_srvs = set(bot_settings.get("nexusx_services", {}).keys())
        numpanel_srvs = set(bot_settings.get("numpanel_services", {}).keys())
        fastx_srvs = set(bot_settings.get("fastx_services", {}).keys())
        nexaotp_srvs = set(bot_settings.get("nexaotp_services", {}).keys())
        xeron_srvs = set(bot_settings.get("xeron_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(yehub_srvs).union(nexusx_srvs).union(numpanel_srvs).union(fastx_srvs).union(nexaotp_srvs).union(xeron_srvs)

        if not all_services:
            answer_callback(call["id"], "❌ No services available!", show_alert=True)
            return

        c_msg = bot_settings["custom_messages"].get("get_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))
        kb = build_service_keyboard(all_services, c_msg)
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data.startswith("g_c_") or data.startswith("c_n_"):
        # ১. গ্লোবাল কুলডাউন চেক (সকল নাম্বার মেথডের জন্য)
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return
        
        # কুলডাউন আপডেট
        user_cooldowns[chat_id] = now
        
        # আগের নাম্বার এক্সপায়ার করা
        expire_previous_number(chat_id)

        # যদি সার্চ নাম্বার থেকে আসে
        if data.startswith("c_n_s_"):
            is_voltx_req = data.endswith("_vtx")
            is_zenex_req = data.endswith("_znx")
            is_stex_req = data.endswith("_stx")   # 🌟 Deep-link Stex panel flag
            is_yehub_req = data.endswith("_yhb")
            is_nexusx_req = data.endswith("_nxs")
            is_numpanel_req = data.endswith("_nmp")
            is_fastx_req = data.endswith("_fxt")
            is_nexaotp_req = data.endswith("_nxa")
            is_xeron_req = data.endswith("_xrn")
            has_suffix = is_voltx_req or is_zenex_req or is_stex_req or is_yehub_req or is_nexusx_req or is_numpanel_req or is_fastx_req or is_nexaotp_req or is_xeron_req
            clean_data = data[:-4] if has_suffix else data
            parts_s = clean_data.split("_", 4)
            
            query = parts_s[3] if len(parts_s) > 3 else ""
            service_from_cb = parts_s[4] if len(parts_s) > 4 else None
            
            allowed_countries = bot_settings.get("search_countries", [])
            voltx_allowed = bot_settings.get("voltx_search_countries", [])
            zenex_allowed = bot_settings.get("zenex_search_countries", [])
            yehub_allowed = bot_settings.get("yehub_search_countries", [])
            nexusx_allowed = bot_settings.get("nexusx_search_countries", [])
            numpanel_allowed = bot_settings.get("numpanel_search_countries", [])
            fastx_allowed = bot_settings.get("fastx_search_countries", [])
            nexaotp_allowed = bot_settings.get("nexaotp_search_countries", [])
            xeron_allowed = bot_settings.get("xeron_search_countries", [])
            
            is_stex_allowed = any(query.startswith(c) for c in allowed_countries) if allowed_countries else False
            is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
            is_zenex_allowed = any(query.startswith(c) for c in zenex_allowed) if zenex_allowed else False
            is_yehub_allowed = any(query.startswith(c) for c in yehub_allowed) if yehub_allowed else False
            is_nexusx_allowed = any(query.startswith(c) for c in nexusx_allowed) if nexusx_allowed else False
            is_numpanel_allowed = any(query.startswith(c) for c in numpanel_allowed) if numpanel_allowed else False
            is_fastx_allowed = any(query.startswith(c) for c in fastx_allowed) if fastx_allowed else False
            is_nexaotp_allowed = any(query.startswith(c) for c in nexaotp_allowed) if nexaotp_allowed else False
            is_xeron_allowed = any(query.startswith(c) for c in xeron_allowed) if xeron_allowed else False
            
            any_panel_req = has_suffix
            any_allowed = is_stex_allowed or is_voltx_allowed or is_zenex_allowed or is_yehub_allowed or is_nexusx_allowed or is_numpanel_allowed or is_fastx_allowed or is_nexaotp_allowed or is_xeron_allowed
            
            if not any_panel_req and not any_allowed:
                answer_callback(call["id"], "❌ This country code is not allowed for search!", show_alert=True)
                return
                
            edit_message(chat_id, msg_id, render_body_text(get_processing_msg()))
            wait_msg_id = msg_id
            
            found_indices = []
            for b_id, b_data in number_batches.items():
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))
            
            fetched_nums = []
            if not found_indices:
                api_found = False
                if is_voltx_req:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                payload = {"rid": query}
                                res = requests.post(f"{VOLTX_BASE_URL}/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    voltx_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    with _assign_lock: total_assigned_stats += 1
                                    break
                            except: continue
                elif is_zenex_req:
                    zenex_keys = bot_settings.get("zenex_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        for api_key in zenex_keys:
                            try:
                                headers = {"mapikey": api_key}
                                payload = {"range": query, "is_national": False, "remove_plus": False}
                                res = requests.post(f"{ZENEX_BASE_URL}/v1/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("full_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("number", "")).replace("+", "")
                                    if num_str:
                                        fetched_nums.append(num_str)
                                        zenex_assigned_numbers[num_str] = chat_id
                                        api_found = True
                                        with _assign_lock: total_assigned_stats += 1
                                        break
                            except: continue
                elif is_yehub_req:
                    yehub_keys = bot_settings.get("yehub_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        for api_key in yehub_keys:
                            try:
                                headers = {"authkey": api_key}
                                payload = {"range_id": query}
                                res = requests.post(f"{YEHUB_BASE_URL}/api/allocate_number", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                # YEHUB response: {"success": true, "data": {"full_number": "+88012345", ...}}
                                if resp_data.get("success") and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("full_number", "")).replace("+", "")
                                    if not num_str:
                                        num_str = str(resp_data["data"].get("national_number", "")).replace("+", "")
                                    if num_str:
                                        fetched_nums.append(num_str)
                                        yehub_assigned_numbers[num_str] = chat_id
                                        api_found = True
                                        with _assign_lock: total_assigned_stats += 1
                                        break
                            except: continue
                elif is_nexusx_req:
                    nexusx_keys = bot_settings.get("nexusx_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        for api_key in nexusx_keys:
                            try:
                                headers = {"Authorization": f"Bearer {api_key}"}
                                payload = {"range": query}
                                res = requests.post(f"{NEXUSX_BASE_URL}/api/v1/numbers", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                # NEXUS-X response: {"ok": true, "id": "...", "number": "+8801...", "status": "pending"}
                                if resp_data.get("ok") and resp_data.get("number"):
                                    num_str = str(resp_data["number"]).replace("+", "")
                                    if num_str:
                                        fetched_nums.append(num_str)
                                        nexusx_assigned_numbers[num_str] = chat_id
                                        api_found = True
                                        with _assign_lock: total_assigned_stats += 1
                                        break
                            except: continue
                elif is_numpanel_req:
                    numpanel_keys = bot_settings.get("numpanel_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        for api_key in numpanel_keys:
                            try:
                                headers = {"Authorization": f"Bearer {api_key}"}
                                # query = country name (admin stores country name as range for NumberPanel)
                                payload = {"service": service_from_cb or "WhatsApp", "country": query}
                                res = requests.post(f"{NUMPANEL_BASE_URL}/api/request_number", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                # NumberPanel response: {"success": true, "number": "+16282849090", "id": "tx_98765"}
                                if resp_data.get("success") and resp_data.get("number"):
                                    num_str = str(resp_data["number"]).replace("+", "")
                                    if num_str:
                                        fetched_nums.append(num_str)
                                        numpanel_assigned_numbers[num_str] = {"user": chat_id, "id": str(resp_data.get("id", ""))}
                                        api_found = True
                                        with _assign_lock: total_assigned_stats += 1
                                        break
                            except: continue
                elif is_fastx_req:
                    fastx_keys = bot_settings.get("fastx_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        for api_key in fastx_keys:
                            try:
                                headers = {"X-API-Key": api_key}
                                # Admin stores range with XXX suffix already (e.g. "26134XXX")
                                payload = {"range": query}
                                res = requests.post(f"{FASTX_BASE_URL}/api/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                # FASTX response: {"meta": {"code": 200}, "data": {"no_plus_number": "...", "national_number": "..."}}
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str:
                                        num_str = str(resp_data["data"].get("national_number", "")).replace("+", "")
                                    if num_str:
                                        fetched_nums.append(num_str)
                                        fastx_assigned_numbers[num_str] = chat_id
                                        api_found = True
                                        with _assign_lock: total_assigned_stats += 1
                                        break
                            except: continue
                elif is_nexaotp_req:
                    nexaotp_keys = list(bot_settings.get("nexaotp_keys", []))
                    random.shuffle(nexaotp_keys)
                    for _ in range(bot_settings.get("num_req", 1)):
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        for api_key in nexaotp_keys:
                            try:
                                headers = {"X-API-Key": api_key}
                                # NexaOTP: range-based payload (confirmed from working reference)
                                payload = {"range": query, "format": "normal"}
                                res = requests.post(f"{NEXAOTP_BASE_URL}/numbers/get", json=payload, headers=headers, timeout=15)
                                if res.status_code != 200: continue
                                resp_data = res.json()
                                # Response: {"success":true, "number":"+8801...", "number_id":"abc123"}
                                if resp_data.get("success") and resp_data.get("number"):
                                    num_str = str(resp_data["number"]).replace("+", "").strip()
                                    num_id = str(resp_data.get("number_id") or num_str)
                                    if num_str:
                                        fetched_nums.append(num_str)
                                        nexaotp_assigned_numbers[num_str] = {"user": chat_id, "id": num_id, "key": api_key}
                                        api_found = True
                                        with _assign_lock: total_assigned_stats += 1
                                        break
                            except: continue
                elif is_xeron_req:
                    xeron_keys = list(bot_settings.get("xeron_keys", []))
                    random.shuffle(xeron_keys)
                    mino_debug_info = []
                    for _ in range(bot_settings.get("num_req", 1)):
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        for api_key in xeron_keys:
                            # MINO SMS docs: POST /getnumber with JSON body.
                            mino_payload = {
                                "api_key": api_key,
                                "rid": query,
                                "national_format": 1,
                                "remove_plus": 1,
                            }
                            try:
                                res = requests.post(
                                    f"{MINO_BASE_URL}/getnumber",
                                    json=mino_payload,
                                    headers={"X-MINO-API-KEY": api_key},
                                    timeout=15,
                                )
                                safe_raw = res.text[:240].replace("<", "[").replace(">", "]")
                                mino_debug_info.append(f"/getnumber [{res.status_code}]: {safe_raw}")
                                if res.status_code not in (200, 201, 202):
                                    continue
                                try:
                                    resp_data = res.json()
                                except:
                                    continue
                                data_obj = resp_data.get("data") or {}
                                if isinstance(data_obj, list):
                                    data_obj = data_obj[0] if data_obj else {}
                                if not isinstance(data_obj, dict):
                                    data_obj = {}
                                num_str = str(
                                    data_obj.get("no_plus_number", "") or
                                    data_obj.get("full_number", "") or
                                    data_obj.get("number", "") or
                                    resp_data.get("number", "") or
                                    resp_data.get("phone", "") or
                                    resp_data.get("num", "")
                                ).replace("+", "").strip()
                                success = (
                                    resp_data.get("success") is True or
                                    str(resp_data.get("status", "")).lower() in ("success", "ok", "true")
                                )
                                if num_str and num_str.isdigit() and len(num_str) >= 7 and success:
                                    fetched_nums.append(num_str)
                                    xeron_assigned_numbers[num_str] = {"user": chat_id, "key": api_key}
                                    api_found = True
                                    with _assign_lock: total_assigned_stats += 1
                                    break
                            except Exception as mino_e:
                                mino_debug_info.append(f"ERR: {mino_e}")
                                continue
                            if api_found: break
                    # Send debug info to admin as plain text if number not found
                    if not api_found and mino_debug_info:
                        debug_lines = "\n\n".join(mino_debug_info[:4])
                        debug_text = f"🔴 MINO SMS getnumber DEBUG\nQuery: {query}\n\n{debug_lines}"
                        sent = send_message(OWNER_ID, debug_text)
                        if not sent:
                            send_message(OWNER_ID, f"MINO SMS debug (fallback): query={query} attempts={len(mino_debug_info)}")
                else:
                    stex_keys = bot_settings.get("stex_keys", [])
                    for _ in range(bot_settings.get("num_req", 1)):
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    stex_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    with _assign_lock: total_assigned_stats += 1
                                    break
                            except: continue
                        
                if not api_found:
                    answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
                    delete_message(chat_id, wait_msg_id)
                    return
                save_db()
            else:
                with _number_lock:  # 🔒 Full critical section: re-scan + assign under lock to prevent stale-index races
                    _fresh = []
                    for _bid, _bdata in number_batches.items():
                        for _i, _n in enumerate(_bdata["numbers"]):
                            if _n["num"].replace("+", "").startswith(query) and chat_id not in _n.get("used_by", []) and not _n.get("to_remove"):
                                _fresh.append((_bid, _i))
                    random.shuffle(_fresh)
                    for _bid, _i in _fresh:
                        if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                        _nums = number_batches.get(_bid, {}).get("numbers", [])
                        if _i >= len(_nums): continue
                        _n = _nums[_i]
                        if _n.get("to_remove") or chat_id in _n.get("used_by", []): continue
                        fetched_nums.append(_n["num"])
                        _n["shares"] += 1
                        _n["used_by"].append(chat_id)
                        with _assign_lock: total_assigned_stats += 1
                        if _n["shares"] >= bot_settings.get("num_share", 1):
                            _n["to_remove"] = True
                            used_numbers_list.append(_n["num"])
                    for _bid in number_batches:
                        number_batches[_bid]["numbers"] = [_n for _n in number_batches[_bid]["numbers"] if not _n.get("to_remove")]
                    save_db()

            kb = []
            if service_from_cb:
                app_full_name, _ = get_service_info_html(service_from_cb)
                emoji_id_srv = "5429151133899695790"
                _pack_app = find_pack_app(service_from_cb)
                if _pack_app and _pack_app.get("id"):
                    emoji_id_srv = _pack_app["id"]
                kb.append([{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id_srv, "callback_data": "ignore", "style": "success"}])

            # 🌟 v2: Apply blacklist filter to ALL API-fetched numbers
            _bl_s = bot_settings.get("number_blacklist", [])
            fetched_nums = [n for n in fetched_nums if str(n).replace("+","").strip() not in _bl_s and str(n) not in _bl_s]
            if not fetched_nums:
                answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
                delete_message(chat_id, msg_id)
                return

            flags_db = bot_settings.get("premium_flags", {})
            _wa_svc = service_from_cb or ""
            _wa_status_map = _wa_status_for(chat_id, fetched_nums) if _is_whatsapp_service_name(_wa_svc) else {}
            for num in fetched_nums:
                _, iso = get_flag_and_code(num)
                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data: emoji_id = flag_data["id"]; break
                if bot_settings.get("checker_enabled") and bot_settings.get("checker_visible") and bot_settings.get("checker_api_url"):
                    _chk2 = check_number_status(num)
                    _ns2 = "success" if _chk2 == "usable" else ("primary" if _chk2 == "logged_in" else ("danger" if _chk2 == "banned" else "primary"))
                else:
                    _ns2 = random.choice(["success", "primary", "danger"])
                _wa_st2 = _wa_status_map.get(re.sub(r"\D", "", str(num)))
                if _wa_st2:
                    emoji_id = WA_STATUS_EMOJI_IDS.get(_wa_st2, WA_STATUS_EMOJI_IDS["banned"])
                kb.append([{"text": display_num, "icon_custom_emoji_id": emoji_id, "copy_text": {"text": display_num}, "style": _ns2}])

            if _is_whatsapp_service_name(_wa_svc):
                kb.append(wa_checker_button_row(chat_id))
            
            if is_voltx_req: vtx_ext = "_vtx"
            elif is_zenex_req: vtx_ext = "_znx"
            elif is_stex_req: vtx_ext = "_stx"    # 🌟 Stex deep-link — preserve panel on Change Number
            elif is_yehub_req: vtx_ext = "_yhb"
            elif is_nexusx_req: vtx_ext = "_nxs"
            elif is_numpanel_req: vtx_ext = "_nmp"
            elif is_fastx_req: vtx_ext = "_fxt"
            elif is_nexaotp_req: vtx_ext = "_nxa"
            elif is_xeron_req: vtx_ext = "_xrn"
            else: vtx_ext = ""
            srv_ext = f"_{service_from_cb}" if service_from_cb else ""
            _life = bot_settings.get("num_life_minutes", 15)
            # 🌟 U5: editable/hideable waiting text
            _wait_txt = bot_settings.get("num_waiting_text", "").strip()
            if not _wait_txt: _wait_txt = f"⚡ Active {_life}min ▸ Awaiting OTP signal"
            if not bot_settings.get("num_waiting_hidden", False):
                kb.insert(0, [{"text": _wait_txt, "callback_data": "ignore", "style": "success"}])
            # 🌟 F1: populate instant owner lookup map (search number path)
            for _fn in fetched_nums:
                number_to_owner_map[str(_fn).replace("+","").strip()] = chat_id
            if bot_settings.get("allow_multi_number", False) and chat_id in user_active_sessions:
                user_active_sessions[chat_id]["nums"].extend(fetched_nums)
            else:
                user_active_sessions[chat_id] = {"msg_id": wait_msg_id, "nums": fetched_nums}
            kb.append([{"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{srv_ext}{vtx_ext}", "style": "danger"},
                       {"text": "OTP Group", "icon_custom_emoji_id": "5285087932107989972", "url": bot_settings["otp_link"], "style": "primary"}])
            
            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns: 
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
            kb.append([{"text": "Close", "icon_custom_emoji_id": "5258226313285607065", "callback_data": "close_msg", "style": "danger"}])
            
            edit_message(chat_id, wait_msg_id, ".", reply_markup={"inline_keyboard": kb})
            # session already set above; just ensure msg_id is updated
            if chat_id in user_active_sessions:
                user_active_sessions[chat_id]["msg_id"] = wait_msg_id
            return

        # যদি আপলোড করা বা সার্ভিস থেকে আসে
        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        available_indices = []
        # Check Local Stock First
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country:
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        # IF NO LOCAL STOCK, Check StexSMS, Voltx, Zenex & New Panel Services
        if not available_indices:
            stex_srv_data = bot_settings.get("stex_services", {}).get(service, {}).get(country)
            voltx_srv_data = bot_settings.get("voltx_services", {}).get(service, {}).get(country)
            zenex_srv_data = bot_settings.get("zenex_services", {}).get(service, {}).get(country)
            yehub_srv_data = bot_settings.get("yehub_services", {}).get(service, {}).get(country)
            nexusx_srv_data = bot_settings.get("nexusx_services", {}).get(service, {}).get(country)
            _nmp_countries = bot_settings.get("numpanel_services", {}).get(service, [])
            if isinstance(_nmp_countries, dict): _nmp_countries = list(_nmp_countries.keys())
            numpanel_srv_data = country in _nmp_countries
            fastx_srv_data = bot_settings.get("fastx_services", {}).get(service, {}).get(country)
            nexaotp_srv_data = bot_settings.get("nexaotp_services", {}).get(service, {}).get(country)
            xeron_srv_data = bot_settings.get("xeron_services", {}).get(service, {}).get(country)
            
            target_range = None
            is_voltx = False
            is_zenex = False
            is_yehub = False
            is_nexusx = False
            is_numpanel = False
            is_fastx = False
            is_nexaotp = False
            is_xeron = False
            
            if stex_srv_data and len(stex_srv_data) > 0:
                target_range = random.choice(stex_srv_data)
            elif voltx_srv_data and len(voltx_srv_data) > 0:
                target_range = random.choice(voltx_srv_data)
                is_voltx = True
            elif zenex_srv_data and len(zenex_srv_data) > 0:
                target_range = random.choice(zenex_srv_data)
                is_zenex = True
            elif yehub_srv_data and len(yehub_srv_data) > 0:
                target_range = random.choice(yehub_srv_data)
                is_yehub = True
            elif nexusx_srv_data and len(nexusx_srv_data) > 0:
                target_range = random.choice(nexusx_srv_data)
                is_nexusx = True
            elif numpanel_srv_data:
                # NumPanel: no ranges — country name itself is the target
                target_range = country
                is_numpanel = True
            elif fastx_srv_data and len(fastx_srv_data) > 0:
                target_range = random.choice(fastx_srv_data)
                is_fastx = True
            elif nexaotp_srv_data and len(nexaotp_srv_data) > 0:
                target_range = random.choice(nexaotp_srv_data)
                is_nexaotp = True
            elif xeron_srv_data and len(xeron_srv_data) > 0:
                target_range = random.choice(xeron_srv_data)
                is_xeron = True
                
            if target_range:
                user_cooldowns[chat_id] = 0
                if is_voltx: vtx_flag = "_vtx"
                elif is_zenex: vtx_flag = "_znx"
                elif is_yehub: vtx_flag = "_yhb"
                elif is_nexusx: vtx_flag = "_nxs"
                elif is_numpanel: vtx_flag = "_nmp"
                elif is_fastx: vtx_flag = "_fxt"
                elif is_nexaotp: vtx_flag = "_nxa"
                elif is_xeron: vtx_flag = "_xrn"
                else: vtx_flag = ""
                handle_callback({"message": call["message"], "data": f"c_n_s_{target_range}_{service}{vtx_flag}", "id": call["id"]})
                return
            else:
                answer_callback(call["id"], "❌ Number out of stock or range missing!", show_alert=True)
                if data.startswith("c_n_"): delete_message(chat_id, msg_id)
                return

        with _number_lock:  # 🔒 Full critical section: re-scan + assign under lock to prevent stale-index races
            _fresh = []
            for _bid, _bdata in number_batches.items():
                if _bdata["service"] == service and _bdata["country"] == country:
                    for _i, _n in enumerate(_bdata["numbers"]):
                        if chat_id not in _n.get("used_by", []) and not _n.get("to_remove"):
                            _fresh.append((_bid, _i))
            random.shuffle(_fresh)

            fetched_nums = []
            for _bid, _i in _fresh:
                if len(fetched_nums) >= bot_settings["num_req"]: break
                _nums = number_batches.get(_bid, {}).get("numbers", [])
                if _i >= len(_nums): continue
                _n = _nums[_i]
                if _n.get("to_remove") or chat_id in _n.get("used_by", []): continue

                # 🌟 v2: Number Blacklist check
                _bl = bot_settings.get("number_blacklist", [])
                if str(_n["num"]).replace("+","").strip() in _bl or _n["num"] in _bl:
                    continue
                fetched_nums.append(_n["num"])
                _n["shares"] += 1
                _n["used_by"].append(chat_id)
                with _assign_lock: total_assigned_stats += 1

                if _n["shares"] >= bot_settings.get("num_share", 1):
                    _n["to_remove"] = True
                    used_numbers_list.append(_n["num"])

            for _bid in number_batches:
                number_batches[_bid]["numbers"] = [_n for _n in number_batches[_bid]["numbers"] if not _n.get("to_remove")]
            save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            if data.startswith("c_n_"): delete_message(chat_id, msg_id)
            return

        app_full_name, _ = get_service_info_html(service)
        emoji_id = "5429151133899695790"
        apps_db = bot_settings.get("premium_apps", {})
        _pack_app = find_pack_app(service)
        if _pack_app and _pack_app.get("id"):
            emoji_id = _pack_app["id"]
        kb = [[{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id, "callback_data": "ignore", "style": "success"}]]
        
        flags_db = bot_settings.get("premium_flags", {})
        _wa_status_map = _wa_status_for(chat_id, fetched_nums) if _is_whatsapp_service_name(service) else {}
        for num in fetched_nums:
            _, iso = get_flag_and_code(num)
            display_num = f"+{num}" if not num.startswith("+") else num
            
            emoji_id = "5780471598922337683" # Default Flag
            for flag_code, flag_data in flags_db.items():
                if iso == flag_data.get("iso"):
                    if "id" in flag_data: emoji_id = flag_data["id"]
                    break
            # 🌟 U1: full-colored number button (green/red/blue based on checker status)
            _ck_status = check_number_status(num) if bot_settings.get("checker_enabled") else None
            _ck_style = {"usable": "success", "banned": "danger", "logged_in": "primary"}.get(_ck_status, "primary")
            if bot_settings.get("checker_enabled") and bot_settings.get("checker_visible") and bot_settings.get("checker_api_url"):
                _chk3 = check_number_status(num)
                _ck_style = "success" if _chk3 == "usable" else ("primary" if _chk3 == "logged_in" else ("danger" if _chk3 == "banned" else "primary"))
            else:
                _ck_style = random.choice(["success", "primary", "danger"])
            _wa_st = _wa_status_map.get(re.sub(r"\D", "", str(num)))
            if _wa_st:
                emoji_id = WA_STATUS_EMOJI_IDS.get(_wa_st, WA_STATUS_EMOJI_IDS["banned"])
            kb.append([{"text": display_num, "icon_custom_emoji_id": emoji_id, "copy_text": {"text": display_num}, "style": _ck_style}])

        if _is_whatsapp_service_name(service):
            kb.append(wa_checker_button_row(chat_id))
            
        _life = bot_settings.get("num_life_minutes", 15)
        # 🌟 U5: editable/hideable waiting text
        _wait_txt2 = bot_settings.get("num_waiting_text", "").strip()
        if not _wait_txt2: _wait_txt2 = f"⚡ Active {_life}min ▸ Awaiting OTP signal"
        if not bot_settings.get("num_waiting_hidden", False):
            kb.insert(0, [{"text": _wait_txt2, "callback_data": "ignore", "style": "success"}])
        kb.extend(bs_group_layout("otp", {
            "otp_change": bs_button(
                "otp_change", "Change Number",
                callback_data=f"c_n_{service}_{country}",
                default_emoji="5465368548702446780", default_style="danger"
            ),
            "otp_group": bs_button(
                "otp_group", "OTP Group",
                url=bot_settings["otp_link"],
                default_emoji="5285087932107989972", default_style="primary"
            ),
        }))
                   
        c_btns = bot_settings["custom_messages"].get("get_number", {}).get("buttons", [])
        for c_b in c_btns: 
            b_copy = c_b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([bs_button(
            "btn_close", "Close", callback_data="close_msg",
            default_emoji="5258226313285607065", default_style="danger"
        )])
        
        text_numbers = "."
        # সবসময় মেসেজ ইডিট করবে (Change Number করলেও নতুন মেসেজ আসবে না)
        try:
            edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched_nums}
        except:
            # যদি মেসেজ ইডিট করা সম্ভব না হয় (যেমন অনেক আগের মেসেজ), তবে নতুন মেসেজ দিবে
            msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
            if msg_res and "result" in msg_res:
                user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}


    # ═══════════════════════════════════════════════════════
    # 🌟 Sakil OTP & Verify Zone v2 — BUTTON STUDIO CALLBACKS
    # ═══════════════════════════════════════════════════════
    elif data == "btn_studio_main":
        edit_message(chat_id, msg_id, render_body_text(
            "🎨 <b>Button Studio</b>\n\n"
            "Customize the name, emoji & color of every button in your bot.\n"
            "Changes apply bot-wide, instantly."
        ), reply_markup=btn_studio_main_keyboard())

    elif data.startswith("bs_group_"):
        grp = data.replace("bs_group_", "")
        gnames = {"menu":"📱 Main Menu","otp":"💬 OTP","adm":"🛡 Admin","sub":"💳 Subscription","sys":"🔘 System"}
        edit_message(chat_id, msg_id, render_body_text(
            f"🎨 <b>Button Studio — {gnames.get(grp,'?')}</b>\n\nSelect a button to edit:"
        ), reply_markup=btn_studio_group_keyboard(grp))

    elif data.startswith("bs_edit_"):
        bkey = data[len("bs_edit_"):]
        if bkey in _BS_REGISTRY:
            bname, bemoji, bstyle = bs_get(bkey)
            edit_message(chat_id, msg_id, render_body_text(
                f"🎨 <b>Editing: {html.escape(bname)}</b>\n\n"
                f"Emoji ID: <code>{bemoji}</code>\nColor: <b>{bstyle}</b>"
            ), reply_markup=btn_studio_edit_keyboard(bkey))
        else:
            answer_callback(call["id"], "⚠️ Unknown button!", show_alert=True)

    elif data.startswith("bs_setname_"):
        bkey = data[len("bs_setname_"):]
        user_states[chat_id] = "wait_bs_name"
        temp_data[chat_id]   = {"msg_id": msg_id, "bs_key": bkey}
        bname, _, _ = bs_get(bkey)
        edit_message(chat_id, msg_id, render_body_text(
            f"✏️ <b>Rename Button</b>\n\nCurrent: <code>{html.escape(bname)}</code>\n\nSend new name (max 25 chars):"
        ), reply_markup={"inline_keyboard": [[
            {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
             "callback_data": "btn_studio_main", "style": "danger"}
        ]]})

    elif data.startswith("bs_setemoji_"):
        bkey = data[len("bs_setemoji_"):]
        user_states[chat_id] = "wait_bs_emoji"
        temp_data[chat_id]   = {"msg_id": msg_id, "bs_key": bkey}
        _, cur_eid, _ = bs_get(bkey)
        edit_message(chat_id, msg_id, render_body_text(
            f"🎭 <b>Change Emoji</b>\n\nCurrent ID: <code>{cur_eid}</code>\n\n"
            "Send a Premium Emoji or paste its numeric ID:"
        ), reply_markup={"inline_keyboard": [[
            {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
             "callback_data": "btn_studio_main", "style": "danger"}
        ]]})

    elif data.startswith("bs_setstyle_"):
        rest = data[len("bs_setstyle_"):]
        last_ = rest.rfind("_")
        if last_ != -1:
            bkey2, nstyle = rest[:last_], rest[last_+1:]
            if bkey2 in _BS_REGISTRY and nstyle in ("primary","success","danger"):
                bot_settings.setdefault("btn_studio", {}).setdefault(bkey2, {})["style"] = nstyle
                save_db()
                answer_callback(call["id"], f"✅ Color → {nstyle}", show_alert=False)
                edit_message(chat_id, msg_id, render_body_text("🎨 <b>Button Studio</b>"),
                             reply_markup=btn_studio_edit_keyboard(bkey2))

    elif data.startswith("bs_reset1_"):
        bkey = data[len("bs_reset1_"):]
        bot_settings.setdefault("btn_studio", {}).pop(bkey, None)
        save_db()
        answer_callback(call["id"], "✅ Reset to default!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("🎨 <b>Button Studio</b>"),
                     reply_markup=btn_studio_main_keyboard())

    elif data == "bs_reset_all":
        bot_settings["btn_studio"] = {}
        bot_settings["btn_studio_row_layout"] = {}
        bot_settings["btn_studio_order"] = {}
        save_db()
        answer_callback(call["id"], "✅ All buttons reset!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("🎨 <b>Button Studio</b>"),
                     reply_markup=btn_studio_main_keyboard())

    # ─── PART 2: Row Layout per group ─────────────────────────────────
    elif data.startswith("bs_rowlayout_"):
        # bs_rowlayout_{group}_{n}
        parts = data.split("_", 3)  # ["bs","rowlayout",group,n]
        if len(parts) == 4:
            _, _, grp_rl, n_str = parts
            try:
                n_rl = int(n_str)
                bot_settings.setdefault("btn_studio_row_layout", {})[grp_rl] = n_rl
                save_db()
                answer_callback(call["id"], f"✅ Layout: {n_rl} per row", show_alert=False)
            except ValueError:
                pass
            gnames = {"menu":"📱 Main Menu","otp":"💬 OTP","adm":"🛡 Admin","sub":"💳 Subscription","sys":"🔘 System"}
            edit_message(chat_id, msg_id, render_body_text(
                f"🎨 <b>Button Studio — {gnames.get(grp_rl,'?')}</b>\n\nSelect a button to edit:"
            ), reply_markup=btn_studio_group_keyboard(grp_rl))

    # ─── PART 2: Move button up / down within its group ───────────────
    elif data.startswith("bs_moveup_") or data.startswith("bs_movedown_"):
        direction = "up" if data.startswith("bs_moveup_") else "down"
        bkey_move = data[len("bs_moveup_"):] if direction == "up" else data[len("bs_movedown_"):]
        _grp_move = next((g for g, ks in _BS_GROUP_DEFAULT_KEYS.items() if bkey_move in ks), None)
        if _grp_move:
            ordered = list(_bs_group_keys(_grp_move))
            idx_m = ordered.index(bkey_move) if bkey_move in ordered else -1
            if direction == "up" and idx_m > 0:
                ordered[idx_m - 1], ordered[idx_m] = ordered[idx_m], ordered[idx_m - 1]
            elif direction == "down" and idx_m >= 0 and idx_m < len(ordered) - 1:
                ordered[idx_m + 1], ordered[idx_m] = ordered[idx_m], ordered[idx_m + 1]
            bot_settings.setdefault("btn_studio_order", {})[_grp_move] = ordered
            save_db()
            answer_callback(call["id"], f"✅ Moved {'up' if direction=='up' else 'down'}!", show_alert=False)
        edit_message(chat_id, msg_id, render_body_text(
            f"🎨 <b>Editing: {html.escape(bs_get(bkey_move)[0])}</b>"
        ), reply_markup=btn_studio_edit_keyboard(bkey_move))

    # ─── PART 1: API Panels Menu ──────────────────────────────────────
    elif data == "api_panels_menu":
        edit_message(chat_id, msg_id, render_body_text(
            "🗂 <b>API PANELS</b>\n\n"
            "Select a panel to manage its keys and settings:"
        ), reply_markup=api_panels_menu_keyboard())

    # ═══════════════════════════════════════════════════════
    # 🌟 Sakil OTP & Verify Zone v2 — NUMBER BLACKLIST CALLBACKS
    # ═══════════════════════════════════════════════════════
    elif data == "manage_blacklist":
        bl = bot_settings.get("number_blacklist", [])
        edit_message(chat_id, msg_id, render_body_text(
            f"🚫 <b>Number Blacklist</b>\n\nBlacklisted numbers are never assigned to users.\n"
            f"Total blocked: <b>{len(bl)}</b>"
        ), reply_markup=blacklist_keyboard())

    elif data == "bl_add":
        user_states[chat_id] = "wait_bl_add"
        temp_data[chat_id]   = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            "🚫 <b>Add to Blacklist</b>\n\nSend phone number(s) to block.\n<i>One per line. + prefix optional.</i>"
        ), reply_markup={"inline_keyboard": [[
            {"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176",
             "callback_data": "manage_blacklist", "style": "danger"}
        ]]})

    elif data.startswith("bl_del_"):
        try:
            bi = int(data.split("_")[2])
            bl = bot_settings.get("number_blacklist", [])
            if 0 <= bi < len(bl):
                removed = bl.pop(bi)
                bot_settings["number_blacklist"] = bl
                save_db()
                answer_callback(call["id"], f"✅ {removed} removed!", show_alert=True)
        except: pass
        edit_message(chat_id, msg_id, render_body_text("🚫 <b>Number Blacklist</b>"),
                     reply_markup=blacklist_keyboard())

    elif data == "bl_clear":
        bot_settings["number_blacklist"] = []
        save_db()
        answer_callback(call["id"], "✅ Blacklist cleared!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("🚫 <b>Number Blacklist</b>"),
                     reply_markup=blacklist_keyboard())

    elif data == "bl_dl":
        bl = bot_settings.get("number_blacklist", [])
        send_document(chat_id, "blacklist.txt", "\n".join(bl).encode("utf-8"))
        answer_callback(call["id"], "✅ File sent!")

    # ═══════════════════════════════════════════════════════
    # 🌟 Sakil OTP & Verify Zone v2 — PANEL HEALTH SETTINGS
    # ═══════════════════════════════════════════════════════
    elif data == "panel_health_settings":
        cur_m = bot_settings.get("panel_health_alert_min", 30)
        edit_message(chat_id, msg_id, render_body_text(
            f"🔔 <b>Panel Health Alert</b>\n\n"
            f"Alerts admins if a panel has no OTP activity for X minutes.\n"
            f"Current: <b>{cur_m} min</b> ({'Disabled' if cur_m==0 else 'Active'})"
        ), reply_markup={"inline_keyboard": [
            [{"text": "15 min", "callback_data": "ph_set_15", "style": "primary"},
             {"text": "30 min", "callback_data": "ph_set_30", "style": "success"},
             {"text": "60 min", "callback_data": "ph_set_60", "style": "primary"}],
            [{"text": "2 hours", "callback_data": "ph_set_120", "style": "primary"},
             {"text": "⛔ Disable", "callback_data": "ph_set_0", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176",
              "callback_data": "system_settings", "style": "danger"}]
        ]})

    elif data.startswith("ph_set_"):
        val = int(data.replace("ph_set_", ""))
        bot_settings["panel_health_alert_min"] = val
        save_db()
        lbl = "Disabled" if val == 0 else f"{val} min"
        answer_callback(call["id"], f"✅ Panel health: {lbl}", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text(f"🔔 Panel health set to: <b>{lbl}</b>"),
                     reply_markup={"inline_keyboard": [[
                         {"text": "Back", "icon_custom_emoji_id": "5267490665117275176",
                          "callback_data": "panel_health_settings", "style": "danger"}
                     ]]})

    # ═══════════════════════════════════════════════════════
    # 🌟 SERVICE DESIGN — Button Studio sub-section
    # ═══════════════════════════════════════════════════════
    elif data == "svc_design_main":
        # Collect current services list to show per-service color buttons
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs  = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        yehub_srvs = set(bot_settings.get("yehub_services", {}).keys())
        nexusx_srvs = set(bot_settings.get("nexusx_services", {}).keys())
        numpanel_srvs = set(bot_settings.get("numpanel_services", {}).keys())
        fastx_srvs = set(bot_settings.get("fastx_services", {}).keys())
        nexaotp_srvs = set(bot_settings.get("nexaotp_services", {}).keys())
        xeron_srvs = set(bot_settings.get("xeron_services", {}).keys())
        all_svc = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(
            yehub_srvs).union(nexusx_srvs).union(numpanel_srvs).union(fastx_srvs).union(
            nexaotp_srvs).union(xeron_srvs)
        per_row = int(bot_settings.get("service_btn_row", 1))
        edit_message(chat_id, msg_id, render_body_text(
            "🎨 <b>Service Design</b>\n\n"
            f"📏 <b>Buttons per row:</b> {per_row}\n"
            "🎨 Tap any service button to cycle its color:\n"
            "🔷 Blue  →  🟩 Green  →  🟥 Red  →  🔷 Blue\n\n"
            "<i>Changes apply instantly to the service selection screen.</i>"
        ), reply_markup=svc_design_keyboard(all_svc))

    elif data.startswith("svcd_row_"):
        # svcd_row_{n}  — set buttons per row (1/2/3)
        try:
            n_row = int(data.split("_")[-1])
            n_row = max(1, min(3, n_row))
            bot_settings["service_btn_row"] = n_row
            save_db()
            answer_callback(call["id"], f"✅ Layout: {n_row} per row", show_alert=False)
        except ValueError:
            pass
        # Refresh the Service Design screen
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs  = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        yehub_srvs = set(bot_settings.get("yehub_services", {}).keys())
        nexusx_srvs = set(bot_settings.get("nexusx_services", {}).keys())
        numpanel_srvs = set(bot_settings.get("numpanel_services", {}).keys())
        fastx_srvs = set(bot_settings.get("fastx_services", {}).keys())
        nexaotp_srvs = set(bot_settings.get("nexaotp_services", {}).keys())
        xeron_srvs = set(bot_settings.get("xeron_services", {}).keys())
        all_svc = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(
            yehub_srvs).union(nexusx_srvs).union(numpanel_srvs).union(fastx_srvs).union(
            nexaotp_srvs).union(xeron_srvs)
        per_row = int(bot_settings.get("service_btn_row", 1))
        edit_message(chat_id, msg_id, render_body_text(
            "🎨 <b>Service Design</b>\n\n"
            f"📏 <b>Buttons per row:</b> {per_row}\n"
            "🎨 Tap any service button to cycle its color:\n"
            "🔷 Blue  →  🟩 Green  →  🟥 Red  →  🔷 Blue\n\n"
            "<i>Changes apply instantly to the service selection screen.</i>"
        ), reply_markup=svc_design_keyboard(all_svc))

    elif data.startswith("svcd_color_"):
        # svcd_color_{service_name}_{next_style}
        # service name may contain underscores, so strip only the LAST part as style
        rest = data[len("svcd_color_"):]
        last_ = rest.rfind("_")
        if last_ != -1:
            svc_name  = rest[:last_]
            nxt_style = rest[last_+1:]
            if nxt_style in ("primary", "success", "danger"):
                bot_settings.setdefault("service_design", {})[svc_name] = nxt_style
                save_db()
                style_label = {"primary": "Blue 🔷", "success": "Green 🟩", "danger": "Red 🟥"}
                answer_callback(call["id"], f"✅ {svc_name} → {style_label.get(nxt_style,'?')}", show_alert=False)
        # Refresh screen
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs  = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        yehub_srvs = set(bot_settings.get("yehub_services", {}).keys())
        nexusx_srvs = set(bot_settings.get("nexusx_services", {}).keys())
        numpanel_srvs = set(bot_settings.get("numpanel_services", {}).keys())
        fastx_srvs = set(bot_settings.get("fastx_services", {}).keys())
        nexaotp_srvs = set(bot_settings.get("nexaotp_services", {}).keys())
        xeron_srvs = set(bot_settings.get("xeron_services", {}).keys())
        all_svc = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(
            yehub_srvs).union(nexusx_srvs).union(numpanel_srvs).union(fastx_srvs).union(
            nexaotp_srvs).union(xeron_srvs)
        per_row = int(bot_settings.get("service_btn_row", 1))
        edit_message(chat_id, msg_id, render_body_text(
            "🎨 <b>Service Design</b>\n\n"
            f"📏 <b>Buttons per row:</b> {per_row}\n"
            "🎨 Tap any service button to cycle its color:\n"
            "🔷 Blue  →  🟩 Green  →  🟥 Red  →  🔷 Blue\n\n"
            "<i>Changes apply instantly to the service selection screen.</i>"
        ), reply_markup=svc_design_keyboard(all_svc))

    elif data == "svcd_reset":
        bot_settings["service_design"] = {}
        bot_settings["service_btn_row"] = 1
        save_db()
        answer_callback(call["id"], "✅ Service Design reset to default!", show_alert=True)
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs  = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        yehub_srvs = set(bot_settings.get("yehub_services", {}).keys())
        nexusx_srvs = set(bot_settings.get("nexusx_services", {}).keys())
        numpanel_srvs = set(bot_settings.get("numpanel_services", {}).keys())
        fastx_srvs = set(bot_settings.get("fastx_services", {}).keys())
        nexaotp_srvs = set(bot_settings.get("nexaotp_services", {}).keys())
        xeron_srvs = set(bot_settings.get("xeron_services", {}).keys())
        all_svc = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(
            yehub_srvs).union(nexusx_srvs).union(numpanel_srvs).union(fastx_srvs).union(
            nexaotp_srvs).union(xeron_srvs)
        edit_message(chat_id, msg_id, render_body_text(
            "🎨 <b>Service Design</b>\n\n"
            "📏 <b>Buttons per row:</b> 1\n"
            "🎨 Tap any service button to cycle its color:\n"
            "🔷 Blue  →  🟩 Green  →  🟥 Red  →  🔷 Blue\n\n"
            "<i>Changes apply instantly to the service selection screen.</i>"
        ), reply_markup=svc_design_keyboard(all_svc))

    # ═══════════════════════════════════════════════════════
    # 🌟 Live Stats Dashboard (new admin panel button)
    # ═══════════════════════════════════════════════════════
    elif data == "panel_dashboard":
        avail = sum(len(b["numbers"]) for b in number_batches.values())
        panels_on = sum(1 for p in bot_settings.get("panels",[]) if p.get("status")=="ON")
        dash_txt = (
            f"◈━━━━━━━━━━━━━━━━━━━◈\n"
            f"📊 <b>LIVE DASHBOARD</b>\n"
            f"◈━━━━━━━━━━━━━━━━━━━◈\n"
            f"👥 Users:         <b>{len(all_known_users)}</b>\n"
            f"📦 Available:     <b>{avail}</b>\n"
            f"📈 Assigned:      <b>{total_assigned_stats}</b>\n"
            f"🖥 Active Panels: <b>{panels_on}</b>\n"
            f"🔄 Sessions:      <b>{len(user_active_sessions)}</b>\n"
            f"◈━━━━━━━━━━━━━━━━━━━◈"
        )
        edit_message(chat_id, msg_id, render_body_text(dash_txt), reply_markup={"inline_keyboard": [[
            {"text": "🔄 Refresh", "callback_data": "panel_dashboard", "style": "success"},
            {"text": "Back", "icon_custom_emoji_id": "5267490665117275176",
             "callback_data": "back_to_admin", "style": "danger"}
        ]]})

    elif data.startswith("wapp_") or data.startswith("wrej_"):
        # অ্যাডমিন চেক (User ID চেক করতে হবে)
        user_id_clicked = call["from"]["id"]
        if not is_admin(user_id_clicked):
            answer_callback(call["id"], "🚫 Only Bot Admins can process withdrawals!", show_alert=True)
            return
            
        action = "APPROVE" if data.startswith("wapp_") else "REJECT"
        req_id = data.replace("wapp_", "").replace("wrej_", "")
        
        if req_id in pending_withdrawals:
            req_data = pending_withdrawals[req_id]
            u_id, amt = req_data["user_id"], req_data["amount"]
            num = req_data["number"]
            full_name = req_data.get("full_name", u_id)
            
            if action == "APPROVE" and len(num) >= 7:
                masked_num = f"{num[:4]}❖DRGN❖{num[-3:]}"
            else:
                masked_num = num
            
            status_text = "APPROVED" if action == "APPROVE" else "REJECTED"
            emoji_icon_id = "5462919317832082236" if action == "APPROVE" else "5258226313285607065"
            new_text = f"🎙 <b>WITHDRAWAL {status_text}</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={u_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amt} {get_currency_sym()}\n🍏 <b>NUMBER:</b> <code>{masked_num}</code>\n🏦 <b>METHOD:</b> {req_data['method']}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"
            
            kb = {"inline_keyboard": [[{"text": status_text, "icon_custom_emoji_id": emoji_icon_id, "callback_data": "ignore", "style": "success" if action == "APPROVE" else "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(new_text), reply_markup=kb)
            
            if action == "REJECT":
                update_balance(u_id, amt) 
                send_message(u_id, render_body_text(f"❌ Your {amt} {get_currency_sym()} withdrawal request was rejected. Balance refunded."))
            else:
                send_message(u_id, render_body_text(f"{PEM['ok']} Your {amt} {get_currency_sym()} withdrawal request has been paid successfully!"))
            
            if db:
                try: db.collection('withdrawals').document(req_id).update({"status": "approved" if action == "APPROVE" else "rejected"})
                except: pass
                
            del pending_withdrawals[req_id]
        else:
            answer_callback(call["id"], "❌ Request already processed!", show_alert=True)

# ==========================================
# Polling Loop
# ==========================================
def poll_otp_with_status(number_id, num_str, owner_id, api_key):
    headers = {"X-API-Key": api_key}
    for _ in range(150): # 150 * 4 seconds = 10 Minutes Polling
        try:
            res = requests.get(f"{STEX_BASE_URL}/api/v1/numbers/{number_id}/sms", headers=headers, timeout=10)
            data = res.json()
            if data.get("success") and data.get("otp"):
                otp = str(data["otp"])
                msg_text = data.get("message", f"Your code is {otp}")
                
                # 🌟 সম্পূর্ণ মেসেজ থেকে ড্যাশসহ বা বড় OTP খোঁজার ফিক্স
                extracted_otp = extract_otp_code(msg_text)
                if extracted_otp and len(extracted_otp) > len(otp):
                    otp = extracted_otp
                    
                # 🌟 সম্পূর্ণ মেসেজ থেকে সার্ভিস/অ্যাপ চেনার ফিক্স
                app_name = data.get("service", "StexSMS Service")
                detected_app = detect_service(msg_text)
                if detected_app:
                    app_name = detected_app
                
                unique_id = f"POLL_{number_id}_{otp}"
                if unique_id not in processed_otps:
                    processed_otps.add(unique_id)
                    
                    char, iso = get_flag_and_code(num_str)
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                    
                    global recent_traffic
                    current_time = time.time()
                    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                    recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num_str, "time": current_time})
                    save_local_db()
                    
                    display_num = f"+{num_str}" if not str(num_str).startswith("+") else str(num_str)
                    masked = mask_number(display_num)
                    lang = detect_language(msg_text)
                    
                    grp_msg = render_otp_msg(num_str, otp, app_full_name, msg_text, for_group=True)
                    for fw in bot_settings.get("fw_groups", []):
                        send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=app_full_name)})
                    reward = float(bot_settings.get("otp_reward", 0.0))
                    if reward > 0: update_balance(owner_id, reward)
                    send_message(owner_id, render_otp_msg(num_str, otp, app_full_name, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=app_full_name)})
                    
                    if db:
                        try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                        except: pass
                break
        except: pass
        time.sleep(4)

def voltx_sms_listener():
    global processed_otps, recent_traffic, voltx_assigned_numbers
    voltx_session = requests.Session()
    while True:
        try:
            voltx_keys = bot_settings.get("voltx_keys", [])
            for api_key in voltx_keys:
                try:
                    headers = {"mauthapi": api_key}
                    # Keep the polling connection alive and fail fast on a
                    # stale API key so one key cannot delay the next one.
                    res = voltx_session.get(f"{VOLTX_BASE_URL}/success-otp", headers=headers, timeout=(3, 7))
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id", otp))
                            
                            app_name = "Voltx Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"VOLTX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                with _otp_dedup_lock:
                                    if unique_id in processed_otps: continue
                                    processed_otps.add(unique_id)
                                    if len(processed_otps) > 5000:
                                        processed_otps.difference_update(list(processed_otps)[:2500])
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()
                                
                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)
                                
                                display_msg = render_otp_msg(num, otp, app_full_name, msg_text, for_group=True)
                                    
                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                
                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break
                                    
                                if not owner_id:
                                    for vtx_n, n_owner in voltx_assigned_numbers.items():
                                        clean_vtx = str(vtx_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_vtx == clean_api_num or (len(clean_vtx) >= 8 and clean_vtx.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_vtx[-8:])):
                                            owner_id = n_owner
                                            break
                                        
                                if not owner_id:
                                    # 🌟 v2: check expired_sessions for late OTPs (30-min window)
                                    _now_e = time.time()
                                    for _es_k, _es_v in list(expired_sessions.items()):
                                        if _es_v.get("exp", 0) < _now_e:
                                            continue
                                        if _es_k == clean_api_num or (len(_es_k) >= 8 and _es_k.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(_es_k[-8:])):
                                            owner_id = _es_v["uid"]
                                            break
                                
                                if owner_id:
                                    reward = float(bot_settings.get("otp_reward", 0.0))
                                    if reward > 0: update_balance(owner_id, reward)
                                    send_message(owner_id, render_otp_msg(num, otp, app_full_name, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=app_full_name)})
                                    if db:
                                        try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                        except: pass
                                # Deliver to the assigned user first. Forwarding to
                                # multiple groups must not delay the private OTP.
                                for fw in bot_settings.get("fw_groups", []):
                                    send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=app_full_name)})
                except: pass
        except: pass
        time.sleep(1)

def zenex_sms_listener():
    global processed_otps, recent_traffic, zenex_assigned_numbers
    while True:
        try:
            zenex_keys = bot_settings.get("zenex_keys", [])
            for api_key in zenex_keys:
                try:
                    headers = {"mapikey": api_key}
                    res = requests.get(f"{ZENEX_BASE_URL}/v1/numsuccess/info", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("otp", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("nid", otp))
                            
                            app_name = "Zenex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                            
                            unique_id = f"ZENEX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                with _otp_dedup_lock:
                                    if unique_id in processed_otps: continue
                                    processed_otps.add(unique_id)
                                    if len(processed_otps) > 5000:
                                        processed_otps.difference_update(list(processed_otps)[:2500])
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()
                                
                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)
                                
                                display_msg = render_otp_msg(num, otp, app_full_name, msg_text, for_group=True)
                                for fw in bot_settings.get("fw_groups", []):
                                    send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=app_full_name)})
                                
                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                
                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break
                                
                                if not owner_id:
                                    for znx_n, n_owner in zenex_assigned_numbers.items():
                                        clean_znx = str(znx_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_znx == clean_api_num or (len(clean_znx) >= 8 and clean_znx.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_znx[-8:])):
                                            owner_id = n_owner
                                            break
                                
                                if not owner_id:
                                    # 🌟 v2: check expired_sessions for late OTPs (30-min window)
                                    _now_e = time.time()
                                    for _es_k, _es_v in list(expired_sessions.items()):
                                        if _es_v.get("exp", 0) < _now_e:
                                            continue
                                        if _es_k == clean_api_num or (len(_es_k) >= 8 and _es_k.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(_es_k[-8:])):
                                            owner_id = _es_v["uid"]
                                            break
                                
                                if owner_id:
                                    reward = float(bot_settings.get("otp_reward", 0.0))
                                    if reward > 0: update_balance(owner_id, reward)
                                    send_message(owner_id, render_otp_msg(num, otp, app_full_name, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=app_full_name)})
                                    if db:
                                        try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                        except: pass
                except: pass
        except: pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s

def voltx_console_listener():
    """Reads VoltX /console (live 15-min hits) for two purposes:
       1. voltx_auto ON  → auto-add/remove services, countries, ranges in voltx_services
       2. voltx_console_forward ON → forward each hit's OTP to all fw_groups
    """
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time()

    while True:
        try:
            if not bot_settings.get("voltx_on", True):
                time.sleep(5)
                continue
            voltx_keys = bot_settings.get("voltx_keys", [])
            if voltx_keys:
                api_key = voltx_keys[0]
                headers = {"mauthapi": api_key}
                res = requests.get(f"{VOLTX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()

                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False

                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "")
                        if len(range_str) > 9:
                            range_str = range_str[:9]
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0

                        unique_hit = f"{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            if len(seen_console_hits) > 2000: seen_console_hits.clear()

                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)

                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": _fake_number_from_range(range_str),
                                "time": hit_time,
                                "real_range": range_str,
                                "panel": "voltx"
                            })
                            new_hits = True

                    if new_hits:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()

                    # 🌟 VoltX Console Forward: send fresh hits to OTP forward groups
                    if bot_settings.get("voltx_console_forward", False):
                        for hit in data["data"]["hits"]:
                            range_str = str(hit.get("range", "")).replace("X", "")
                            if len(range_str) > 9: range_str = range_str[:9]
                            sid = str(hit.get("sid", "Unknown"))
                            msg_fwd = str(hit.get("message", ""))
                            otp_fwd = extract_otp_code(msg_fwd) or "CODE"
                            fw_unique = f"VTXFWD_{range_str}_{sid}_{hit.get('time', 0)}"
                            if (
                                fw_unique not in seen_console_hits
                                and range_str
                                and console_forward_service_enabled("voltx", sid)
                            ):
                                seen_console_hits.add(fw_unique)
                                char_fwd, iso_fwd = get_flag_and_code(range_str)
                                app_full_fwd, prem_app_fwd = get_service_info_html(sid, msg_fwd)
                                fake_fwd = _fake_number_from_range(range_str)
                                masked_fwd = mask_number(f"+{fake_fwd}")
                                fw_msg = render_otp_msg(fake_fwd, otp_fwd, app_full_fwd, msg_fwd, for_group=True)
                                for fw in bot_settings.get("fw_groups", []):
                                    _dl_range, _dl_srv, _ = find_service_range(app_full_fwd, range_str)
                                    _use_srv_v = (_dl_srv or app_full_fwd).replace(' ', '')
                                    _use_rng_v = _dl_range or range_str
                                    getnum_url_fwd = f"https://t.me/{BOT_USERNAME}?start=getnum_VTX_{_use_srv_v}_{_use_rng_v}"
                                    kb_fwd = build_otp_kb(otp_fwd, fw, msg_fwd, fresh_number_url=getnum_url_fwd, app_name=app_full_fwd)
                                    send_message(fw["chat_id"], fw_msg, reply_markup={"inline_keyboard": kb_fwd})

                    # 🌟 Auto ADD and DELETE (55s timer or force-sync on toggle ON)
                    if bot_settings.get("voltx_auto", False) and (current_time - last_auto_update > 55 or _auto_force_sync.get("voltx", False)):
                        _auto_force_sync["voltx"] = False
                        last_auto_update = current_time
                        changed = False

                        if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
                        if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []

                        # --- Auto ADD Logic (voltx traffic only, service added only when country+range confirmed) ---
                        voltx_traffic = [t for t in recent_traffic if "real_range" in t and t.get("panel") == "voltx"]
                        srv_counts = Counter(t["service"].upper() for t in voltx_traffic)
                        top_srvs = [s for s, c in srv_counts.most_common(6)]

                        for srv in top_srvs:
                            iso_counts = Counter(t["iso"] for t in voltx_traffic if t.get("service", "").upper() == srv)
                            top_isos = [i for i, c in iso_counts.most_common(3)]

                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                rng_counts = Counter(t["real_range"] for t in voltx_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso)
                                top_rngs = [r for r, c in rng_counts.most_common(2)]
                                if not top_rngs:
                                    continue  # no valid ranges — skip, do not create empty entry

                                # Add service/country only once we have confirmed ranges
                                if srv not in bot_settings["voltx_services"]:
                                    bot_settings["voltx_services"][srv] = {}
                                    changed = True
                                if full_country_name not in bot_settings["voltx_services"][srv]:
                                    bot_settings["voltx_services"][srv][full_country_name] = []
                                    changed = True

                                for rng in top_rngs:
                                    if rng not in bot_settings["voltx_services"][srv][full_country_name]:
                                        bot_settings["voltx_services"][srv][full_country_name].append(rng)
                                        changed = True
                                    country_code = rng[:3]
                                    if country_code not in bot_settings["voltx_search_countries"]:
                                        bot_settings["voltx_search_countries"].append(country_code)
                                        changed = True

                        # --- Auto DELETE (voltx traffic only, last 120s window) ---
                        services_to_remove = []
                        for srv, countries in list(bot_settings["voltx_services"].items()):
                            srv_hit = sum(1 for t in voltx_traffic if t.get("service", "").upper() == srv.upper() and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue

                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in voltx_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue

                                ranges_to_remove = [rng for rng in ranges if sum(1 for t in voltx_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 120) < 1]
                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True

                            for c in countries_to_remove:
                                del bot_settings["voltx_services"][srv][c]
                                changed = True

                        for s in services_to_remove:
                            del bot_settings["voltx_services"][s]
                            changed = True

                        if changed:
                            save_db()

        except Exception:
            pass
        time.sleep(10)


def stex_console_listener():
    """Reads StexSMS /console (live 15-min hits) for two purposes:
       1. stex_auto ON  → auto-add/remove services, countries, ranges in stex_services
       2. stex_console_forward ON → forward each hit's OTP to all fw_groups
    Also reads /liveaccess every 2 min when stex_auto is ON for range discovery.
    """
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time()

    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            if not stex_keys:
                time.sleep(10)
                continue

            api_key = stex_keys[0]
            headers = {"mauthapi": api_key}

            # --- 1. Read /console endpoint ---
            try:
                res = requests.get(f"{STEX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()
            except:
                time.sleep(10)
                continue

            if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                current_time = time.time()
                new_hits = False

                for hit in data["data"]["hits"]:
                    range_str = str(hit.get("range", "")).replace("X", "")
                    if len(range_str) > 9: range_str = range_str[:9]
                    sid = str(hit.get("sid", "Unknown"))
                    msg_text = str(hit.get("message", ""))
                    otp = extract_otp_code(msg_text) or "CODE"
                    hit_time = hit.get("time", time.time() * 1000) / 1000.0

                    unique_hit = f"STEX_{range_str}_{sid}_{hit.get('time', 0)}"
                    if unique_hit not in seen_console_hits and range_str:
                        seen_console_hits.add(unique_hit)
                        if len(seen_console_hits) > 2000: seen_console_hits.clear()

                        char, iso = get_flag_and_code(range_str)
                        app_full_name, prem_app_html = get_service_info_html(sid, msg_text)

                        recent_traffic.append({
                            "service": app_full_name,
                            "iso": iso,
                            "flag": char,
                            "number": _fake_number_from_range(range_str),
                            "time": hit_time,
                            "real_range": range_str,
                            "panel": "stex"
                        })
                        new_hits = True

                        # --- Console Forward ---
                        if (
                            bot_settings.get("stex_console_forward", False)
                            and console_forward_service_enabled("stex", sid, app_full_name)
                        ):
                            fw_msg = render_otp_msg(_fake_number_from_range(range_str), otp, app_full_name, msg_text, for_group=True)
                            for fw in bot_settings.get("fw_groups", []):
                                _dl_range_stx, _dl_srv_stx, _ = find_service_range(app_full_name, range_str)
                                _use_srv_s = (_dl_srv_stx or app_full_name).replace(' ', '')
                                _use_rng_s = _dl_range_stx or range_str
                                getnum_url = f"https://t.me/{BOT_USERNAME}?start=getnum_STXR_{_use_srv_s}_{_use_rng_s}"
                                kb_fwd = build_otp_kb(otp, fw, msg_text, fresh_number_url=getnum_url, app_name=app_full_name)
                                send_message(fw["chat_id"], fw_msg, reply_markup={"inline_keyboard": kb_fwd})

                if new_hits:
                    recent_traffic = [t for t in recent_traffic if time.time() - t.get("time", 0) <= 3600]
                    save_local_db()

            # --- 2. Auto Range (stex_auto) — 55s timer or force-sync on toggle ON ---
            current_time = time.time()
            if bot_settings.get("stex_auto", False) and (current_time - last_auto_update > 55 or _auto_force_sync.get("stex", False)):
                _auto_force_sync["stex"] = False
                last_auto_update = current_time
                changed = False

                if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
                if "search_countries" not in bot_settings: bot_settings["search_countries"] = []

                # --- Source 1: /liveaccess API (most reliable, range confirmed by API) ---
                try:
                    la_res = requests.get(f"{STEX_BASE_URL}/liveaccess", headers=headers, timeout=10)
                    la_data = la_res.json()
                    if la_data.get("meta", {}).get("code") == 200:
                        for entry in la_data.get("data", {}).get("ranges", []) or []:
                            rng = str(entry.get("range", "")).replace("X", "")
                            if len(rng) > 9: rng = rng[:9]
                            sid_la = str(entry.get("sid", "")).upper()
                            if not rng or not sid_la: continue
                            full_country = get_flag_info_html(rng, return_full_name=True).title()
                            if not full_country or full_country.lower() in ("unknown", ""):
                                continue  # skip if country unresolvable
                            # Add service only when we have valid country+range from API
                            if sid_la not in bot_settings["stex_services"]:
                                bot_settings["stex_services"][sid_la] = {}
                                changed = True
                            if full_country not in bot_settings["stex_services"][sid_la]:
                                bot_settings["stex_services"][sid_la][full_country] = []
                                changed = True
                            if rng not in bot_settings["stex_services"][sid_la][full_country]:
                                bot_settings["stex_services"][sid_la][full_country].append(rng)
                                changed = True
                            country_code = rng[:3]
                            if country_code not in bot_settings["search_countries"]:
                                bot_settings["search_countries"].append(country_code)
                                changed = True
                except: pass

                # --- Source 2: stex console traffic (panel-filtered, service added only when country+range confirmed) ---
                stex_traffic = [t for t in recent_traffic if "real_range" in t and t.get("panel") == "stex"]
                srv_counts = Counter(t["service"].upper() for t in stex_traffic)
                top_srvs = [s for s, c in srv_counts.most_common(6)]

                for srv in top_srvs:
                    iso_counts = Counter(t["iso"] for t in stex_traffic if t.get("service", "").upper() == srv)
                    top_isos = [i for i, c in iso_counts.most_common(3)]
                    for iso in top_isos:
                        full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                        rng_counts = Counter(t["real_range"] for t in stex_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso)
                        top_rngs = [r for r, c in rng_counts.most_common(2)]
                        if not top_rngs:
                            continue  # no valid ranges — skip, do not create empty entry
                        # Add service/country only once ranges confirmed
                        if srv not in bot_settings["stex_services"]:
                            bot_settings["stex_services"][srv] = {}
                            changed = True
                        if full_country_name not in bot_settings["stex_services"][srv]:
                            bot_settings["stex_services"][srv][full_country_name] = []
                            changed = True
                        for rng in top_rngs:
                            if rng not in bot_settings["stex_services"][srv][full_country_name]:
                                bot_settings["stex_services"][srv][full_country_name].append(rng)
                                changed = True
                            country_code = rng[:3]
                            if country_code not in bot_settings["search_countries"]:
                                bot_settings["search_countries"].append(country_code)
                                changed = True

                # --- Auto-delete: stex traffic only, last 120 seconds ---
                for srv, countries in list(bot_settings.get("stex_services", {}).items()):
                    srv_hit = sum(1 for t in stex_traffic if t.get("service", "").upper() == srv.upper() and current_time - t.get("time", 0) <= 120)
                    if srv_hit < 1:
                        del bot_settings["stex_services"][srv]
                        changed = True
                        continue
                    for country, ranges in list(countries.items()):
                        c_hit = sum(1 for t in stex_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and current_time - t.get("time", 0) <= 120)
                        if c_hit < 1:
                            del bot_settings["stex_services"][srv][country]
                            changed = True
                            continue
                        ranges_to_remove = [r for r in ranges if sum(1 for t in stex_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == r and current_time - t.get("time", 0) <= 120) < 1]
                        for r in ranges_to_remove:
                            ranges.remove(r)
                            changed = True

                if changed:
                    save_db()

        except Exception:
            pass
        time.sleep(10)


def zenex_console_listener():
    """Zenex live console (per Zenex API V4.0 docs):
       1. FORWARD  -> GET {WEB}/api/v1/global-broadcast  (public feed, real OTP text, poll ~6s)
                      each NEW item (by id) is forwarded to all fw_groups when zenex_console_forward is ON.
       2. TRAFFIC / AUTO RANGE -> GET {CORE}/v1/active-ranges (60s cached, poll every 2 min)
                      used only for zenex_auto (auto add/remove services, countries, ranges).
    Auth header: mapikey (Zenex API key)
    """
    global recent_traffic, bot_settings
    seen_ids = {}        # global-broadcast ids already handled (insertion ordered)
    seen_ranges = {}     # active-ranges traffic dedupe
    first_poll = True    # first successful broadcast poll only builds the baseline (no flood after restart)
    last_auto_update = time.time()
    last_ranges_poll = 0
    last_err_print = 0

    def _trim(d, limit=3000):
        if len(d) > limit:
            for k in list(d.keys())[:limit // 2]:
                d.pop(k, None)

    while True:
        try:
            zenex_keys = bot_settings.get("zenex_keys", [])
            headers = {"mapikey": zenex_keys[0]} if zenex_keys else {}
            current_time = time.time()
            new_hits = False

            # ---------- 1. Global live console -> forward to groups ----------
            bdata = None
            try:
                bres = requests.get(f"{ZENEX_WEB_URL}/api/v1/global-broadcast", headers=headers, timeout=10)
                bdata = bres.json()
            except Exception as _be:
                if time.time() - last_err_print > 300:
                    last_err_print = time.time()
                    print(f"[zenex_console] global-broadcast request failed: {_be}")

            if bdata is not None and bdata.get("success") and isinstance(bdata.get("data"), list):
                fresh = []
                for it in bdata["data"]:
                    if not isinstance(it, dict):
                        continue
                    hid = str(it.get("id") or f"{it.get('number')}_{it.get('time')}_{it.get('service')}")
                    if hid in seen_ids:
                        continue
                    seen_ids[hid] = 1
                    fresh.append(it)
                _trim(seen_ids)
                fresh.sort(key=lambda x: x.get("time", 0) or 0)  # oldest first

                for it in fresh:
                    range_str = re.sub(r"[^0-9]", "", str(it.get("number", "")))  # "447384XXX" -> "447384"
                    if len(range_str) > 9: range_str = range_str[:9]
                    if not range_str:
                        continue
                    otp_text = str(it.get("otp", ""))
                    service_name = str(it.get("service", "Unknown"))
                    try:
                        hit_time = float(it.get("time", 0)) / 1000.0   # API gives ms
                    except Exception:
                        hit_time = 0
                    if not hit_time:
                        hit_time = current_time

                    char, iso = get_flag_and_code(range_str)
                    app_full_name, _ = get_service_info_html(service_name, otp_text)

                    recent_traffic.append({
                        "service": app_full_name,
                        "iso": iso,
                        "flag": char,
                        "number": _fake_number_from_range(range_str),
                        "time": hit_time,
                        "real_range": range_str,
                        "panel": "zenex"
                    })
                    new_hits = True

                    # forward only live hits (skip baseline on first poll, skip stale items)
                    if (
                        not first_poll
                        and current_time - hit_time <= 180
                        and bot_settings.get("zenex_console_forward", False)
                        and console_forward_service_enabled("zenex", service_name, app_full_name)
                    ):
                        otp_fwd = extract_otp_code(otp_text) or "CODE"
                        fw_msg = render_otp_msg(_fake_number_from_range(range_str), otp_fwd, app_full_name, otp_text, for_group=True)
                        _dl_range, _dl_srv, _ = find_service_range(app_full_name, range_str)
                        _use_srv_z = (_dl_srv or app_full_name).replace(' ', '')
                        _use_rng_z = _dl_range or range_str
                        getnum_url_fwd = f"https://t.me/{BOT_USERNAME}?start=getnum_ZNXR_{_use_srv_z}_{_use_rng_z}"
                        for fw in bot_settings.get("fw_groups", []):
                            try:
                                kb_fwd = build_otp_kb(otp_fwd, fw, otp_text, fresh_number_url=getnum_url_fwd, app_name=app_full_name)
                                send_message(fw["chat_id"], fw_msg, reply_markup={"inline_keyboard": kb_fwd})
                            except Exception as _fe:
                                print(f"[zenex_console] forward to {fw.get('chat_id')} failed: {_fe}")
                first_poll = False
            elif bdata is not None and time.time() - last_err_print > 300:
                last_err_print = time.time()
                print(f"[zenex_console] unexpected global-broadcast response: {str(bdata)[:300]}")

            # ---------- 2. Active ranges (traffic for auto-range), every 2 min ----------
            if zenex_keys and (current_time - last_ranges_poll >= 120 or _auto_force_sync.get("zenex", False)):
                last_ranges_poll = current_time
                try:
                    rres = requests.get(f"{ZENEX_BASE_URL}/v1/active-ranges", headers=headers, timeout=10)
                    rdata = rres.json()
                    _ok = bool(rdata.get("success")) or (rdata.get("meta", {}) or {}).get("code") == 200
                    for hit in ((rdata.get("data") or {}).get("active_ranges") or []) if _ok else []:
                        range_str = str(hit.get("range", "")).replace("X", "").replace("x", "")
                        if len(range_str) > 9: range_str = range_str[:9]
                        service_name = str(hit.get("service", "Unknown"))
                        traffic_key = f"ZNX_TRK_{range_str}_{service_name}"
                        if range_str and traffic_key not in seen_ranges:
                            seen_ranges[traffic_key] = 1
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(service_name, "")
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": _fake_number_from_range(range_str),
                                "time": current_time,
                                "real_range": range_str,
                                "panel": "zenex"
                            })
                            new_hits = True
                    _trim(seen_ranges, 2000)
                except Exception as _re:
                    print(f"[zenex_console] active-ranges failed: {_re}")

            if new_hits:
                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                save_local_db()

            # ---------- 3. Auto Range — 55s timer or force-sync on toggle ON ----------
            if bot_settings.get("zenex_auto", False) and (current_time - last_auto_update > 55 or _auto_force_sync.get("zenex", False)):
                _auto_force_sync["zenex"] = False
                last_auto_update = current_time
                changed = False

                if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
                if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []

                # zenex traffic only — panel-filtered; service added only when country+range confirmed
                zenex_traffic = [t for t in recent_traffic if "real_range" in t and t.get("panel") == "zenex"]
                srv_counts = Counter(t["service"].upper() for t in zenex_traffic)
                top_srvs = [s for s, c in srv_counts.most_common(6)]

                for srv in top_srvs:
                    iso_counts = Counter(t["iso"] for t in zenex_traffic if t.get("service", "").upper() == srv)
                    top_isos = [i for i, c in iso_counts.most_common(3)]
                    for iso in top_isos:
                        full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                        rng_counts = Counter(t["real_range"] for t in zenex_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso)
                        top_rngs = [r for r, c in rng_counts.most_common(2)]
                        if not top_rngs:
                            continue  # no valid ranges — skip, do not create empty entry

                        existing_key = next((k for k in bot_settings["zenex_services"] if k.upper() == srv), None)
                        if existing_key is None:
                            bot_settings["zenex_services"][srv] = {}
                            existing_key = srv
                            changed = True
                        if full_country_name not in bot_settings["zenex_services"][existing_key]:
                            bot_settings["zenex_services"][existing_key][full_country_name] = []
                            changed = True
                        for rng in top_rngs:
                            if rng not in bot_settings["zenex_services"][existing_key][full_country_name]:
                                bot_settings["zenex_services"][existing_key][full_country_name].append(rng)
                                changed = True
                            country_code = rng[:3]
                            if country_code not in bot_settings["zenex_search_countries"]:
                                bot_settings["zenex_search_countries"].append(country_code)
                                changed = True

                # Auto DELETE (zenex traffic only, last 120s)
                for srv in list(bot_settings["zenex_services"].keys()):
                    srv_hit = sum(1 for t in zenex_traffic if t.get("service", "").upper() == srv.upper() and current_time - t.get("time", 0) <= 120)
                    if srv_hit < 1:
                        del bot_settings["zenex_services"][srv]
                        changed = True
                        continue
                    for country in list(bot_settings["zenex_services"][srv].keys()):
                        c_hit = sum(1 for t in zenex_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and current_time - t.get("time", 0) <= 120)
                        if c_hit < 1:
                            del bot_settings["zenex_services"][srv][country]
                            changed = True
                            continue
                        ranges_to_remove = [r for r in bot_settings["zenex_services"][srv][country] if sum(1 for t in zenex_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == r and current_time - t.get("time", 0) <= 120) < 1]
                        for r in ranges_to_remove:
                            bot_settings["zenex_services"][srv][country].remove(r)
                            changed = True

                if changed:
                    save_db()

        except Exception as _ze:
            print(f"[zenex_console] loop error: {_ze}")
        time.sleep(6)  # doc: global-broadcast optimal polling 5-8s


def global_sms_listener():
    global processed_otps, recent_traffic, stex_assigned_numbers
    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            for api_key in stex_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = requests.get(f"{STEX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id", otp))
                            
                            app_name = "Stex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"STEX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                with _otp_dedup_lock:
                                    if unique_id in processed_otps: continue
                                    processed_otps.add(unique_id)
                                    if len(processed_otps) > 5000:
                                        processed_otps.difference_update(list(processed_otps)[:2500])
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()
                                
                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)
                                
                                display_msg = render_otp_msg(num, otp, app_full_name, msg_text, for_group=True)
                                for fw in bot_settings.get("fw_groups", []):
                                    send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=app_full_name)})
                                    
                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                
                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break
                                    
                                if not owner_id:
                                    for stex_n, n_owner in stex_assigned_numbers.items():
                                        clean_stex = str(stex_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_stex == clean_api_num or (len(clean_stex) >= 8 and clean_stex.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_stex[-8:])):
                                            owner_id = n_owner
                                            break
                                        
                                if not owner_id:
                                    # 🌟 v2: check expired_sessions for late OTPs (30-min window)
                                    _now_e = time.time()
                                    for _es_k, _es_v in list(expired_sessions.items()):
                                        if _es_v.get("exp", 0) < _now_e:
                                            continue
                                        if _es_k == clean_api_num or (len(_es_k) >= 8 and _es_k.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(_es_k[-8:])):
                                            owner_id = _es_v["uid"]
                                            break
                                
                                if owner_id:
                                    reward = float(bot_settings.get("otp_reward", 0.0))
                                    if reward > 0: update_balance(owner_id, reward)
                                    send_message(owner_id, render_otp_msg(num, otp, app_full_name, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=app_full_name)})
                                    if db:
                                        try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                        except: pass
                except: pass
        except: pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s

def yehub_sms_listener():
    global processed_otps
    while True:
        try:
            keys = bot_settings.get("yehub_keys", [])
            for api_key in keys:
                try:
                    headers = {"authkey": api_key}
                    res = requests.get(f"{YEHUB_BASE_URL}/api/user_numbers", headers=headers, timeout=10)
                    data = res.json()
                    logs = data.get("logs", [])
                    for entry in logs:
                        number = str(entry.get("number", "")).replace("+", "")
                        otp = str(entry.get("otp_code", "")).strip()
                        full_msg = str(entry.get("full_message", "")).strip()
                        if not number or not otp: continue
                        otp_key = f"yhb_{number}_{otp}"
                        if otp_key in processed_otps: continue
                        processed_otps.add(otp_key)
                        owner_id = yehub_assigned_numbers.get(number)
                        if not owner_id: continue
                        # FIX: Detect actual app/service name from full_msg (was always "OTP" before)
                        detected_app = detect_service(full_msg) or "OTP"
                        app_full_name, _ = get_service_info_html(detected_app, full_msg)
                        display_num = f"+{number}" if not number.startswith("+") else number
                        # FIX: Update recent_traffic so YeHub OTPs appear on Traffic page (was missing)
                        _, iso, _ = get_flag_info_from_num(display_num)
                        flag_char, _ = get_flag_and_code(display_num)
                        global recent_traffic
                        _now_t = time.time()
                        recent_traffic = [t for t in recent_traffic if _now_t - t.get("time", 0) <= 3600]
                        recent_traffic.append({"service": app_full_name, "iso": iso, "flag": flag_char, "number": number, "time": _now_t})
                        reward = float(bot_settings.get("otp_reward", 0.0))
                        if reward > 0: update_balance(owner_id, reward)
                        send_message(owner_id, render_otp_msg(number, otp, app_full_name, full_msg, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, full_msg, app_name=app_full_name)})
                        if db:
                            try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                            except: pass
                        grp_msg = render_otp_msg(number, otp, app_full_name, full_msg, for_group=True)
                        for fw in bot_settings.get("fw_groups", []):
                            send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, full_msg, app_name=app_full_name)})
                except: continue
        except: pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s

def yehub_console_listener():
    """YEHUB Auto Range (/api/live_access_data) + Auto Console (/api/console_data) listener.
       1. yehub_auto ON  → sync yehub_services from /api/live_access_data every 2 min.
          Services/ranges that disappear from the live API are automatically removed.
       2. yehub_console_forward ON → forward new /api/console_data entries to fw_groups.
    IMPORTANT: YEHUB range IDs (e.g. 880X01, 233X2) contain X as a meaningful character.
    X is NEVER stripped from YEHUB range IDs in this function.
    """
    global recent_traffic, bot_settings
    seen_console_keys = set()
    last_auto_update = time.time()

    while True:
        try:
            yehub_keys = bot_settings.get("yehub_keys", [])
            if not yehub_keys:
                time.sleep(15)
                continue

            api_key = yehub_keys[0]
            headers = {"authkey": api_key}
            current_time = time.time()

            # ── 1. Auto Console: poll /api/console_data ───────────────────────
            if bot_settings.get("yehub_console_forward", False):
                try:
                    res = requests.get(f"{YEHUB_BASE_URL}/api/console_data", headers=headers, timeout=10)
                    con_data = res.json()
                    table = con_data.get("table", [])
                    for row in table:
                        if len(row) < 5:
                            continue
                        # Row format: [range_id, country_info, otp_msg, service_name, timestamp_ms]
                        range_id     = str(row[0]).strip()   # e.g. "880X01" — X preserved
                        country_info = str(row[1]).strip()   # e.g. "🏳️ Bangladesh"
                        otp_msg      = str(row[2]).strip()   # e.g. "123456 is your WhatsApp code"
                        service_name = str(row[3]).strip()   # e.g. "WhatsApp"
                        ts           = row[4]                # timestamp in ms

                        if not range_id or not service_name:
                            continue

                        # Stable deduplication key: provider + range + service + ts + msg snippet
                        fw_key = f"YHBCON_{range_id}_{service_name}_{ts}_{otp_msg[:20]}"
                        if fw_key in seen_console_keys:
                            continue
                        seen_console_keys.add(fw_key)
                        if len(seen_console_keys) > 2000:
                            seen_console_keys.clear()

                        otp_code = extract_otp_code(otp_msg) or "CODE"
                        app_full_name, _ = get_service_info_html(service_name, otp_msg)

                        # Build and forward console message only when this
                        # service is enabled in the admin panel.
                        if console_forward_service_enabled("yehub", service_name, app_full_name):
                            fw_msg = render_otp_msg(range_id, otp_code, app_full_name, otp_msg, for_group=True)
                            for fw in bot_settings.get("fw_groups", []):
                                # YEHUB Get Number deep link — YHBR_ prefix preserves X in range_id
                                # Format: getnum_YHBR_{ServiceName}_{RangeID}
                                safe_srv = service_name.replace(' ', '')
                                getnum_url = f"https://t.me/{BOT_USERNAME}?start=getnum_YHBR_{safe_srv}_{range_id}"
                                kb_fwd = build_otp_kb(otp_code, fw, otp_msg, fresh_number_url=getnum_url, app_name=app_full_name)
                                send_message(fw["chat_id"], fw_msg, reply_markup={"inline_keyboard": kb_fwd})
                except Exception:
                    pass

            # ── 2. Auto Range: poll /api/live_access_data (55s timer or force-sync) ─
            if bot_settings.get("yehub_auto", False) and (current_time - last_auto_update > 55 or _auto_force_sync.get("yehub", False)):
                _auto_force_sync["yehub"] = False
                last_auto_update = current_time
                changed = False
                try:
                    res = requests.get(f"{YEHUB_BASE_URL}/api/live_access_data", headers=headers, timeout=10)
                    la_data = res.json()

                    # Response: {"services": ["WhatsApp", ...], "ranges": {"WhatsApp": ["🔥 🏳️ Bangladesh | 880X01", ...]}}
                    live_services = la_data.get("services", [])
                    live_ranges   = la_data.get("ranges", {})

                    if "yehub_services" not in bot_settings:
                        bot_settings["yehub_services"] = {}
                    if "yehub_search_countries" not in bot_settings:
                        bot_settings["yehub_search_countries"] = []

                    live_srv_upper = set(s.upper() for s in live_services)

                    # Track all live range IDs across all services for cleanup
                    all_live_range_ids = set()

                    for srv in live_services:
                        srv_up = srv.upper()

                        # Case-insensitive lookup in ranges dict (API keys may differ in casing)
                        srv_range_list = next(
                            (v for k, v in live_ranges.items() if k.upper() == srv_up),
                            []
                        )

                        # Build: country → [range_ids] for this service from live API
                        live_country_ranges = {}  # {country_name: [range_ids]}
                        for rng_text in srv_range_list:
                            # Format: "🔥 🏳️ Bangladesh | 880X01"
                            if "|" not in rng_text:
                                continue
                            left_part, range_id = rng_text.rsplit("|", 1)
                            range_id = range_id.strip()   # "880X01" — X preserved exactly
                            if not range_id:
                                continue
                            all_live_range_ids.add(range_id)

                            # Extract country name: strip emoji/special chars, keep plain text
                            country_name = re.sub(
                                r'[\U00010000-\U0010ffff'
                                r'\U0001F000-\U0001FFFF'
                                r'\u2600-\u27BF'
                                r'\u2300-\u23FF'
                                r'\uFE00-\uFE0F'
                                r'\u0080-\u00FF'
                                r']', '', left_part
                            ).strip()
                            words = [w for w in country_name.split() if w]
                            country_name = " ".join(words).title() if words else "Unknown"

                            if country_name not in live_country_ranges:
                                live_country_ranges[country_name] = []
                            live_country_ranges[country_name].append(range_id)

                        # Only add/update a service if it has at least one valid country+range.
                        # Skip services with empty ranges — don't create hollow entries.
                        if not live_country_ranges:
                            continue

                        # Find or create service key in yehub_services (case-insensitive match)
                        existing_key = next((k for k in bot_settings["yehub_services"] if k.upper() == srv_up), None)
                        if existing_key is None:
                            bot_settings["yehub_services"][srv_up] = {}
                            existing_key = srv_up
                            changed = True

                        # Merge live countries+ranges into bot_settings
                        for country_name, range_ids in live_country_ranges.items():
                            if country_name not in bot_settings["yehub_services"][existing_key]:
                                bot_settings["yehub_services"][existing_key][country_name] = []
                                changed = True
                            for range_id in range_ids:
                                if range_id not in bot_settings["yehub_services"][existing_key][country_name]:
                                    bot_settings["yehub_services"][existing_key][country_name].append(range_id)
                                    changed = True
                                # Add range_id to yehub_search_countries (for Search Number support)
                                if range_id not in bot_settings["yehub_search_countries"]:
                                    bot_settings["yehub_search_countries"].append(range_id)
                                    changed = True

                        # Remove stale ranges within each country for this service
                        for country in list(bot_settings["yehub_services"][existing_key].keys()):
                            live_rngs = live_country_ranges.get(country, [])
                            stale = [r for r in bot_settings["yehub_services"][existing_key][country] if r not in live_rngs]
                            for r in stale:
                                bot_settings["yehub_services"][existing_key][country].remove(r)
                                changed = True
                            if not bot_settings["yehub_services"][existing_key][country]:
                                del bot_settings["yehub_services"][existing_key][country]
                                changed = True

                        # If after cleanup the service has no countries left, remove it entirely
                        if not bot_settings["yehub_services"].get(existing_key):
                            bot_settings["yehub_services"].pop(existing_key, None)
                            changed = True

                    # Remove services no longer present in live API
                    for srv_key in list(bot_settings["yehub_services"].keys()):
                        if srv_key.upper() not in live_srv_upper:
                            del bot_settings["yehub_services"][srv_key]
                            changed = True

                    # Clean up yehub_search_countries: remove stale range IDs not in live API
                    stale_rngs = [r for r in bot_settings["yehub_search_countries"] if r not in all_live_range_ids]
                    for r in stale_rngs:
                        bot_settings["yehub_search_countries"].remove(r)
                        changed = True

                    if changed:
                        save_db()

                except Exception:
                    pass

        except Exception:
            pass
        time.sleep(15)


def nexusx_sms_listener():
    global processed_otps
    while True:
        try:
            assigned = dict(nexusx_assigned_numbers)
            if not assigned:
                time.sleep(2)  # ⚡ ULTRA: 5→2s
                continue
            keys = bot_settings.get("nexusx_keys", [])
            for api_key in keys:
                try:
                    headers = {"Authorization": f"Bearer {api_key}"}
                    res = requests.get(f"{NEXUSX_BASE_URL}/api/v1/inbox", headers=headers, timeout=10)
                    data = res.json()
                    messages = data.get("data", data.get("messages", []))
                    for msg_entry in messages:
                        number = str(msg_entry.get("number", "")).replace("+", "")
                        msg_text = str(msg_entry.get("message", msg_entry.get("text", ""))).strip()
                        if not number or not msg_text: continue
                        otp = None
                        otp_match = re.search(r'\b(\d{4,8})\b', msg_text)
                        if otp_match: otp = otp_match.group(1)
                        if not otp: continue
                        otp_key = f"nxs_{number}_{otp}"
                        if otp_key in processed_otps: continue
                        processed_otps.add(otp_key)
                        owner_id = nexusx_assigned_numbers.get(number)
                        if not owner_id: continue
                        # FIX: Detect actual app/service name (was always generic "OTP" before)
                        detected_app = detect_service(msg_text) or "OTP"
                        app_full_name, _ = get_service_info_html(detected_app, msg_text)
                        display_num = f"+{number}" if not number.startswith("+") else number
                        # FIX: Update recent_traffic so NexusX OTPs appear on Traffic page
                        _, _iso, _ = get_flag_info_from_num(display_num)
                        _flag_c, _ = get_flag_and_code(display_num)
                        _nt = time.time()
                        recent_traffic[:] = [t for t in recent_traffic if _nt - t.get("time", 0) <= 3600]
                        recent_traffic.append({"service": app_full_name, "iso": _iso, "flag": _flag_c, "number": number, "time": _nt})
                        reward = float(bot_settings.get("otp_reward", 0.0))
                        if reward > 0: update_balance(owner_id, reward)
                        send_message(owner_id, render_otp_msg(number, otp, app_full_name, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=app_full_name)})
                        if db:
                            try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                            except: pass
                        grp_msg = render_otp_msg(number, otp, app_full_name, msg_text, for_group=True)
                        for fw in bot_settings.get("fw_groups", []):
                            send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=app_full_name)})
                except: continue
        except: pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s

def _nmpanel_deliver_otp(number, otp, owner_id, full_msg="", is_group_only=False):
    """Send OTP to the owner user and/or fw_groups using active templates."""
    if not is_group_only and owner_id:
        reward = float(bot_settings.get("otp_reward", 0.0))
        if reward > 0: update_balance(owner_id, reward)
        send_message(owner_id, render_otp_msg(number, otp, "OTP", full_msg, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, full_msg, app_name="OTP")})
        if db:
            try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
            except: pass
    grp_msg = render_otp_msg(number, otp, "OTP", full_msg, for_group=True)
    for fw in bot_settings.get("fw_groups", []):
        send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, full_msg, app_name="OTP")})


def numpanel_sms_listener():
    """Poll each assigned number individually via GET /api/latest_otp?number=XXXXXX"""
    global processed_otps
    while True:
        try:
            assigned = dict(numpanel_assigned_numbers)
            if not assigned:
                time.sleep(2)  # ⚡ ULTRA
                continue
            keys = bot_settings.get("numpanel_keys", [])
            if not keys:
                time.sleep(2)  # ⚡ ULTRA
                continue
            for number, num_data in assigned.items():
                owner_id = num_data.get("user") if isinstance(num_data, dict) else num_data
                is_manual = isinstance(num_data, dict) and num_data.get("manual", False)
                clean_num = str(number).replace("+", "")
                for api_key in keys:
                    try:
                        headers = {"Authorization": f"Bearer {api_key}"}
                        # Docs: GET /api/latest_otp?number=6288269202428
                        # Response: {"success": true, "has_otp": true, "otp_code": "12345"}
                        res = requests.get(
                            f"{NUMPANEL_BASE_URL}/api/latest_otp",
                            params={"number": clean_num},
                            headers=headers,
                            timeout=8
                        )
                        resp = res.json()
                        if not resp.get("success"): break
                        if not resp.get("has_otp"): break
                        raw_otp = str(resp.get("otp_code", "")).strip()
                        if not raw_otp: break
                        # 🌟 NumberPanel API fix: otp_code sometimes returns full SMS — extract OTP only
                        full_msg_nmp = ""
                        _looks_like_full_sms = (len(raw_otp) > 15 or " " in raw_otp or
                                                any(c.isalpha() for c in raw_otp))
                        if _looks_like_full_sms:
                            full_msg_nmp = raw_otp
                            extracted = extract_otp_code(raw_otp)
                            otp = extracted if extracted else raw_otp
                        else:
                            otp = raw_otp
                        otp_key = f"nmp_{clean_num}_{otp}"
                        if otp_key in processed_otps: break
                        processed_otps.add(otp_key)
                        # 🌟 BUG FIX: Always deliver to private chat + groups (is_manual was wrongly used)
                        _nmpanel_deliver_otp(clean_num, otp, owner_id, full_msg=full_msg_nmp, is_group_only=False)
                        break
                    except: continue
        except: pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s


def numpanel_public_otp_thread():
    """Forward ALL OTPs from NumberPanel public feed to fw_groups.
    Uses GET /api/otp?count=200 — no auth required (public endpoint).
    This is like the forward.py script but integrated into the main bot."""
    global processed_otps
    seen_ids = set()
    # On startup, seed with existing OTPs so we don't send old ones
    try:
        resp = requests.get(f"{NUMPANEL_BASE_URL}/api/otp", params={"count": 200}, timeout=10).json()
        if isinstance(resp, list):
            for item in resp:
                uid = f"{item[0]}_{item[1]}_{item[3]}"
                seen_ids.add(uid)
    except: pass
    while True:
        try:
            if not bot_settings.get("numpanel_public_forward", False):
                time.sleep(10)
                continue
            fw_groups = bot_settings.get("fw_groups", [])
            if not fw_groups:
                time.sleep(10)
                continue
            # Public API: [[service, number, otp_or_fullsms, time_ago, country], ...]
            resp = requests.get(f"{NUMPANEL_BASE_URL}/api/otp", params={"count": 200}, timeout=10).json()
            if not isinstance(resp, list):
                time.sleep(10)
                continue
            for item in reversed(resp):
                try:
                    service   = str(item[0])
                    number    = str(item[1]).replace("+", "")
                    raw_item2 = str(item[2]).strip()
                    time_ago  = str(item[3]) if len(item) > 3 else ""
                    # Note: item[4] is 'country', NOT a full SMS — do not use as full_msg
                    full_msg  = ""
                    # 🌟 Detect if item[2] is a full SMS (spaces, letters, or long) vs bare OTP code
                    if len(raw_item2) > 15 or " " in raw_item2 or any(c.isalpha() for c in raw_item2):
                        full_msg  = raw_item2   # store original SMS as full_msg
                        extracted = extract_otp_code(raw_item2)
                        otp = extracted if extracted else raw_item2
                    else:
                        otp = raw_item2
                    uid = f"{service}_{number}_{time_ago}"
                    if uid in seen_ids: continue
                    seen_ids.add(uid)
                    if not otp or not number: continue
                    otp_key = f"nmp_pub_{number}_{otp}"
                    if otp_key in processed_otps: continue
                    processed_otps.add(otp_key)
                    # 🌟 Use active group OTP template (respects user's template selection)
                    grp_msg = render_otp_msg(number, otp, service, full_msg, for_group=True)
                    for fw in fw_groups:
                        send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, full_msg, app_name=service)})
                    # 🌟 FIX: NumPanel OTP private delivery delay — also send private from public thread
                    # This ensures instant private delivery instead of waiting 10-15 min for assigned listener
                    _np_owner = None
                    _np_ck = number.replace("+","").replace(" ","").replace("-","").strip()
                    for _npu, _npsd in user_active_sessions.items():
                        for _npan in _npsd.get("nums", []):
                            _npac = str(_npan).replace("+","").replace(" ","").replace("-","").strip()
                            if _npac == _np_ck or (len(_npac)>=8 and _npac.endswith(_np_ck[-8:])):
                                _np_owner = _npu; break
                        if _np_owner: break
                    if not _np_owner: _np_owner = numpanel_assigned_numbers.get(_np_ck) or number_to_owner_map.get(_np_ck)
                    if isinstance(_np_owner, dict): _np_owner = _np_owner.get("user")
                    if _np_owner:
                        _np_okey = f"nmp_prv_{_np_ck}_{otp}"
                        if _np_okey not in processed_otps:
                            processed_otps.add(_np_okey)
                            _rw = float(bot_settings.get("otp_reward", 0.0))
                            if _rw > 0: update_balance(_np_owner, _rw)
                            send_message(_np_owner, render_otp_msg(number, otp, service, full_msg, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, _rw, full_msg, app_name=service)})
                            if db:
                                try: db.collection('users').document(str(_np_owner)).update({"total_otps": firestore.Increment(1)})
                                except: pass
                    time.sleep(0.3)
                except: continue
            # Trim seen_ids to avoid memory growth
            if len(seen_ids) > 10000: seen_ids = set(list(seen_ids)[-5000:])
            if len(processed_otps) > 20000: processed_otps = set(list(processed_otps)[-10000:])
        except: pass
        time.sleep(10)

def fastx_sms_listener():
    global processed_otps
    while True:
        try:
            assigned = dict(fastx_assigned_numbers)
            if not assigned:
                time.sleep(2)  # ⚡ ULTRA
                continue
            keys = bot_settings.get("fastx_keys", [])
            for api_key in keys:
                try:
                    headers = {"X-API-Key": api_key}
                    res = requests.get(f"{FASTX_BASE_URL}/api/otps", headers=headers, timeout=10)
                    data = res.json()
                    entries = data.get("data", data.get("otps", []))
                    if isinstance(entries, dict): entries = [entries]
                    for entry in entries:
                        number = str(entry.get("number", entry.get("phone", ""))).replace("+", "")
                        otp = str(entry.get("otp", entry.get("code", ""))).strip()
                        msg_text = str(entry.get("message", entry.get("text", ""))).strip()
                        if not number: continue
                        if not otp:
                            otp_match = re.search(r'\b(\d{4,8})\b', msg_text)
                            if otp_match: otp = otp_match.group(1)
                        if not otp: continue
                        otp_key = f"fxt_{number}_{otp}"
                        if otp_key in processed_otps: continue
                        processed_otps.add(otp_key)
                        owner_id = fastx_assigned_numbers.get(number)
                        if not owner_id: continue
                        # FIX: Detect actual app/service name (was always generic "OTP" before)
                        _fxt_app = detect_service(msg_text) or "OTP"
                        _fxt_full, _ = get_service_info_html(_fxt_app, msg_text)
                        display_num = f"+{number}" if not number.startswith("+") else number
                        # FIX: Update recent_traffic so FastX OTPs appear on Traffic page
                        _, _fxt_iso, _ = get_flag_info_from_num(display_num)
                        _fxt_flag, _ = get_flag_and_code(display_num)
                        _fxt_t = time.time()
                        recent_traffic[:] = [t for t in recent_traffic if _fxt_t - t.get("time", 0) <= 3600]
                        recent_traffic.append({"service": _fxt_full, "iso": _fxt_iso, "flag": _fxt_flag, "number": number, "time": _fxt_t})
                        reward = float(bot_settings.get("otp_reward", 0.0))
                        if reward > 0: update_balance(owner_id, reward)
                        send_message(owner_id, render_otp_msg(number, otp, _fxt_full, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=_fxt_full)})
                        if db:
                            try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                            except: pass
                        grp_msg = render_otp_msg(number, otp, _fxt_full, msg_text, for_group=True)
                        for fw in bot_settings.get("fw_groups", []):
                            send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=_fxt_full)})
                except: continue
        except: pass
        time.sleep(2)  # ⚡ ULTRA: 5→2s

def nexaotp_sms_listener():
    global processed_otps
    while True:
        try:
            assigned = dict(nexaotp_assigned_numbers)
            if not assigned:
                time.sleep(3)
                continue
            for number, num_data in list(assigned.items()):
                owner_id = num_data if isinstance(num_data, int) else num_data.get("user")
                num_id = num_data.get("id", number) if isinstance(num_data, dict) else number
                assigned_key = num_data.get("key") if isinstance(num_data, dict) else None
                if not owner_id: continue
                # Try assigned key first, then all keys as fallback
                keys_to_try = []
                if assigned_key: keys_to_try.append(assigned_key)
                for k in bot_settings.get("nexaotp_keys", []):
                    if k not in keys_to_try: keys_to_try.append(k)
                for api_key in keys_to_try:
                    try:
                        headers = {"X-API-Key": api_key}
                        res = requests.get(f"{NEXAOTP_BASE_URL}/numbers/{num_id}/sms", headers=headers, timeout=15)
                        if res.status_code != 200: continue
                        s_data = res.json()
                        # NexaOTP response: {"success":true,"otp":"123456","message":"Your OTP is 123456"}
                        # otp is at ROOT level, not inside a nested array
                        if not (s_data.get("success") and s_data.get("otp")):
                            break  # This key returned valid response but no OTP yet
                        otp_code = str(s_data.get("otp", "")).strip()
                        full_sms = str(s_data.get("message", "") or s_data.get("sms", "") or s_data.get("text", "")).strip()
                        if not otp_code: break
                        # Try to extract a richer OTP from the SMS text
                        if full_sms:
                            m1 = re.search(r'(?:code\D+)?(\d{3,6}[- ]\d{3,6})', full_sms, re.IGNORECASE)
                            if m1: otp_code = m1.group(1).strip()
                            else:
                                m2 = re.search(r'(?:code|otp|kod)\D{0,10}(\d{4,8})', full_sms, re.IGNORECASE)
                                if m2: otp_code = m2.group(1)
                                else:
                                    m3 = re.search(r'\b(\d{4,8})\b', full_sms)
                                    if m3: otp_code = m3.group(1)
                        otp_key = f"nxa_{number}_{otp_code}"
                        if otp_key in processed_otps: break
                        processed_otps.add(otp_key)
                        # 🌟 Use active OTP templates (respects user's template selection)
                        reward = float(bot_settings.get("otp_reward", 0.0))
                        if reward > 0:
                            update_balance(owner_id, reward)
                        send_message(owner_id, render_otp_msg(number, otp_code, "OTP", full_sms, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp_code, reward, full_sms, app_name="OTP")})
                        if db:
                            try: db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                            except: pass
                        grp_msg = render_otp_msg(number, otp_code, "OTP", full_sms, for_group=True)
                        for fw in bot_settings.get("fw_groups", []):
                            send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp_code, fw, full_sms, app_name="OTP")})
                        break
                    except: continue
        except: pass
        time.sleep(3)




def _v21_handle_callback(data, chat_id, msg_id, callback_id):
    """v2.1 new feature admin callbacks. Returns True if handled."""
    if data == "sys_toggle_multi_number":
        bot_settings["allow_multi_number"] = not bot_settings.get("allow_multi_number", False)
        save_db()
        s = "ON ✅" if bot_settings["allow_multi_number"] else "OFF ❌"
        edit_message(chat_id, msg_id, render_body_text(
            f"🔢 <b>Multi-Number Mode: {s}</b>\n\nON = users hold multiple active numbers at once.\nOFF = new number cancels previous."
        ), reply_markup={"inline_keyboard": [[{"text": "◀ Back", "callback_data": "system_settings", "style": "primary"}]]})
        return True
    if data == "sys_private_otp_btns":
        bd = "\n".join(f"  • {b.get('text','?')}" for b in bot_settings.get("private_otp_buttons",[])) or "  (none)"
        edit_message(chat_id, msg_id, render_body_text(
            f"🔘 <b>Private OTP Buttons</b>\n\nCurrent:\n{bd}\n\nSend: <code>text|url_or_callback</code>\nSend <code>CLEAR</code> to remove all."
        ), reply_markup={"inline_keyboard": [[{"text": "◀ Back", "callback_data": "system_settings", "style": "primary"}]]})
        user_states[chat_id] = "wait_private_otp_btn"; temp_data[chat_id] = {"msg_id": msg_id}
        return True
    if data == "sys_waiting_text":
        hid = bot_settings.get("num_waiting_hidden", False)
        cur = bot_settings.get("num_waiting_text","") or "(default)"
        edit_message(chat_id, msg_id, render_body_text(
            f"⏳ <b>Waiting Text</b>\nCurrent: <code>{cur}</code>  Hidden: {'Yes' if hid else 'No'}\n\nSend new text, <code>HIDE</code>, <code>SHOW</code>, or <code>RESET</code>."
        ), reply_markup={"inline_keyboard": [[{"text": "◀ Back", "callback_data": "system_settings", "style": "primary"}]]})
        user_states[chat_id] = "wait_waiting_text"; temp_data[chat_id] = {"msg_id": msg_id}
        return True
    if data == "sys_traffic_filter":
        pl = ["All"] + [p.get("name","") for p in bot_settings.get("panels",[]) if p.get("name")]
        cf = bot_settings.get("traffic_panel_filter","") or "All"
        kbpf = [[{"text": pf, "callback_data": f"set_tf_{pf}", "style": "success" if pf==cf else "primary"}] for pf in pl[:10]]
        kbpf.append([{"text": "◀ Back", "callback_data": "system_settings", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("📊 <b>Traffic Filter</b>\n\nWhich panel's traffic do users see?"), reply_markup={"inline_keyboard": kbpf})
        return True
    if data.startswith("set_tf_"):
        tf = data[7:]; bot_settings["traffic_panel_filter"] = "" if tf=="All" else tf; save_db()
        answer_callback(callback_id, f"Filter: {tf}")
        edit_message(chat_id, msg_id, render_body_text(f"✅ Traffic filter → <b>{tf}</b>"), reply_markup={"inline_keyboard": [[{"text": "◀ Back", "callback_data": "system_settings", "style": "primary"}]]})
        return True
def xeron_sms_listener():
    global processed_otps
    while True:
        try:
            assigned = dict(xeron_assigned_numbers)
            if not assigned:
                time.sleep(4)
                continue
            fallback_keys = bot_settings.get("xeron_keys", [])
            for number, num_data in assigned.items():
                try:
                    number = str(number).replace("+", "").strip()
                    if not number:
                        continue
                    api_key = (
                        num_data.get("key")
                        if isinstance(num_data, dict) else None
                    ) or (fallback_keys[0] if fallback_keys else "")
                    if not api_key:
                        continue

                    # MINO SMS docs: GET /check?api_key=...&number=...
                    res = requests.get(
                        f"{MINO_BASE_URL}/check",
                        params={"api_key": api_key, "number": number},
                        headers={"X-MINO-API-KEY": api_key},
                        timeout=12,
                    )
                    if res.status_code not in (200, 201):
                        continue
                    data = res.json()
                    check_data = data.get("data") if isinstance(data.get("data"), dict) else {}
                    check_obj = dict(data)
                    check_obj.update(check_data)
                    check_status = str(check_obj.get("status", "")).lower()
                    allocation_status = str(check_obj.get("allocation_status", "")).lower()
                    if check_status not in ("success", "ok", "true") and allocation_status != "completed":
                        continue

                    msg_text = str(
                        check_obj.get("full_sms")
                        or check_obj.get("message")
                        or check_obj.get("sms")
                        or ""
                    ).strip()
                    otp = str(check_obj.get("otp_code") or "").strip()
                    if not otp and msg_text:
                        otp = extract_otp_code(msg_text) or ""
                    if not otp:
                        continue

                    otp_key = f"mino_{number}_{otp}"
                    if otp_key in processed_otps:
                        continue
                    processed_otps.add(otp_key)
                    owner_id = num_data if isinstance(num_data, int) else num_data.get("user")
                    if not owner_id:
                        continue

                    _mino_app = detect_service(msg_text) or "OTP"
                    _mino_full, _ = get_service_info_html(_mino_app, msg_text)
                    display_num = f"+{number}" if not number.startswith("+") else number
                    _, _mino_iso, _ = get_flag_info_from_num(display_num)
                    _mino_flag, _ = get_flag_and_code(display_num)
                    _mino_t = time.time()
                    recent_traffic[:] = [t for t in recent_traffic if _mino_t - t.get("time", 0) <= 3600]
                    recent_traffic.append({"service": _mino_full, "iso": _mino_iso, "flag": _mino_flag, "number": number, "time": _mino_t})
                    reward = float(bot_settings.get("otp_reward", 0.0))
                    if reward > 0:
                        update_balance(owner_id, reward)
                    send_message(owner_id, render_otp_msg(number, otp, _mino_full, msg_text, for_group=False), reply_markup={"inline_keyboard": build_private_otp_kb(otp, reward, msg_text, app_name=_mino_full)})
                    if db:
                        try:
                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                        except: pass
                    grp_msg = render_otp_msg(number, otp, _mino_full, msg_text, for_group=True)
                    for fw in bot_settings.get("fw_groups", []):
                        send_message(fw["chat_id"], grp_msg, reply_markup={"inline_keyboard": build_otp_kb(otp, fw, msg_text, app_name=_mino_full)})
                except:
                    continue
        except: pass
        time.sleep(4)  # MINO SMS docs recommend polling every 3–5 seconds


# ═══════════════════════════════════════════════════════════════
# 🌟 Sakil OTP & Verify Zone v2 — BUTTON STUDIO SYSTEM
# Full button name / emoji / color customizer for every bot button
# ═══════════════════════════════════════════════════════════════

_BS_REGISTRY = {
    # key: (display_name, default_emoji_id, default_style)
    "menu_get_number": ("GET NUMBER",    "5258331647358540449", "primary"),
    "menu_search":     ("SEARCH NUMBER", "5463273785777988426", "primary"),
    "menu_traffic":    ("TRAFFIC",       "5429184896637607413", "success"),
    "menu_2fa":        ("2FA ONLINE",    "5267421176841398765", "primary"),
    "menu_refer":      ("REFER",         "5229085643082056010", "success"),
    "menu_withdrawal": ("WITHDRAWAL",    "5258105663359294787", "danger"),
    "menu_support":    ("SUPPORT",       "5258513401784573443", "primary"),
    "menu_profile":    ("MY PROFILE",    "5258362837411045098", "primary"),
    "otp_copy":        ("COPY OTP",      "5258476306152038031", "success"),
    "otp_full_msg":    ("FULL MESSAGE",  "5258331647358540449", "primary"),
    "otp_group":       ("OTP GROUP",     "5285087932107989972", "primary"),
    "otp_change":      ("CHANGE NUMBER", "5465368548702446780", "danger"),
    "adm_leaderboard": ("LEADER BOARD",  "5462919317832082236", "success"),
    "adm_upload":      ("UPLOAD",        "5431757002227326599", "success"),
    "adm_broadcast":   ("BROADCAST",     "5789428375261023681", "success"),
    "adm_system":      ("SYSTEM",        "5258216851472654189", "primary"),
    "adm_delete_files":("DELETE FILES",  "5258130763148172425", "danger"),
    "adm_used_number": ("USED NUMBER",   "5462919317832082236", "success"),
    "adm_unused_number":("UNUSED NUMBER","5257965810634202885", "success"),
    "adm_close":       ("CLOSE",         "5258226313285607065", "danger"),
    "adm_blacklist":   ("BLACKLIST",     "5258226313285607065", "danger"),
    "sub_approve":     ("APPROVE",       "5462919317832082236", "success"),
    "sub_reject":      ("REJECT",        "5258226313285607065", "danger"),
    "btn_close":       ("CLOSE",         "5258226313285607065", "danger"),
    "btn_back":        ("BACK",          "5267490665117275176", "danger"),
    "btn_cancel":      ("CANCEL",        "5267490665117275176", "danger"),
}

def bs_get(key):
    """Return (name, emoji_id, style) for a button, with Button Studio overrides applied."""
    reg = _BS_REGISTRY.get(key, ("Button", "5258476306152038031", "primary"))
    ov  = bot_settings.get("btn_studio", {}).get(key, {})
    return (ov.get("name", reg[0]), ov.get("emoji", reg[1]), ov.get("style", reg[2]))

def bs_button(key, fallback_text, callback_data=None, url=None, copy_text=None,
              default_emoji=None, default_style=None, **extra):
    """Build one real bot button with its Button Studio override applied.

    `fallback_text` is kept for dynamic buttons (OTP text, plan duration, etc.).
    A custom Studio name replaces it only when the admin actually renamed the
    button; template-provided text therefore keeps working by default.
    """
    reg = _BS_REGISTRY.get(key, ("Button", "5258476306152038031", "primary"))
    override = bot_settings.get("btn_studio", {}).get(key, {})
    button = {
        "text": override.get("name") or fallback_text,
        "style": override.get("style") or default_style or reg[2],
    }
    emoji = override.get("emoji") or default_emoji or reg[1]
    if emoji:
        button["icon_custom_emoji_id"] = emoji
    if callback_data is not None:
        button["callback_data"] = callback_data
    if url is not None:
        button["url"] = url
    if copy_text is not None:
        button["copy_text"] = {"text": str(copy_text)}
    button.update(extra)
    return button

def bs_group_layout(group, buttons_by_key, trailing_buttons=None):
    """Arrange the buttons present in one context by Studio order and row width.

    A Studio group can serve more than one screen (for example OTP buttons
    appear both on an OTP message and in the active-number screen). The caller
    supplies only the buttons that exist in the current screen; this helper
    filters the saved group order to those buttons and keeps all other buttons
    in their supplied order.
    """
    ordered_keys = _bs_group_keys(group)
    ordered_buttons = []
    used = set()
    for key in ordered_keys:
        if key in buttons_by_key:
            ordered_buttons.append(buttons_by_key[key])
            used.add(key)
    for key, button in buttons_by_key.items():
        if key not in used:
            ordered_buttons.append(button)

    per_row = _bs_rows_per_row(group)
    rows = [
        ordered_buttons[start:start + per_row]
        for start in range(0, len(ordered_buttons), per_row)
    ]
    for button in trailing_buttons or []:
        rows.append([button])
    return rows

def btn_studio_main_keyboard():
    groups = [
        ("📱 Main Menu Buttons",    "bs_group_menu"),
        ("💬 OTP Buttons",          "bs_group_otp"),
        ("🛡 Admin Buttons",        "bs_group_adm"),
        ("💳 Subscription Buttons", "bs_group_sub"),
        ("🔘 System Buttons",       "bs_group_sys"),
    ]
    kb = [[{"text": g[0], "callback_data": g[1], "style": "primary"}] for g in groups]
    # ─── Service Design entry ───────────────────────────────────────────────────
    svc_row = int(bot_settings.get("service_btn_row", 1))
    svc_row_label = {1: "1/row", 2: "2/row", 3: "3/row"}.get(svc_row, "1/row")
    kb.append([{"text": f"🎨 Service Design  [{svc_row_label}]", "callback_data": "svc_design_main", "style": "success"}])
    # PART 4: Processing Message Template editor shortcut
    proc_custom = "✅ Custom" if bot_settings.get("processing_msg_template", "").strip() else "⚙️ Default"
    kb.append([{"text": f"📋 Processing Message Template ({proc_custom})", "callback_data": "dxa_proc_template", "style": "success"}])
    kb.append([{"text": "🔄 Reset ALL to Default", "callback_data": "bs_reset_all", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

# PART 2: Default canonical key order per group (used when no custom order is saved)
_BS_GROUP_DEFAULT_KEYS = {
    "menu": ["menu_get_number","menu_search","menu_traffic","menu_2fa","menu_refer","menu_withdrawal","menu_support","menu_profile"],
    "otp":  ["otp_copy","otp_full_msg","otp_group","otp_change"],
    "adm":  ["adm_leaderboard","adm_upload","adm_broadcast","adm_system","adm_delete_files","adm_used_number","adm_unused_number","adm_close"],
    "sub":  ["sub_approve","sub_reject"],
    "sys":  ["btn_close","btn_back","btn_cancel"],
}

def _bs_group_keys(group):
    """Return ordered list of bs_keys for a group, respecting any saved custom order."""
    defaults = _BS_GROUP_DEFAULT_KEYS.get(group, [])
    saved_order = bot_settings.get("btn_studio_order", {}).get(group, [])
    if saved_order:
        # Merge: keep saved order, append any new keys that appeared after the order was saved
        result = [k for k in saved_order if k in defaults]
        result += [k for k in defaults if k not in result]
        return result
    return defaults

def _bs_rows_per_row(group):
    """Return the validated Button Studio row width for a button group.

    The existing main menu used two buttons per row, so preserve that
    behaviour for the menu when no preference has been saved yet. Other
    Button Studio groups remain single-column by default.
    """
    default = 2 if group == "menu" else 1
    raw_value = bot_settings.get("btn_studio_row_layout", {}).get(group, default)
    try:
        return max(1, min(3, int(raw_value)))
    except (TypeError, ValueError):
        return default

def btn_studio_group_keyboard(group):
    keys = _bs_group_keys(group)
    # PART 2: rows per group (1 / 2 / 3 buttons per row)
    rows_per_row = _bs_rows_per_row(group)
    kb = []
    row_buf = []
    for i, k in enumerate(keys):
        name, emoji, style = bs_get(k)
        btn = {"text": f"✏️ {name}", "icon_custom_emoji_id": emoji, "callback_data": f"bs_edit_{k}", "style": style}
        row_buf.append(btn)
        if len(row_buf) >= rows_per_row:
            kb.append(row_buf)
            row_buf = []
    if row_buf:
        kb.append(row_buf)
    # Explicit row-layout controls: single, side-by-side, or three per row.
    # Direct buttons are clearer than a hidden cycle and immediately show the
    # currently selected layout.
    row_labels = {1: "1/row", 2: "2/row", 3: "3/row"}
    layout_buttons = []
    for row_width in (1, 2, 3):
        layout_buttons.append({
            "text": f"{'✅ ' if rows_per_row == row_width else ''}{row_labels[row_width]}",
            "callback_data": f"bs_rowlayout_{group}_{row_width}",
            "style": "success" if rows_per_row == row_width else "primary",
        })
    kb.append(layout_buttons)
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "btn_studio_main", "style": "danger"}])
    return {"inline_keyboard": kb}

def btn_studio_edit_keyboard(key):
    name, emoji, style = bs_get(key)
    # PART 3 — Blue color fix: use unambiguous color labels
    styles = ["primary", "success", "danger"]
    # Use ■ block + explicit name so the label is always readable regardless of emoji rendering
    slabels = {
        "primary": "🔷 BLUE  (Primary) — tap to cycle",
        "success": "🟩 GREEN (Success) — tap to cycle",
        "danger":  "🟥 RED   (Danger)  — tap to cycle",
    }
    cur_idx  = styles.index(style) if style in styles else 0
    nxt_styl = styles[(cur_idx + 1) % 3]
    # Determine which group this key belongs to (for move up/down)
    _key_group = next((g for g, keys in _BS_GROUP_DEFAULT_KEYS.items() if key in keys), None)
    kb = [
        [{"text": f"✏️ Rename: {name}", "callback_data": f"bs_setname_{key}", "style": "primary"}],
        [{"text": "🎭 Change Emoji", "icon_custom_emoji_id": emoji, "callback_data": f"bs_setemoji_{key}", "style": "primary"}],
        # PART 3 FIX: style field matches the chosen style so the button itself shows the correct color
        [{"text": slabels[style], "callback_data": f"bs_setstyle_{key}_{nxt_styl}", "style": style}],
    ]
    # PART 2: Move up / Move down within the group
    if _key_group:
        ordered = _bs_group_keys(_key_group)
        idx_in_group = ordered.index(key) if key in ordered else -1
        move_row = []
        if idx_in_group > 0:
            move_row.append({"text": "⬆ Move Up",   "callback_data": f"bs_moveup_{key}",   "style": "primary"})
        if idx_in_group >= 0 and idx_in_group < len(ordered) - 1:
            move_row.append({"text": "⬇ Move Down", "callback_data": f"bs_movedown_{key}", "style": "primary"})
        if move_row:
            kb.append(move_row)
    kb.append([{"text": "🔄 Reset this button", "callback_data": f"bs_reset1_{key}", "style": "danger"}])
    back_grp = f"bs_group_{_key_group}" if _key_group else "btn_studio_main"
    kb.append([{"text": "◀ Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": back_grp, "style": "danger"}])
    return {"inline_keyboard": kb}


# ═══════════════════════════════════════════════════════════════
# 🌟 Sakil OTP & Verify Zone v2 — SERVICE DESIGN HELPER
# ═══════════════════════════════════════════════════════════════

def build_service_keyboard(all_services, c_msg):
    """Build the service-selection inline keyboard respecting Service Design settings."""
    apps_db  = bot_settings.get("premium_apps", {})
    svc_clrs = bot_settings.get("service_design", {})        # {svc_name: "primary|success|danger"}
    per_row  = int(bot_settings.get("service_btn_row", 1))
    per_row  = max(1, min(3, per_row))

    other_app = (apps_db.get("OTHER") or {})
    default_svc_emoji = str(other_app.get("id") or "5462919317832082236")
    btn_list = []
    for s in all_services:
        emoji_id = default_svc_emoji
        _pack_app = find_pack_app(s)
        if _pack_app and _pack_app.get("id"):
            emoji_id = _pack_app["id"]
        style = svc_clrs.get(s, svc_clrs.get(s.upper(), "primary"))
        btn_list.append({"text": s, "icon_custom_emoji_id": emoji_id,
                         "callback_data": f"g_s_{s}", "style": style})

    kb = []
    row_buf = []
    for btn in btn_list:
        row_buf.append(btn)
        if len(row_buf) >= per_row:
            kb.append(row_buf)
            row_buf = []
    if row_buf:
        kb.append(row_buf)

    for b in c_msg.get("buttons", []):
        b_copy = b.copy()
        if "style" not in b_copy:
            b_copy["style"] = "primary"
        kb.append([b_copy])
    return kb


def svc_design_keyboard(all_services=None):
    """Admin keyboard for Service Design settings inside Button Studio."""
    svc_clrs = bot_settings.get("service_design", {})
    per_row  = int(bot_settings.get("service_btn_row", 1))
    per_row  = max(1, min(3, per_row))

    style_icon = {"primary": "🔷", "success": "🟩", "danger": "🟥"}
    style_label = {"primary": "Blue", "success": "Green", "danger": "Red"}

    kb = []

    # Row-layout toggle at top
    nxt_row = (per_row % 3) + 1
    row_labels = {1: "📏 1 per row", 2: "📐 2 per row", 3: "📊 3 per row"}
    kb.append([{"text": f"{row_labels[per_row]} → tap to cycle",
                "callback_data": f"svcd_row_{nxt_row}", "style": "primary"}])

    # One button per known service showing its current color
    if all_services:
        for s in sorted(all_services):
            cur_style = svc_clrs.get(s, svc_clrs.get(s.upper(), "primary"))
            icon = style_icon.get(cur_style, "🔷")
            label = style_label.get(cur_style, "Blue")
            nxt_style_map = {"primary": "success", "success": "danger", "danger": "primary"}
            nxt_st = nxt_style_map.get(cur_style, "success")
            kb.append([{"text": f"{icon} {s}  [{label}] → tap to cycle",
                        "callback_data": f"svcd_color_{s}_{nxt_st}", "style": cur_style}])

    kb.append([{"text": "🔄 Reset Service Colors", "callback_data": "svcd_reset", "style": "danger"}])
    kb.append([{"text": "◀ Back to Button Studio", "icon_custom_emoji_id": "5267490665117275176",
                "callback_data": "btn_studio_main", "style": "danger"}])
    return {"inline_keyboard": kb}


# ═══════════════════════════════════════════════════════════════
# 🌟 Sakil OTP & Verify Zone v2 — NUMBER BLACKLIST ADMIN PANEL
# ═══════════════════════════════════════════════════════════════

def blacklist_keyboard():
    bl = bot_settings.get("number_blacklist", [])
    kb = []
    for i, num in enumerate(bl[:20]):
        kb.append([{"text": f"🗑 Remove: {num}", "callback_data": f"bl_del_{i}", "style": "danger"}])
    kb.append([{"text": "➕ Add Number(s)", "icon_custom_emoji_id": "5429450987041463356", "callback_data": "bl_add", "style": "success"}])
    if len(bl) > 20:
        kb.append([{"text": f"... +{len(bl)-20} more  ↓ Download List", "callback_data": "bl_dl", "style": "primary"}])
    kb.append([{"text": "🗑 Clear All", "callback_data": "bl_clear", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}


# ═══════════════════════════════════════════════════════════════
# 🌟 Sakil OTP & Verify Zone v2 — PANEL HEALTH ALERT BACKGROUND THREAD
# ═══════════════════════════════════════════════════════════════

def panel_health_alert_thread():
    """Alert admins if any active panel goes silent for X minutes."""
    import html as _html
    _alerted = {}  # panel_name → last_alert_ts
    while True:
        try:
            # ── If Report is OFF, skip all health alerts ──────────────
            if not bot_settings.get("daily_report_on", True):
                time.sleep(120)
                continue
            alert_min = int(bot_settings.get("panel_health_alert_min", 30))
            if alert_min == 0:
                time.sleep(120)
                continue
            now = time.time()
            last_times = bot_settings.get("panel_last_otp_time", {})
            for p in bot_settings.get("panels", []):
                if p.get("status") != "ON": continue
                pname  = p.get("name", "?")
                last_t = float(last_times.get(pname, 0))
                if last_t == 0: continue  # never got an OTP yet — skip
                gap_min = (now - last_t) / 60
                last_alerted = _alerted.get(pname, 0)
                # Only alert once per alert_min window
                if gap_min >= alert_min and (now - last_alerted) > alert_min * 60:
                    _alerted[pname] = now
                    alert_msg = (
                        f"⚠️ <b>Panel Health Alert</b>\n\n"
                        f"🔴 Panel: <b>{_html.escape(pname)}</b>\n"
                        f"⏱ Silent for: <b>{gap_min:.0f} min</b> (threshold: {alert_min} min)\n\n"
                        f"<i>Please check if the panel is still active.</i>"
                    )
                    for adm in bot_settings.get("admins", [OWNER_ID]):
                        try: send_message(adm, render_body_text(alert_msg))
                        except: pass
        except Exception as _phe:
            log_admin_error("panel_health_alert_thread", _phe)
        time.sleep(120)

def subscription_expiry_thread():
    """🌟 NEW: Warns user 3 days before expiry, notifies on expiry."""
    _warned = set()
    _expired = set()
    while True:
        try:
            _now = time.time()
            for _uid_s, _exp in list(bot_settings.get("user_subscriptions", {}).items()):
                try:
                    _ef = float(_exp); _uid = int(_uid_s)
                    _days_left = (_ef - _now) / 86400
                    _wkey = f"{_uid_s}_{int(_ef)}_w"
                    if 0 < _days_left <= 3 and _wkey not in _warned:
                        _warned.add(_wkey)
                        _estr = datetime.fromtimestamp(_ef).strftime("%Y-%m-%d %H:%M")
                        try:
                            send_message(_uid, render_body_text(
                                f"◈━━━━━━━━━━━━━━━◈\n"
                                f"⚠️ <b>SUBSCRIPTION ALERT</b>\n"
                                f"◈━━━━━━━━━━━━━━━◈\n"
                                f"📅 Expires: <b>{_estr}</b>\n"
                                f"⏳ <b>{_days_left:.1f} days</b> remaining\n"
                                f"━━━━━━━━━━━━━━━\n"
                                f"Renew now to keep access! 🐉"
                            ))
                        except: pass
                    _ekey = f"{_uid_s}_{int(_ef)}_e"
                    if _days_left <= 0 and _ekey not in _expired:
                        _expired.add(_ekey)
                        try:
                            send_message(_uid, render_body_text(
                                "❌ <b>Subscription Expired!</b>\n\n"
                                "Your subscription has ended. Please renew to continue."
                            ))
                        except: pass
                except: continue
        except Exception as _sube:
            log_admin_error("subscription_expiry_thread", _sube)
        time.sleep(3600)


def daily_stats_thread():
    """⚡ Enhanced daily stats report — detailed 24h summary sent to all admins."""
    import datetime as _datetime_mod
    while True:
        try:
            _now = _datetime_mod.datetime.now()
            _rh = int(bot_settings.get("daily_report_hour", 0))
            _rm = int(bot_settings.get("daily_report_minute", 0))
            _next_candidate = _now.replace(hour=_rh, minute=_rm, second=5, microsecond=0)
            if _next_candidate <= _now:
                _next_candidate += _datetime_mod.timedelta(days=1)
            time.sleep(max(0, (_next_candidate - _datetime_mod.datetime.now()).total_seconds()))
            if not bot_settings.get("daily_report_on", True):
                continue  # Toggle respect — skip if OFF
            # ⚡ Enhanced: Build detailed 24h stats
            total_stock = sum(len(b["numbers"]) for b in number_batches.values())
            total_used = len(used_numbers_list)
            total_panels = len(bot_settings.get("panels", []))
            on_panels = sum(1 for p in bot_settings.get("panels", []) if p.get("status") == "ON")
            off_panels = total_panels - on_panels
            total_users = len(all_known_users)
            today_str = _datetime_mod.datetime.now().strftime("%Y-%m-%d %H:%M")
            # 24h OTP count from recent_traffic
            _now_ts = time.time()
            _24h_otps = sum(1 for t in recent_traffic if _now_ts - t.get("time", 0) <= 86400)
            # Top services in last 24h
            _svc_count = {}
            for t in recent_traffic:
                if _now_ts - t.get("time", 0) <= 86400:
                    svc = t.get("service", "Unknown")[:15]
                    _svc_count[svc] = _svc_count.get(svc, 0) + 1
            _top3 = sorted(_svc_count.items(), key=lambda x: x[1], reverse=True)[:3]
            _top3_str = "\n".join(f"   ▸ {s}: {c}" for s, c in _top3) if _top3 else "   ▸ No data"
            # Panel health
            _panel_lines = ""
            for p in bot_settings.get("panels", [])[:8]:
                _st = "🟢" if p.get("status") == "ON" else "🔴"
                _last = p.get("last_otp_time", 0)
                _ago = int((_now_ts - _last) / 60) if _last else 999
                _health = f"{_ago}m ago" if _last else "N/A"
                _panel_lines += f"   {_st} {p.get('name','?')[:14]} — {_health}\n"
            report = (
                f"◈━━━━━━━━━━━━━━━━━━━━━━◈\n"
                f"🐉 <b>Sakil OTP & Verify Zone — DAILY REPORT</b>\n"
                f"📅 <b>{today_str}</b>\n"
                f"◈━━━━━━━━━━━━━━━━━━━━━━◈\n\n"
                f"📊 <b>24-HOUR SUMMARY</b>\n"
                f"<code>─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─</code>\n"
                f"⚡ OTPs Delivered:  <b>{_24h_otps}</b>\n"
                f"📈 Total Assigned:  <b>{total_assigned_stats}</b>\n"
                f"👤 Total Users:     <b>{total_users}</b>\n\n"
                f"📦 <b>STOCK STATUS</b>\n"
                f"<code>─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─</code>\n"
                f"🟢 Available:  <b>{total_stock}</b>\n"
                f"✅ Used:        <b>{total_used}</b>\n\n"
                f"🖥 <b>PANEL STATUS</b>  ({on_panels}🟢 / {off_panels}🔴)\n"
                f"<code>─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─</code>\n"
                f"{_panel_lines}\n"
                f"🏆 <b>TOP SERVICES (24H)</b>\n"
                f"<code>─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─</code>\n"
                f"{_top3_str}\n\n"
                f"◈━━━━━━━━━━━━━━━━━━━━━━◈\n"
                f"<i>Auto-report • Sakil OTP & Verify Zone Ultra</i>"
            )
            for _adm in bot_settings.get("admins", [OWNER_ID]):
                try:
                    send_message(_adm, render_body_text(report))
                except Exception:
                    pass
        except Exception as _dse:
            log_admin_error("daily_stats_thread", _dse)
        time.sleep(60)  # failsafe: retry after 1 min if something went wrong


def cleanup_stale_states_thread():
    """🌟 Periodically clean expired user_cooldowns and expired_sessions."""
    while True:
        try:
            # Clean cooldowns
            _cd_ttl = max(bot_settings.get("cooldown", 10) * 60 * 4, 7200)  # 4× cooldown, min 2 h
            _cutoff = time.time() - _cd_ttl
            _stale_cd = [uid for uid, ts in list(user_cooldowns.items()) if ts < _cutoff]
            for uid in _stale_cd:
                user_cooldowns.pop(uid, None)
            # 🌟 v2: Clean expired_sessions (30-min TTL entries)
            _now_c = time.time()
            _stale_es = [k for k, v in list(expired_sessions.items()) if v.get("exp", 0) < _now_c]
            for k in _stale_es:
                expired_sessions.pop(k, None)
            # ⚡ FIX: Safe trim of processed_otps — never clear() all at once (risks losing live OTPs)
            if len(processed_otps) > 5000:
                with _otp_dedup_lock:
                    if len(processed_otps) > 5000:
                        # Remove oldest 2500 entries (keep newest 2500 for dedup protection)
                        _to_remove = list(processed_otps)[:2500]
                        processed_otps.difference_update(_to_remove)
        except Exception:
            pass
        time.sleep(1800)  # run every 30 minutes



def send_voice_bytes(chat_id, audio_bytes, caption=""):
      """Send audio bytes as Telegram voice message."""
      try:
          import io
          files={"voice":("voice.ogg",io.BytesIO(audio_bytes),"audio/ogg")}
          d2={"chat_id":chat_id,"parse_mode":"HTML"}
          if caption: d2["caption"]=caption
          requests.post(f"https://api.telegram.org/bot{TOKEN}/sendVoice",data=d2,files=files,timeout=30)
      except: pass


# ══════════════════════════════════════════════════════════════
# 💬 EMBEDDED WHATSAPP CHECKER (Neonize HTTP service)
# ══════════════════════════════════════════════════════════════
_WA_CHECKER_SOURCE = '#!/usr/bin/env python3\n"""Per-user WhatsApp checker — pure Python (Neonize / whatsmeow).\n\nSame HTTP API as the Node checker:\n  GET /status?user=ID\n  GET /qr?user=ID          -> {"ok":true,"qr":"..."}\n  GET /qr.png?user=ID      -> PNG\n  GET /pair?user=ID&phone= -> {"ok":true,"code":"..."}   (localhost only)\n  GET /check?user=ID&numbers=8801...,8802...\n  GET /logout?user=ID      (localhost only)\n  GET /sessions\n\nNeonize needs libmagic/ffmpeg only for media. This checker is text-only, so both\nare stubbed below — no system packages required.\n"""\nimport io\nimport json\nimport os\nimport re\nimport signal\nimport sys\nimport threading\nimport time\nimport types\nfrom concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout\nfrom http.server import BaseHTTPRequestHandler, ThreadingHTTPServer\nfrom urllib.parse import urlparse, parse_qs\n\n# --- Neonize compatibility stubs (text-only use) ---\nif "magic" not in sys.modules:\n    _magic = types.ModuleType("magic")\n    _magic.from_buffer = lambda *a, **k: "application/octet-stream"\n\n    class _Magic:\n        def __init__(self, *a, **k):\n            pass\n\n        def from_buffer(self, *a, **k):\n            return "application/octet-stream"\n\n    _magic.Magic = _Magic\n    sys.modules["magic"] = _magic\n\ntry:\n    import neonize.utils.ffmpeg as _nz_ffmpeg\n\n    _nz_ffmpeg.check_ffmpeg_available = lambda: None\nexcept Exception:\n    pass\n\nfrom neonize.client import NewClient, ClientFactory  # noqa: E402\nimport segno  # noqa: E402\n\nPORT = int(os.getenv("WA_CHECK_PORT", "3001"))\nHOST = os.getenv("WA_CHECK_HOST", "127.0.0.1")\nAUTH_DIR = os.getenv("WA_AUTH_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "wa_auth"))\nTOKEN = (os.getenv("WA_CHECK_TOKEN") or "").strip()\nMAX_SESSIONS = int(os.getenv("WA_MAX_SESSIONS", "20"))\nIDLE_SECONDS = int(os.getenv("WA_IDLE_MINUTES", "30")) * 60\n\nos.makedirs(AUTH_DIR, exist_ok=True)\nSESSIONS = {}\nLOCK = threading.RLock()\nPOOL = ThreadPoolExecutor(max_workers=12)\n\n\ndef sanitize_user(raw):\n    user = re.sub(r"[^0-9A-Za-z_-]", "", str(raw or ""))[:64]\n    if not user:\n        raise ValueError("invalid user")\n    return user\n\n\ndef user_db(user):\n    return os.path.join(AUTH_DIR, f"{user}.sqlite3")\n\n\ndef db_registered(db):\n    if not os.path.exists(db) or os.path.getsize(db) == 0:\n        return False\n    try:\n        return len(ClientFactory.get_all_devices_from_db(db)) > 0\n    except Exception:\n        return False\n\n\nclass Session:\n    def __init__(self, user):\n        self.user = user\n        self.db = user_db(user)\n        self.client = None\n        self.qr = None\n        self.qr_time = 0.0\n        self.pairing_code = None\n        self.pairing_phone = None\n        self.pairing_error = None\n        self.pairing_time = 0.0\n        self.last_used = time.time()\n        self.starting = False\n        self.lock = threading.RLock()\n\n\ndef get_session(raw_user):\n    user = sanitize_user(raw_user)\n    with LOCK:\n        s = SESSIONS.get(user)\n        if s is None:\n            if len(SESSIONS) >= MAX_SESSIONS:\n                idle = [x for x in SESSIONS.values() if not (x.client and x.client.is_connected)]\n                if not idle:\n                    raise RuntimeError("server_busy")\n                victim = min(idle, key=lambda x: x.last_used)\n                try:\n                    if victim.client:\n                        victim.client.disconnect()\n                except Exception:\n                    pass\n                SESSIONS.pop(victim.user, None)\n            s = Session(user)\n            SESSIONS[user] = s\n        s.last_used = time.time()\n        return s\n\n\ndef _wait(s, predicate, timeout=15.0):\n    deadline = time.time() + timeout\n    while time.time() < deadline:\n        with s.lock:\n            try:\n                if predicate():\n                    return True\n            except Exception:\n                pass\n        time.sleep(0.25)\n    return False\n\n\ndef make_client(s, new_device=False):\n    with s.lock:\n        if s.client is not None:\n            try:\n                if s.client.is_connected:\n                    return s.client\n            except Exception:\n                pass\n            try:\n                s.client.disconnect()\n            except Exception:\n                pass\n        s.qr = None\n        s.qr_time = 0.0\n        client = NewClient(s.db, uuid=str(s.user), new_device=bool(new_device))\n\n        def _on_qr(_client, data):\n            with s.lock:\n                s.qr = bytes(data)\n                s.qr_time = time.time()\n\n        client.qr(_on_qr)\n        s.client = client\n        s.starting = True\n\n        def _runner():\n            try:\n                client.connect()\n            except Exception as exc:\n                with s.lock:\n                    s.pairing_error = f"connect: {exc}"\n            finally:\n                with s.lock:\n                    s.starting = False\n\n        threading.Thread(target=_runner, daemon=True).start()\n        return client\n\n\ndef status_dict(s):\n    socket_connected = False\n    logged_in = False\n    me = None\n    if s.client is not None:\n        try:\n            socket_connected = bool(s.client.is_connected)\n        except Exception:\n            pass\n        try:\n            logged_in = bool(s.client.is_logged_in)\n        except Exception:\n            pass\n        try:\n            ident = s.client.me\n            if ident is not None:\n                user = getattr(ident, "User", None)\n                me = user.decode() if isinstance(user, bytes) else (str(user) if user else None)\n        except Exception:\n            pass\n    # The bot treats "connected" as "linked"; a QR/pairing socket is connected\n    # before login, so expose that separately as socket_connected.\n    connected = logged_in\n    registered = logged_in or db_registered(s.db)\n    return {\n        "ok": True,\n        "user": s.user,\n        "exists": bool(s.client) or registered,\n        "connected": connected,\n        "socket_connected": socket_connected,\n        "registered": registered,\n        "me": me,\n        "qr_ready": bool(s.qr and time.time() - s.qr_time < 30),\n        "pairing_code": s.pairing_code,\n        "pairing_phone": s.pairing_phone,\n        "pairing_error": s.pairing_error,\n        "pairing_age": int(time.time() - s.pairing_time) if s.pairing_time else 0,\n    }\n\n\ndef check_numbers(s, numbers):\n    with s.lock:\n        client = s.client\n    if client is None or not getattr(client, "is_logged_in", False):\n        client = make_client(s, new_device=False)\n        if not _wait(s, lambda: bool(s.client and s.client.is_logged_in), 15):\n            return None\n        client = s.client\n    try:\n        fut = POOL.submit(client.is_on_whatsapp, *numbers)\n        result = fut.result(timeout=25)\n    except FutureTimeout:\n        return [{"number": n, "exists": None, "error": "timeout"} for n in numbers]\n    except Exception as exc:\n        return [{"number": n, "exists": None, "error": str(exc)} for n in numbers]\n    by_query = {}\n    for item in result:\n        query = re.sub(r"\\D", "", str(getattr(item, "Query", "") or ""))\n        by_query[query] = bool(getattr(item, "IsIn", False))\n    return [{"number": n, "exists": by_query.get(n)} for n in numbers]\n\n\ndef qr_png(qr_bytes):\n    qr = segno.make_qr(qr_bytes)\n    buf = io.BytesIO()\n    qr.save(buf, kind="png", scale=16, border=4)\n    return buf.getvalue()\n\n\nclass Handler(BaseHTTPRequestHandler):\n    server_version = "WA-Py-Checker/1.0"\n\n    def log_message(self, *args):\n        pass\n\n    def _json(self, code, payload):\n        body = json.dumps(payload).encode()\n        self.send_response(code)\n        self.send_header("Content-Type", "application/json")\n        self.send_header("Content-Length", str(len(body)))\n        self.end_headers()\n        self.wfile.write(body)\n\n    def _png(self, code, payload):\n        self.send_response(code)\n        self.send_header("Content-Type", "image/png")\n        self.send_header("Content-Length", str(len(payload)))\n        self.send_header("Cache-Control", "no-store")\n        self.end_headers()\n        self.wfile.write(payload)\n\n    def _local(self):\n        return (self.client_address[0] or "").startswith(("127.", "::1", "::ffff:127."))\n\n    def do_GET(self):\n        parsed = urlparse(self.path)\n        params = parse_qs(parsed.query)\n        path = parsed.path\n        try:\n            if TOKEN and params.get("token", [""])[0] != TOKEN:\n                return self._json(401, {"ok": False, "error": "unauthorized"})\n            raw_user = params.get("user", ["default"])[0]\n            try:\n                user = sanitize_user(raw_user)\n            except ValueError:\n                return self._json(400, {"ok": False, "error": "invalid_user"})\n\n            if path in ("/", "/status"):\n                with LOCK:\n                    s = SESSIONS.get(user)\n                if s is None:\n                    db = user_db(user)\n                    reg = db_registered(db)\n                    return self._json(200, {\n                        "ok": True, "user": user, "exists": reg, "connected": False,\n                        "registered": reg, "me": None, "qr_ready": False,\n                        "pairing_code": None, "pairing_phone": None,\n                        "pairing_error": None, "pairing_age": 0,\n                    })\n                return self._json(200, status_dict(s))\n\n            if path == "/sessions":\n                with LOCK:\n                    data = [{\n                        "user": s.user,\n                        "connected": bool(s.client and s.client.is_logged_in),\n                        "registered": bool(s.client and s.client.is_logged_in) or db_registered(s.db),\n                        "pairing": bool(s.pairing_phone),\n                        "qr": bool(s.qr),\n                        "last_used": s.last_used,\n                    } for s in SESSIONS.values()]\n                return self._json(200, {"ok": True, "count": len(data), "max": MAX_SESSIONS, "sessions": data})\n\n            if path == "/logout":\n                if not self._local():\n                    return self._json(403, {"ok": False, "error": "logout is local-only"})\n                with LOCK:\n                    s = SESSIONS.pop(user, None)\n                if s and s.client:\n                    try:\n                        s.client.logout()\n                    except Exception:\n                        pass\n                    try:\n                        s.client.disconnect()\n                    except Exception:\n                        pass\n                try:\n                    for _suffix in ("", "-wal", "-shm"):\n                        try:\n                            os.remove(user_db(user) + _suffix)\n                        except Exception:\n                            pass\n                except Exception:\n                    pass\n                return self._json(200, {"ok": True})\n\n            if path in ("/qr", "/qr.png"):\n                try:\n                    s = get_session(user)\n                except RuntimeError as exc:\n                    return self._json(503, {"ok": False, "error": str(exc)})\n                with s.lock:\n                    logged = bool(s.client and s.client.is_logged_in)\n                if logged:\n                    return self._json(400, {"ok": False, "error": "already_connected"})\n                if db_registered(s.db):\n                    return self._json(400, {"ok": False, "error": "already_registered"})\n                if not s.qr or time.time() - s.qr_time > 25:\n                    make_client(s, new_device=True)\n                if not _wait(s, lambda: bool(s.qr and time.time() - s.qr_time < 25), 15):\n                    return self._json(404, {"ok": False, "error": "qr_not_ready"})\n                if path == "/qr":\n                    return self._json(200, {"ok": True, "qr": s.qr.decode(errors="replace")})\n                return self._png(200, qr_png(s.qr))\n\n            if path == "/pair":\n                if not self._local():\n                    return self._json(403, {"ok": False, "error": "pairing is local-only"})\n                phone = re.sub(r"\\D", "", params.get("phone", [""])[0])\n                if not (7 <= len(phone) <= 15):\n                    return self._json(400, {"ok": False, "error": "invalid phone number"})\n                try:\n                    s = get_session(user)\n                except RuntimeError as exc:\n                    return self._json(503, {"ok": False, "error": str(exc)})\n                with s.lock:\n                    if s.client and s.client.is_logged_in:\n                        return self._json(400, {"ok": False, "error": "already_connected"})\n                    if db_registered(s.db):\n                        return self._json(400, {"ok": False, "error": "already_registered"})\n                    if s.pairing_code and s.pairing_phone == phone and time.time() - s.pairing_time < 120:\n                        return self._json(200, {"ok": True, "code": s.pairing_code, "reused": True})\n                    s.pairing_code = None\n                    s.pairing_error = None\n                    s.pairing_phone = phone\n                    s.pairing_time = time.time()\n                make_client(s, new_device=True)\n                if not _wait(s, lambda: bool(s.client and s.client.is_connected), 15):\n                    return self._json(408, {"ok": False, "error": "pairing_timeout"})\n                try:\n                    fut = POOL.submit(s.client.PairPhone, phone, False)\n                    code = fut.result(timeout=20)\n                except FutureTimeout:\n                    return self._json(408, {"ok": False, "error": "pairing_timeout"})\n                except Exception as exc:\n                    with s.lock:\n                        s.pairing_error = str(exc)\n                    return self._json(400, {"ok": False, "error": str(exc)})\n                with s.lock:\n                    s.pairing_code = code\n                return self._json(200, {"ok": True, "code": code})\n\n            if path == "/check":\n                numbers = [re.sub(r"\\D", "", n) for n in params.get("numbers", [""])[0].split(",") if n.strip()]\n                if not numbers:\n                    return self._json(400, {"ok": False, "error": "numbers_required"})\n                if len(numbers) > 20:\n                    return self._json(400, {"ok": False, "error": "max_20_numbers"})\n                with LOCK:\n                    s = SESSIONS.get(user)\n                if s is None:\n                    if not db_registered(user_db(user)):\n                        return self._json(503, {"ok": False, "error": "not_linked", "needs_link": True})\n                    s = get_session(user)\n                if not (s.client and s.client.is_logged_in) and not db_registered(s.db):\n                    return self._json(503, {"ok": False, "error": "not_linked", "needs_link": True})\n                results = check_numbers(s, numbers)\n                if results is None:\n                    return self._json(503, {"ok": False, "error": "not_connected", "needs_link": False})\n                return self._json(200, {"ok": True, "results": results})\n\n            return self._json(404, {"ok": False, "error": "not_found"})\n        except Exception as exc:\n            return self._json(500, {"ok": False, "error": str(exc)})\n\n\ndef idle_cleaner():\n    while True:\n        time.sleep(300)\n        now = time.time()\n        with LOCK:\n            for user, s in list(SESSIONS.items()):\n                if s.pairing_phone:\n                    continue\n                if now - s.last_used > IDLE_SECONDS:\n                    try:\n                        if s.client:\n                            s.client.disconnect()\n                    except Exception:\n                        pass\n                    SESSIONS.pop(user, None)\n\n\ndef shutdown(*_):\n    try:\n        threading.Thread(target=server.shutdown, daemon=True).start()\n    except Exception:\n        pass\n    time.sleep(0.2)\n    os._exit(0)\n\n\ndef start_server():\n    global server\n    server = ThreadingHTTPServer((HOST, PORT), Handler)\n    threading.Thread(target=idle_cleaner, daemon=True).start()\n    try:\n        signal.signal(signal.SIGINT, shutdown)\n        signal.signal(signal.SIGTERM, shutdown)\n    except Exception:\n        pass  # embedded mode runs this in a worker thread\n    print(f"🚀 Python WA checker on http://{HOST}:{PORT} (max {MAX_SESSIONS} sessions)")\n    server.serve_forever()\n\n\nif __name__ == "__main__":\n    start_server()\n'

def _start_embedded_wa_checker():
    if os.getenv("WA_CHECK_EMBEDDED", "1") == "0":
        return
    try:
        ns = {"__name__": "wa_checker_embedded", "__file__": os.path.abspath(__file__)}
        exec(compile(_WA_CHECKER_SOURCE, "<embedded_wa_checker>", "exec"), ns)
        threading.Thread(target=ns["start_server"], daemon=True).start()
        print("💬 Embedded WhatsApp checker starting on port 3001")
    except Exception as e:
        print(f"⚠️ Embedded WhatsApp checker failed: {e}")


def main():
    global BOT_USERNAME
    res = api_call("getMe")
    if res.get("ok"): BOT_USERNAME = res["result"]["username"]
    print(f"⚡ Sakil OTP & Verify Zone v2 starting... @{BOT_USERNAME}")

    threading.Thread(target=panel_monitor_thread, daemon=True).start()
    threading.Thread(target=global_sms_listener, daemon=True).start()
    threading.Thread(target=voltx_sms_listener, daemon=True).start()
    threading.Thread(target=voltx_console_listener, daemon=True).start()
    threading.Thread(target=stex_console_listener, daemon=True).start()
    threading.Thread(target=zenex_sms_listener, daemon=True).start()
    threading.Thread(target=zenex_console_listener, daemon=True).start()
    threading.Thread(target=yehub_sms_listener, daemon=True).start()
    threading.Thread(target=yehub_console_listener, daemon=True).start()
    threading.Thread(target=nexusx_sms_listener, daemon=True).start()
    threading.Thread(target=numpanel_sms_listener, daemon=True).start()
    threading.Thread(target=numpanel_public_otp_thread, daemon=True).start()
    threading.Thread(target=fastx_sms_listener, daemon=True).start()
    threading.Thread(target=nexaotp_sms_listener, daemon=True).start()
    threading.Thread(target=xeron_sms_listener, daemon=True).start()
    threading.Thread(target=auto_backup_thread, daemon=True).start()
    threading.Thread(target=subscription_expiry_thread, daemon=True).start()
    threading.Thread(target=daily_stats_thread, daemon=True).start()
    threading.Thread(target=cleanup_stale_states_thread, daemon=True).start()
    threading.Thread(target=panel_health_alert_thread, daemon=True).start()
    print("◈━━ Sakil OTP & Verify Zone v2 — All systems online ━━◈")
    _start_embedded_wa_checker()
    
    # 🌟 PRO-LEVEL FAST SYSTEM: 500 Workers Pool
    executor = ThreadPoolExecutor(max_workers=50)
    
    offset = None
    while True:
        try:
            updates = api_call(f"getUpdates?timeout=30&offset={offset}")  # ⚡ 50→30s
            if updates and "result" in updates:
                for update in updates["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update: 
                        executor.submit(handle_message, update["message"])
                    elif "callback_query" in update: 
                        executor.submit(handle_callback, update["callback_query"])
        except Exception as e:
            log_admin_error("main_getUpdates_loop", e)
            time.sleep(2)
app = Flask(__name__)

@app.route("/")
def home():
    return "OK", 200

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()
if __name__ == "__main__":
    # 🌟 VPS CRASH FIX: Auto-restart main() if it crashes with exponential backoff
    _restart_delay = 5
    while True:
        try:
            main()
            _restart_delay = 5  # FIX: reset backoff after successful run
        except KeyboardInterrupt:
            print("⛔ Bot stopped by user.")
            break
        except Exception as _crash:
            print(f"💥 CRASH in main(): {_crash}. Restarting in {_restart_delay}s...")
            try: log_admin_error("main_crash", _crash)
            except: pass
            time.sleep(_restart_delay)
            _restart_delay = min(_restart_delay * 2, 60)  # max 60s between retries
