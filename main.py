import sys
import os

# Fix PyInstaller PySide6 DLL path resolution
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    pyside_dir = os.path.join(sys._MEIPASS, "PySide6")
    if os.path.isdir(pyside_dir):
        os.add_dll_directory(pyside_dir)
        os.environ["PATH"] = pyside_dir + os.pathsep + os.environ.get("PATH", "")

# In a windowed (no-console) exe, stdout/stderr are None; make them harmless.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import asyncio
import threading
import queue
import traceback
import html
import datetime
import re
import ctypes
import urllib.request

from PySide6.QtCore import (
    Qt, QObject, Signal, QUrl, QSize, QRectF, QSettings, QTimer, QEvent, QPoint,
    QPropertyAnimation, QEasingCurve, QPointF
)
from PySide6.QtGui import (
    QFont, QColor, QIcon, QPixmap, QDesktopServices, QPainter, QPalette, QImage, QTextDocument,
    QLinearGradient, QRadialGradient, QPen, QFontDatabase, QPainterPath, QPolygonF
)
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QPushButton, QLineEdit, QSlider, QFrame, QTextBrowser,
    QCheckBox, QFileDialog, QSplitter, QMessageBox, QDialog,
    QGraphicsDropShadowEffect, QGraphicsOpacityEffect, QScrollArea
)

try:
    from TikTokLive import TikTokLiveClient
    from TikTokLive.events import (
        ConnectEvent, DisconnectEvent, CommentEvent, GiftEvent,
        LikeEvent, FollowEvent, ShareEvent
    )
    try:
        from TikTokLive.events import JoinEvent
    except Exception:
        JoinEvent = None
    try:
        from TikTokLive.events import RoomUserSeqEvent
    except Exception:
        RoomUserSeqEvent = None
    IMPORT_ERROR = None
except Exception:
    TikTokLiveClient = None
    JoinEvent = None
    RoomUserSeqEvent = None
    IMPORT_ERROR = traceback.format_exc()

APP_NAME = "TikTok Live Chat"
DEVELOPER_NAME = "ناصر الحربي"
TIKTOK_URL = "https://www.tiktok.com/@brianksa"
X_URL = "https://x.com/yyppv"
SUPPORT_URL = "https://creators.sa/bri7"

# ---- Antigravity & Deep Nebula Design Tokens ----
ACCENT = "#a855f7"          # Vibrant Neon Purple
ACCENT_SOFT = "#c084fc"     # Soft Lavender Glow
C_INDIGO = "#6366f1"        # Antigravity Indigo
C_BG_DEEP = "#080a12"       # Deep Space Void
C_CARD_BG = "#101424"       # Glass Surface
C_TEXT = "#f8fafc"          # Crisp White
C_MUTED = "#94a3b8"         # Slate Muted
C_DIM = "#64748b"           # Dimmed Text
C_CYAN = "#38bdf8"          # Electric Sky Blue (Used for Join & Diamonds)
C_PINK = "#f472b6"          # Neon Rose
C_MINT = "#34d399"          # Emerald Mint
C_AMBER = "#fbbf24"         # Gold Crown
C_RED = "#fb7185"           # Alert Coral
C_TIME = "#94a3b8"
C_EVENT = "#cbd5e1"

ROLE_COLORS = {"streamer": "#fbbf24", "mod": "#34d399", "sub": "#e879f9"}
ROLE_ORDER = ("streamer", "mod", "sub")

CHAT_ROW_LIMIT = 500
GIFT_ROW_LIMIT = 300
INTERACTION_ROW_LIMIT = 400
COMMENT_BATCH_SIZE = 300
LOG_LIMIT = 50000

OFFLINE_ERRORS = {"UserOfflineError", "LiveNotFound", "HostNotFoundError"}
FATAL_ERRORS = {"UserNotFoundError", "AgeRestrictedError"}


# ---------------- Paths ----------------
def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def user_data_dir():
    if getattr(sys, "frozen", False):
        folder = os.path.dirname(sys.executable)
    else:
        folder = os.path.dirname(os.path.abspath(__file__))
    if not os.access(folder, os.W_OK):
        folder = os.path.join(os.environ.get("APPDATA", folder), "TikTokLiveChat")
        os.makedirs(folder, exist_ok=True)
    return folder


# ---------------- Translations ----------------
TR = {
    "en": {
        "app_title": "Live Chat", "app_subtitle": "Antigravity Stream Studio",
        "settings": "⚙  Settings", "hide_settings": "⚙  Hide settings",
        "about": "About", "stream_mode": "⛶  Stream Mode", "lang_btn": "العربية",
        "user_placeholder": "TikTok username  •  enter without @",
        "connect": "Connect to LIVE", "cancel": "Cancel", "disconnect": "Disconnect",
        "retry": "Retry connection", "stopping": "Stopping…",
        "viewers": "Viewers", "likes": "Likes", "diamonds": "Earned Diamonds", "followers": "Followers",
        "live_chat": "Live Chat", "gifts": "Gifts", "interactions": "Interactions", "top_supporters": "Top Supporters",
        "autoscroll": "Auto-scroll",
        "wait_comments": "Waiting for comments…", "wait_gifts": "Gifts will appear here…",
        "wait_interactions": "Likes, follows and shares will appear here…",
        "wait_top": "No gifts yet",
        "text_size": "Text size", "opacity": "Window opacity", "bg_opacity": "Background opacity",
        "clear": "Clear logs", "copy": "Copy all", "export": "Export log", "preview_summary": "📊 Stream Summary",
        "on_top": "Always on top", "timestamps": "Timestamps", "events": "Show events",
        "transparent": "Transparent background", "text_shadow": "Text shadow",
        "auto_reconnect": "Auto-reconnect", "wait_live": "Wait for LIVE", "show_top": "Top supporters",
        "transparent_hint": "Transparent background clears the window so only messages and gifts show over your game "
                            "(0% = fully clear). Drag the top bar to move the window and drag any edge to resize it.",
        "transparent_tip": "Makes the window background clear so only the text shows over your game.",
        "shadow_tip": "Dark outline around the text so it stays readable over any game.",
        "msg_backing": "Message background",
        "backing_tip": "Soft dark plate behind each message so text stays readable when the window is transparent.",
        "win_min": "Minimize", "win_max": "Maximize", "win_restore": "Restore", "win_close": "Close",
        "sc_text": "Text", "sc_opacity": "Opacity", "sc_bg": "Background", "sc_transparent": "Transparent",
        "sc_hide": "Hide controls", "sc_exit": "Exit Stream Mode",
        "role_streamer": "STREAMER", "role_mod": "MOD", "role_sub": "SUB",
        "st_connected": "connected", "st_connecting": "connecting", "st_disconnected": "disconnected",
        "st_error": "connection error", "st_retrying": "reconnecting", "st_copied": "copied to clipboard",
        "st_exported": "log exported", "st_disconnecting": "disconnecting", "st_stopping": "stopping",
        "m_connecting": "Connecting to @{name}…", "m_connected": "Connected to @{name}",
        "m_closed": "The LIVE connection has closed.", "m_reconnect": "Reconnecting in {n}s…",
        "m_wait_live": "@{name} is not live. Waiting for the stream to start…",
        "m_offline": "@{name} is not live right now.",
        "m_stopped": "Disconnected.", "m_enter_name": "Enter a TikTok username first.",
        "m_running": "A connection attempt is already running.",
        "m_not_installed": "TikTokLive is not installed correctly. Run: py -m pip install -U TikTokLive",
        "m_import": "TikTokLive could not be imported. Install/update it using: pip install -U TikTokLive",
        "m_liked": "liked (+{n})", "m_followed": "followed", "m_shared": "shared the LIVE", "m_sent": "sent",
        "wait_join": "Waiting for viewers to join…",
        "err_title": "TikTok LIVE connection failed", "err_text": "Could not connect to the LIVE stream",
        "err_info": "See the error details below. You can copy them for troubleshooting.",
        "export_title": "Export Chat Log", "export_failed": "Export failed",
        "about_window": "About the developer", "about_badge": "♥  MADE WITH PASSION",
        "about_title": "About the developer",
        "about_story": "I built this app with love and passion to give you a better way to follow "
                       "TikTok LIVE comments and gifts while streaming. I hope it helps make your streams "
                       "more distinctive and professional.\n\nThank you to everyone who uses and supports it. "
                       "Your support keeps me improving it and adding more features.",
        "about_close": "Close", "about_support": "Support me",
    },
    "ar": {
        "app_title": "الدردشة المباشرة", "app_subtitle": "واجهة بث تيك توك التفاعلية",
        "settings": "⚙  الإعدادات", "hide_settings": "⚙  إخفاء الإعدادات",
        "about": "عن المطوّر", "stream_mode": "⛶  وضع البث", "lang_btn": "English",
        "user_placeholder": "اسم مستخدم تيك توك  •  بدون @",
        "connect": "الاتصال بالبث", "cancel": "إلغاء", "disconnect": "قطع الاتصال",
        "retry": "إعادة المحاولة", "stopping": "جارٍ الإيقاف…",
        "viewers": "المشاهدون", "likes": "الإعجابات", "diamonds": "الألماس المكتسب", "followers": "المتابعون",
        "live_chat": "التعليقات", "gifts": "الهدايا", "interactions": "التفاعلات", "top_supporters": "أفضل الداعمين",
        "autoscroll": "تمرير تلقائي",
        "wait_comments": "بانتظار التعليقات…", "wait_gifts": "ستظهر الهدايا هنا…",
        "wait_interactions": "ستظهر الإعجابات والمتابعات والمشاركات هنا…",
        "wait_top": "لا توجد هدايا بعد",
        "text_size": "حجم الخط", "opacity": "شفافية النافذة", "bg_opacity": "شفافية الخلفية",
        "clear": "مسح السجل", "copy": "نسخ الكل", "export": "تصدير السجل", "preview_summary": "📊 ملخص البث",
        "on_top": "فوق كل النوافذ", "timestamps": "الوقت", "events": "عرض الأحداث",
        "transparent": "خلفية شفافة", "text_shadow": "ظل النص",
        "auto_reconnect": "إعادة اتصال تلقائية", "wait_live": "انتظار بدء البث", "show_top": "لوحة الداعمين",
        "transparent_hint": "الخلفية الشفافة تجعل النافذة شفافة فيظهر النص فقط فوق اللعبة (0% = شفاف بالكامل). "
                            "اسحب الشريط العلوي لتحريك النافذة، واسحب أي حافة لتغيير الحجم.",
        "transparent_tip": "تجعل خلفية النافذة شفافة ويظهر النص فقط فوق اللعبة.",
        "shadow_tip": "حدّ داكن حول النص ليبقى مقروءًا فوق أي لعبة.",
        "msg_backing": "خلفية الرسائل",
        "backing_tip": "طبقة داكنة خفيفة خلف كل رسالة لتبقى مقروءة عندما تكون النافذة شفافة.",
        "win_min": "تصغير", "win_max": "تكبير", "win_restore": "استعادة", "win_close": "إغلاق",
        "sc_text": "الخط", "sc_opacity": "الشفافية", "sc_bg": "الخلفية", "sc_transparent": "شفاف",
        "sc_hide": "إخفاء الأزرار", "sc_exit": "خروج من وضع البث",
        "role_streamer": "ستريمر", "role_mod": "مشرف", "role_sub": "مشترك",
        "st_connected": "متصل", "st_connecting": "جارٍ الاتصال", "st_disconnected": "غير متصل",
        "st_error": "خطأ في الاتصال", "st_retrying": "إعادة الاتصال", "st_copied": "تم النسخ",
        "st_exported": "تم التصدير", "st_disconnecting": "جارٍ القطع", "st_stopping": "جارٍ الإيقاف",
        "m_connecting": "جارٍ الاتصال بـ @{name}…", "m_connected": "تم الاتصال بـ @{name}",
        "m_closed": "انتهى الاتصال بالبث.", "m_reconnect": "إعادة المحاولة بعد {n} ثانية…",
        "m_wait_live": "@{name} ليس في بث الآن. بانتظار بدء البث…",
        "m_offline": "@{name} ليس في بث حاليًا.",
        "m_stopped": "تم قطع الاتصال.", "m_enter_name": "اكتب اسم مستخدم تيك توك أولًا.",
        "m_running": "هناك محاولة اتصال قيد التنفيذ.",
        "m_not_installed": "مكتبة TikTokLive غير مثبتة بشكل صحيح. نفّذ: py -m pip install -U TikTokLive",
        "m_import": "تعذّر استيراد TikTokLive. ثبّتها أو حدّثها بالأمر: pip install -U TikTokLive",
        "m_liked": "أعجبه (+{n})", "m_followed": "تابع الحساب", "m_shared": "شارك البث", "m_sent": "أرسل",
        "wait_join": "بانتظار دخول المشاهدين…",
        "err_title": "فشل الاتصال بالبث", "err_text": "تعذّر الاتصال بالبث المباشر",
        "err_info": "راجع تفاصيل الخطأ أدناه. يمكنك نسخها وإرسالها للتشخيص.",
        "export_title": "تصدير سجل الدردشة", "export_failed": "فشل التصدير",
        "about_window": "عن المطوّر", "about_badge": "♥  صُنع بكل شغف",
        "about_title": "عن المطوّر",
        "about_story": "صنعت هذا البرنامج بكل حب وشغف لتقديم تجربة أجمل لمتابعة "
                       "تعليقات وهدايا TikTok LIVE أثناء البث. أتمنى أن يساعدكم "
                       "على جعل بثوثكم أكثر تميزًا واحترافية.\n\nشكرًا لكل شخص يستخدم البرنامج ويدعمه. "
                       "دعمكم هو الدافع للاستمرار في التطوير وإضافة المزيد من المميزات.",
        "about_close": "إغلاق", "about_support": "ادعمني",
    },
}

TIKTOK_EMOJI = {
    "thumb": "👍", "thumbsup": "👍", "like": "👍", "ok": "👌", "ok_hand": "👌",
    "v": "✌️", "peace": "✌️", "victory": "✌️", "wave": "👋",
    "raise_hand": "🙋", "raised_hand": "🙋", "pray": "🙏", "clap": "👏",
    "muscle": "💪", "fist": "✊", "punch": "👊", "metal": "🤘",
    "handshake": "🤝", "crossed_fingers": "🤞", "point_up": "☝️",
    "point_down": "👇", "point_left": "👈", "point_right": "👉",
    "facepalm": "🤦", "shrug": "🤷", "heart": "❤️", "hearts": "❤️",
    "love": "😍", "love_you": "🤟", "broken_heart": "💔", "purple_heart": "💜",
    "blue_heart": "💙", "green_heart": "💚", "yellow_heart": "💛",
    "orange_heart": "🧡", "black_heart": "🖤", "white_heart": "🤍",
    "sparkling_heart": "💖", "heartbeat": "💓", "heartpulse": "💗",
    "two_hearts": "💕", "revolving_hearts": "💞", "cupid": "💘",
    "gift_heart": "💝", "heart_eyes": "😍", "kiss": "😘", "kissing_heart": "😘",
    "joy": "😂", "laugh": "😂", "lol": "😂", "cry": "😭", "sob": "😭",
    "sad": "😢", "tear": "🥲", "smile": "😄", "happy": "😊", "grin": "😁",
    "blush": "😊", "wink": "😉", "cool": "😎", "sunglasses": "😎",
    "thinking": "🤔", "think": "🤔", "shock": "😱", "scream": "😱",
    "wow": "😲", "astonished": "😲", "flushed": "😳", "drool": "🤤",
    "angry": "😠", "rage": "😡", "mad": "😠", "devil": "😈",
    "smiling_imp": "😈", "halo": "😇", "angel": "😇", "sleep": "😴",
    "sleeping": "😴", "yawn": "🥱", "neutral": "😐", "smirk": "😏",
    "relieved": "😌", "pensive": "😔", "confused": "😕", "worried": "😟",
    "frown": "☹️", "nauseated": "🤢", "sick": "🤒", "hot": "🥵", "cold": "🥶",
    "party": "🥳", "partying": "🥳", "star_struck": "🤩", "star-struck": "🤩",
    "fire": "🔥", "100": "💯", "star": "⭐", "star2": "🌟", "sparkles": "✨",
    "dizzy": "💫", "boom": "💥", "collision": "💥", "anger": "💢",
    "sweat_drops": "💦", "dash": "💨", "notes": "🎶", "musical_note": "🎵",
    "crown": "👑", "diamond": "💎", "gem": "💎", "gift": "🎁",
    "trophy": "🏆", "medal": "🏅", "moneybag": "💰", "money": "💵",
    "rocket": "🚀", "zap": "⚡", "sunny": "☀️", "cloud": "☁️",
    "umbrella": "☂️", "snowflake": "❄️", "snowman": "☃️", "comet": "☄️",
    "ocean": "🌊", "earth": "🌍", "rose": "🌹", "sunflower": "🌻",
    "cherry": "🍒", "strawberry": "🍓", "apple": "🍎", "peach": "🍑",
    "lemon": "🍋", "grapes": "🍇", "watermelon": "🍉", "banana": "🍌",
    "pizza": "🍕", "burger": "🍔", "fries": "🍟", "cake": "🎂",
    "birthday": "🎂", "cookie": "🍪", "candy": "🍬", "chocolate": "🍫",
    "coffee": "☕", "tea": "🍵", "milk": "🥛", "cat": "🐱", "dog": "🐶",
    "panda": "🐼", "unicorn": "🦄", "dragon": "🐉", "tiger": "🐯",
    "lion": "🦁", "bear": "🐻", "monkey": "🐵", "pig": "🐷", "rabbit": "🐰",
    "mouse": "🐭", "hamster": "🐹", "fox": "🦊", "wolf": "🐺", "cow": "🐮",
    "whale": "🐳", "dolphin": "🐬", "fish": "🐟", "bird": "🐦", "chicken": "🐔",
    "penguin": "🐧", "elephant": "🐘", "bee": "🐝", "butterfly": "🦋",
    "skull": "💀", "ghost": "👻", "alien": "👽", "robot": "🤖",
    "poop": "💩", "heart_eyes_cat": "😻", "clown": "🤡", "eyes": "👀",
    "eye": "👁️", "brain": "🧠", "heart_on_fire": "❤️‍🔥", "woman_dancing": "💃",
    "man_dancing": "🕺", "dancer": "💃", "ok_woman": "🙆", "no_good": "🙅",
    "information_desk_person": "💁", "bow": "🙇"
}


# ---------------- Helpers ----------------
def replace_emoji(text):
    if not text:
        return text
    return re.sub(
        r"\[([A-Za-z0-9_\-]+)\]",
        lambda match: TIKTOK_EMOJI.get(match.group(1).lower(), match.group(0)),
        str(text)
    )


def fmt_num(n):
    n = int(n)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,}"


def fmt_time_ar(dt):
    h = dt.hour
    m = dt.minute
    ampm = "ص" if h < 12 else "م"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {ampm}"


def fmt_date_ar(dt):
    days = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    months = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
              "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    return f"{days[dt.weekday()]}، {dt.day} {months[dt.month - 1]} {dt.year}"


def normalize_username(text):
    if text is None:
        return ""
    cleaned = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]", "", str(text))
    cleaned = re.sub(r"\s+", "", cleaned)
    cleaned = cleaned.replace("@", "")
    return cleaned.lower()


def _flag(obj, name):
    try:
        value = getattr(obj, name, False)
        if callable(value):
            value = value()
        return bool(value)
    except Exception:
        return False


def _badge_text(badge):
    parts = []
    for attr in ("name", "badge_scene_type", "display_type", "text", "scene"):
        try:
            value = getattr(badge, attr, None)
            if value:
                parts.append(str(value))
        except Exception:
            pass
    try:
        parts.append(str(badge)[:600])
    except Exception:
        pass
    return " ".join(parts).lower()


def detect_roles(user, streamer_name):
    roles = []
    if user is None:
        return roles
    uid = str(getattr(user, "unique_id", "") or "").lower().lstrip("@")
    is_streamer = bool(streamer_name) and uid == streamer_name.lower().lstrip("@")
    text = ""
    for attr in ("badges", "badge_list"):
        seq = getattr(user, attr, None)
        if not seq:
            continue
        try:
            for badge in seq:
                text += " " + _badge_text(badge)
        except TypeError:
            pass
    is_mod = _flag(user, "is_moderator") or "moderator" in text
    is_sub = (_flag(user, "is_subscriber") or "subscri" in text or "fans" in text)
    if is_streamer or _flag(user, "is_anchor"):
        roles.append("streamer")
    if is_mod:
        roles.append("mod")
    if is_sub:
        roles.append("sub")
    return roles


def gift_image_url(gift):
    candidates = []
    for attr in ("image", "icon", "image_url", "icon_url"):
        obj = getattr(gift, attr, None)
        if obj is None:
            continue
        if isinstance(obj, str):
            candidates.append(obj)
            continue
        for list_attr in ("url_list", "urls"):
            urls = getattr(obj, list_attr, None)
            if urls:
                try:
                    candidates.extend(str(u) for u in urls)
                except TypeError:
                    pass
        single = getattr(obj, "url", None)
        if isinstance(single, str):
            candidates.append(single)
    candidates = [c for c in candidates if c.startswith("http")]
    if not candidates:
        return ""
    candidates.sort(key=lambda u: 0 if (".png" in u.lower() or ".jpg" in u.lower() or ".jpeg" in u.lower()) else 1)
    return candidates[0]


def fetch_image_bytes(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            return resp.read(600_000)
    except Exception:
        return None


class Bridge(QObject):
    message = Signal(str, str, str, str)
    chat = Signal(str, str, str)
    interaction = Signal(str, str, str, str)
    gift = Signal(str, str, int, int, str)
    giftimage = Signal(str, object)
    joined = Signal(str)
    session_ended = Signal()
    status = Signal(str, str)
    state = Signal(str)
    error = Signal(str)
    viewers = Signal(int)
    likes = Signal(int)
    diamonds = Signal(int)
    followers = Signal(int)


# ---------------- Painted surfaces (Antigravity Glass & Nebula Aesthetic) ----------------
class Backdrop(QFrame):
    """Deep space backdrop with subtle Antigravity purple/indigo nebula glow."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._alpha = 238
        self._edge = 0
        self._radius = 0
        self._header_h = 70

    def set_look(self, alpha, edge, radius):
        alpha = max(0, min(255, int(alpha)))
        edge = max(0, min(255, int(edge)))
        if (alpha, edge, radius) != (self._alpha, self._edge, self._radius):
            self._alpha, self._edge, self._radius = alpha, edge, radius
            self.update()

    def set_hit_header(self, height):
        height = int(height)
        if height != self._header_h:
            self._header_h = height
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._alpha > 0 or self._edge > 0:
            w, h = max(1, self.width()), max(1, self.height())
            rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

            base_grad = QLinearGradient(0, 0, w, h)
            base_grad.setColorAt(0.0, QColor(11, 14, 28, self._alpha))
            base_grad.setColorAt(0.5, QColor(8, 10, 18, self._alpha))
            base_grad.setColorAt(1.0, QColor(14, 11, 29, self._alpha))
            p.setBrush(base_grad)
            p.setPen(QPen(QColor(168, 85, 247, self._edge), 1) if self._edge > 0 else Qt.PenStyle.NoPen)
            p.drawRoundedRect(rect, self._radius, self._radius)

            if self._alpha > 40:
                glow_alpha = int(self._alpha * 0.22)
                rad = QRadialGradient(w * 0.5, 0, max(w, h) * 0.65)
                rad.setColorAt(0.0, QColor(139, 92, 246, glow_alpha))
                rad.setColorAt(0.5, QColor(56, 189, 248, int(glow_alpha * 0.35)))
                rad.setColorAt(1.0, QColor(8, 10, 18, 0))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(rad)
                p.drawRoundedRect(rect, self._radius, self._radius)

        if self._alpha < 12:
            p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(0, 0, 0, 4))
            w, h, ring = self.width(), self.height(), 8
            p.drawRect(0, 0, w, self._header_h)
            p.drawRect(0, h - ring, w, ring)
            p.drawRect(0, 0, ring, h)
            p.drawRect(w - ring, 0, ring, h)
        p.end()


class Card(QFrame):
    """Antigravity Glass Card with subtle luminous top/border sheen."""
    def __init__(self, fill=14, edge=38, radius=18, accent_border=False, parent=None):
        super().__init__(parent)
        self._base_fill, self._base_edge, self._radius = fill, edge, radius
        self._fill, self._edge = fill, edge
        self._accent_border = accent_border

    def set_look(self, fill=None, edge=None):
        fill = self._base_fill if fill is None else max(0, min(255, int(fill)))
        edge = self._base_edge if edge is None else max(0, min(255, int(edge)))
        if (fill, edge) != (self._fill, self._edge):
            self._fill, self._edge = fill, edge
            self.update()

    def paintEvent(self, event):
        if self._fill <= 0 and self._edge <= 0:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        grad = QLinearGradient(0, 0, 0, max(1, self.height()))
        grad.setColorAt(0.0, QColor(28, 34, 62, min(255, self._fill + 12)))
        grad.setColorAt(1.0, QColor(16, 20, 38, self._fill))
        p.setBrush(grad)

        if self._edge > 0:
            if self._accent_border:
                p.setPen(QPen(QColor(168, 85, 247, min(255, self._edge + 70)), 1.2))
            else:
                p.setPen(QPen(QColor(148, 163, 184, self._edge), 1))
        else:
            p.setPen(Qt.PenStyle.NoPen)

        p.drawRoundedRect(rect, self._radius, self._radius)
        p.end()


class ChatBrowser(QTextBrowser):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.backing_alpha = 0

    def set_backing(self, alpha):
        alpha = max(0, min(255, int(alpha)))
        if alpha != self.backing_alpha:
            self.backing_alpha = alpha
            self.viewport().update()

    def _paint_backing(self, clip):
        layout = self.document().documentLayout()
        dx = self.horizontalScrollBar().value()
        dy = self.verticalScrollBar().value()
        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(10, 14, 30, max(self.backing_alpha, 85)))
        for frame in self.document().rootFrame().childFrames():
            rect = layout.frameBoundingRect(frame)
            top = rect.top() - dy
            if top + rect.height() < clip.top() - 6:
                continue
            if top > clip.bottom() + 6:
                break
            painter.drawRoundedRect(QRectF(rect.left() - dx - 3, top, rect.width() + 6, rect.height()), 8, 8)
        painter.end()

    def paintEvent(self, event):
        if self.backing_alpha > 0:
            try:
                self._paint_backing(event.rect())
            except Exception:
                pass
        super().paintEvent(event)


class Switch(QCheckBox):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(24)

    def sizeHint(self):
        return QSize(46 + self.fontMetrics().horizontalAdvance(self.text()) + 4, 24)

    def minimumSizeHint(self):
        return self.sizeHint()

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        on = self.isChecked()
        p.setPen(QColor(168, 85, 247, 110) if on else QColor(255, 255, 255, 50))
        p.setBrush(QColor(168, 85, 247, 210) if on else QColor(255, 255, 255, 24))
        p.drawRoundedRect(QRectF(0.5, 4.5, 33, 15), 7.5, 7.5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QRectF(19 if on else 3, 6.5, 11, 11))
        p.setPen(QColor("#e2e8f0"))
        p.setFont(self.font())
        p.drawText(QRectF(44, 0, max(0, self.width() - 44), 24),
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())
        p.end()


class StatItem(QWidget):
    def __init__(self, title, color, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 10, 18, 10)
        lay.setSpacing(2)
        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet(f"color:{C_MUTED}; font-size:8.5pt; font-weight:600; letter-spacing:0.6px;")
        self.value_lbl = QLabel("0")
        self.value_lbl.setStyleSheet(f"color:{color}; font-size:19pt; font-weight:800;")
        lay.addWidget(self.title_lbl)
        lay.addWidget(self.value_lbl)

    def set_title(self, text):
        self.title_lbl.setText(text)

    def set_value(self, value):
        self.value_lbl.setText(fmt_num(value))


# ---------------- Center-Screen Gift Overlay (5 Seconds Fade) ----------------
class GiftOverlay(QWidget):
    """Floating transparent gift alert centered on screen that fades out after 5 seconds."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFixedSize(440, 250)

        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.opacity_effect.setOpacity(0.0)
        self.setGraphicsEffect(self.opacity_effect)

        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity", self)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.finished.connect(self._on_anim_finished)
        self._hiding = False

        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.setInterval(5000)
        self.hide_timer.timeout.connect(self.fade_out)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(6)

        self.badge_lbl = QLabel("✨ NEW GIFT ✨")
        self.badge_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge_lbl.setStyleSheet(
            f"color:{C_AMBER}; font-size:9pt; font-weight:800; letter-spacing:2px; background:transparent;"
        )
        lay.addWidget(self.badge_lbl)

        self.icon_lbl = QLabel("🎁")
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_lbl.setFixedHeight(96)
        self.icon_lbl.setStyleSheet("font-size:54pt; background:transparent;")
        lay.addWidget(self.icon_lbl)

        self.sender_lbl = QLabel("")
        self.sender_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sender_lbl.setStyleSheet(
            "color:#ffffff; font-size:17pt; font-weight:800; background:transparent;"
        )
        lay.addWidget(self.sender_lbl)

        self.gift_lbl = QLabel("")
        self.gift_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.gift_lbl.setStyleSheet(
            f"color:{C_CYAN}; font-size:12pt; font-weight:700; background:transparent;"
        )
        lay.addWidget(self.gift_lbl)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(6, 6, -6, -6)

        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0.0, QColor(18, 22, 42, 232))
        grad.setColorAt(0.5, QColor(28, 20, 54, 236))
        grad.setColorAt(1.0, QColor(14, 18, 36, 232))

        border_grad = QLinearGradient(0, 0, self.width(), self.height())
        border_grad.setColorAt(0.0, QColor(192, 132, 252, 220))
        border_grad.setColorAt(0.5, QColor(56, 189, 248, 200))
        border_grad.setColorAt(1.0, QColor(251, 191, 36, 210))

        p.setBrush(grad)
        p.setPen(QPen(border_grad, 2.0))
        p.drawRoundedRect(rect, 26, 26)
        p.end()

    def trigger_gift(self, sender_name, gift_name, count, qimage=None, parent_widget=None):
        self.sender_lbl.setText(replace_emoji(str(sender_name)))
        count_txt = f" ×{count}" if count > 1 else ""
        self.gift_lbl.setText(f"أرسل {replace_emoji(str(gift_name))}{count_txt}")

        if qimage is not None and not qimage.isNull():
            pix = QPixmap.fromImage(qimage).scaled(
                92, 92, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            self.icon_lbl.setPixmap(pix)
        else:
            self.icon_lbl.setPixmap(QPixmap())
            self.icon_lbl.setText("🎁")

        if parent_widget is not None and parent_widget.isVisible():
            center = parent_widget.geometry().center()
        else:
            screen = QApplication.primaryScreen()
            center = screen.availableGeometry().center() if screen else QPoint(640, 400)
        self.move(center.x() - self.width() // 2, center.y() - self.height() // 2)

        self._hiding = False
        self.anim.stop()
        self.show()
        self.raise_()
        self.anim.setDuration(280)
        self.anim.setStartValue(self.opacity_effect.opacity())
        self.anim.setEndValue(1.0)
        self.anim.start()
        self.hide_timer.start(5000)

    def fade_out(self):
        self._hiding = True
        self.anim.stop()
        self.anim.setDuration(450)
        self.anim.setStartValue(self.opacity_effect.opacity())
        self.anim.setEndValue(0.0)
        self.anim.start()

    def _on_anim_finished(self):
        if self._hiding and self.opacity_effect.opacity() <= 0.02:
            self.hide()


# ---------------- Stream Summary Viewer Chart Widget ----------------
class ViewerChartWidget(QWidget):
    """Smooth purple area/line chart replicating the viewer timeline in the reference image."""
    def __init__(self, history, parent=None):
        super().__init__(parent)
        self.history = history if len(history) >= 2 else [1, 2, 1, 3, 2, 4, 3, 2]
        self.setMinimumHeight(68)
        self.setMaximumHeight(78)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        h = self.height()
        if w < 10 or h < 10:
            return

        vals = self.history
        max_v = max(vals) if max(vals) > 0 else 1
        min_v = min(vals)
        span = max(1, max_v - min_v)

        pad_x = 4
        pad_top = 8
        pad_bot = 6
        usable_w = w - 2 * pad_x
        usable_h = h - pad_top - pad_bot

        points = []
        n = len(vals)
        for i, v in enumerate(vals):
            x = pad_x + (i / max(1, n - 1)) * usable_w
            norm = (v - min_v) / span if max_v != min_v else 0.5
            y = pad_top + usable_h * (1.0 - norm * 0.85)
            points.append(QPointF(x, y))

        path = QPainterPath()
        path.moveTo(points[0])
        for pt in points[1:]:
            path.lineTo(pt)

        area_path = QPainterPath(path)
        area_path.lineTo(QPointF(points[-1].x(), h - pad_bot))
        area_path.lineTo(QPointF(points[0].x(), h - pad_bot))
        area_path.closeSubpath()

        fill_grad = QLinearGradient(0, pad_top, 0, h)
        fill_grad.setColorAt(0.0, QColor(168, 85, 247, 95))
        fill_grad.setColorAt(1.0, QColor(168, 85, 247, 5))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(fill_grad)
        p.drawPath(area_path)

        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#a855f7"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawPath(path)
        p.end()


# ---------------- Stream Summary Dialog (Matching Reference Image + Antigravity CSS) ----------------
class StreamSummaryDialog(QDialog):
    def __init__(self, parent, summary_data):
        super().__init__(parent)
        self.setWindowTitle("ملخص البث")
        self.setModal(True)
        self.setMinimumSize(460, 720)
        self.resize(470, 760)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        self.setStyleSheet(f"""
            QDialog {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #141129, stop:0.35 #0b0d17, stop:1 #080910);
            }}
            QLabel {{ background: transparent; color: #f8fafc; }}
            QFrame#statCard {{
                background: rgba(255, 255, 255, 8);
                border: 1px solid rgba(255, 255, 255, 22);
                border-radius: 16px;
            }}
            QFrame#statCardAccent {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(168, 85, 247, 26), stop:1 rgba(18, 22, 40, 210));
                border: 1px solid rgba(192, 132, 252, 130);
                border-radius: 16px;
            }}
            QFrame#sectionBox {{
                background: rgba(255, 255, 255, 6);
                border: 1px solid rgba(255, 255, 255, 20);
                border-radius: 18px;
            }}
            QFrame#topDonorHero {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(251, 191, 36, 48), stop:1 rgba(120, 90, 20, 22));
                border: 1px solid rgba(251, 191, 36, 110);
                border-radius: 14px;
            }}
            QFrame#subDonorBox {{
                background: rgba(255, 255, 255, 7);
                border: 1px solid rgba(255, 255, 255, 18);
                border-radius: 12px;
            }}
            QLabel#pillBadge {{
                background: rgba(255, 255, 255, 12);
                border: 1px solid rgba(255, 255, 255, 28);
                border-radius: 14px;
                padding: 5px 14px;
                color: #e2e8f0;
                font-size: 9.5pt;
                font-weight: 600;
            }}
            QPushButton#closeSummary {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9333ea, stop:1 #4f46e5);
                border: 1px solid rgba(216, 180, 254, 150);
                border-radius: 14px;
                padding: 11px;
                color: white;
                font-size: 11pt;
                font-weight: 700;
            }}
            QPushButton#closeSummary:hover {{
                background: #a855f7;
            }}
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 18, 18, 16)
        outer.setSpacing(12)

        emblem = QLabel("❖")
        emblem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        emblem.setStyleSheet("font-size:24pt; color:#e2e8f0; font-weight:700;")
        outer.addWidget(emblem)

        title = QLabel("ملخص البث")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:23pt; font-weight:900; color:#ffffff;")
        outer.addWidget(title)

        username = summary_data.get("username") or "brianksa"
        date_str = summary_data.get("date_str", "")
        sub = QLabel(f"tiktok.com/@{username}  •  {date_str}")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet("color:#94a3b8; font-size:9.5pt;")
        outer.addWidget(sub)

        pills_row = QHBoxLayout()
        pills_row.setSpacing(10)
        pills_row.addStretch(1)

        dur_pill = QLabel(f"⏱  مدة البث {summary_data.get('duration', '0:00')}")
        dur_pill.setObjectName("pillBadge")
        pills_row.addWidget(dur_pill)

        msg_pill = QLabel(f"💬  الرسائل {fmt_num(summary_data.get('messages', 0))}")
        msg_pill.setObjectName("pillBadge")
        pills_row.addWidget(msg_pill)

        pills_row.addStretch(1)
        outer.addLayout(pills_row)

        grid = QGridLayout()
        grid.setSpacing(10)

        c_diamonds = self._stat_box(
            "💎  الدايموندز",
            fmt_num(summary_data.get("diamonds", 0)),
            "إجمالي الألماس المكتسب",
            accent=True,
            sub_color="#c084fc"
        )
        c_gifts = self._stat_box(
            "🎁  الهدايا",
            fmt_num(summary_data.get("gifts", 0)),
            f"{fmt_num(summary_data.get('likes', 0))} إعجاب ❤️",
            accent=False,
            sub_color="#f472b6"
        )
        c_followers = self._stat_box(
            "＋  متابعين جدد",
            f"+{fmt_num(summary_data.get('followers', 0))}",
            "خلال هذه الجلسة",
            accent=False,
            sub_color="#34d399"
        )
        c_peak = self._stat_box(
            "👁  أعلى مشاهدين",
            fmt_num(summary_data.get("peak_viewers", 0)),
            f"الساعة {summary_data.get('peak_time', '--:--')}",
            accent=False,
            sub_color="#94a3b8"
        )

        grid.addWidget(c_diamonds, 0, 0)
        grid.addWidget(c_gifts, 0, 1)
        grid.addWidget(c_followers, 1, 0)
        grid.addWidget(c_peak, 1, 1)
        outer.addLayout(grid)

        donors_box = QFrame()
        donors_box.setObjectName("sectionBox")
        d_lay = QVBoxLayout(donors_box)
        d_lay.setContentsMargins(14, 12, 14, 12)
        d_lay.setSpacing(8)

        d_hdr = QLabel("👑  أكبر الداعمين")
        d_hdr.setStyleSheet("font-size:11pt; font-weight:800; color:#f8fafc;")
        d_lay.addWidget(d_hdr)

        top_donors = summary_data.get("top_donors", [])
        if top_donors:
            name1, (dia1, _) = top_donors[0]
            hero = QFrame()
            hero.setObjectName("topDonorHero")
            h_lay = QHBoxLayout(hero)
            h_lay.setContentsMargins(14, 10, 14, 10)

            avatar = QLabel("👑")
            avatar.setFixedSize(46, 46)
            avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
            avatar.setStyleSheet(
                "background:rgba(251,191,36,45); border:2px solid #fbbf24; border-radius:23px; font-size:18pt;"
            )
            h_lay.addWidget(avatar)

            info_v = QVBoxLayout()
            info_v.setSpacing(2)
            n1_lbl = QLabel(replace_emoji(str(name1)))
            n1_lbl.setStyleSheet("font-size:13pt; font-weight:800; color:#ffffff;")
            d1_lbl = QLabel(f"💎 {fmt_num(dia1)} دايموند")
            d1_lbl.setStyleSheet("font-size:9.5pt; font-weight:700; color:#fde68a;")
            info_v.addWidget(n1_lbl)
            info_v.addWidget(d1_lbl)
            h_lay.addLayout(info_v, 1)
            d_lay.addWidget(hero)

            if len(top_donors) > 1:
                sub_row = QHBoxLayout()
                sub_row.setSpacing(8)
                for rank_idx, (d_name, (d_dia, _)) in enumerate(top_donors[1:3], start=2):
                    sb = QFrame()
                    sb.setObjectName("subDonorBox")
                    s_lay = QHBoxLayout(sb)
                    s_lay.setContentsMargins(10, 7, 10, 7)
                    rk = QLabel(str(rank_idx))
                    rk.setFixedSize(22, 22)
                    rk.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    rk.setStyleSheet("background:rgba(255,255,255,22); border-radius:11px; font-weight:800; font-size:8.5pt;")
                    nm = QLabel(replace_emoji(str(d_name)))
                    nm.setStyleSheet("font-weight:700; font-size:9.5pt;")
                    dm = QLabel(f"{fmt_num(d_dia)} 💎")
                    dm.setStyleSheet(f"color:{C_CYAN}; font-weight:700; font-size:9pt;")
                    s_lay.addWidget(rk)
                    s_lay.addWidget(nm, 1)
                    s_lay.addWidget(dm)
                    sub_row.addWidget(sb)
                d_lay.addLayout(sub_row)
        else:
            empty_d = QLabel("لم يتم تسجيل هدايا في هذا البث")
            empty_d.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_d.setStyleSheet("color:#64748b; font-size:9.5pt; padding:8px;")
            d_lay.addWidget(empty_d)

        outer.addWidget(donors_box)

        chatters_box = QFrame()
        chatters_box.setObjectName("sectionBox")
        c_lay = QVBoxLayout(chatters_box)
        c_lay.setContentsMargins(14, 12, 14, 12)
        c_lay.setSpacing(7)

        c_hdr = QLabel("💬  أكثر المتفاعلين بالشات")
        c_hdr.setStyleSheet("font-size:11pt; font-weight:800; color:#f8fafc;")
        c_lay.addWidget(c_hdr)

        top_chatters = summary_data.get("top_chatters", [])
        if top_chatters:
            max_msgs = top_chatters[0][1] or 1
            for idx, (ch_name, ch_count) in enumerate(top_chatters[:5], start=1):
                row = QHBoxLayout()
                row.setSpacing(8)
                r_lbl = QLabel(str(idx))
                r_lbl.setFixedWidth(18)
                r_lbl.setStyleSheet("color:#64748b; font-weight:700; font-size:9pt;")
                n_lbl = QLabel(replace_emoji(str(ch_name)))
                n_lbl.setFixedWidth(125)
                n_lbl.setStyleSheet("color:#f1f5f9; font-weight:700; font-size:9.5pt;")

                bar_bg = QFrame()
                bar_bg.setFixedHeight(8)
                bar_bg.setStyleSheet("background:rgba(255,255,255,14); border-radius:4px;")
                bar_lay = QHBoxLayout(bar_bg)
                bar_lay.setContentsMargins(0, 0, 0, 0)
                ratio = max(0.08, ch_count / max_msgs)
                bar_fill = QFrame()
                bar_fill.setFixedHeight(8)
                bar_fill.setStyleSheet(
                    "background:qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #a855f7, stop:1 #6366f1); border-radius:4px;"
                )
                bar_lay.addWidget(bar_fill, int(ratio * 100))
                if ratio < 1.0:
                    bar_lay.addStretch(max(1, int((1.0 - ratio) * 100)))

                cnt_lbl = QLabel(f"{fmt_num(ch_count)} رسالة")
                cnt_lbl.setFixedWidth(68)
                cnt_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                cnt_lbl.setStyleSheet("color:#94a3b8; font-size:8.5pt; font-weight:600;")

                row.addWidget(r_lbl)
                row.addWidget(n_lbl)
                row.addWidget(bar_bg, 1)
                row.addWidget(cnt_lbl)
                c_lay.addLayout(row)
        else:
            empty_c = QLabel("لا توجد رسائل مسجلة بعد")
            empty_c.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_c.setStyleSheet("color:#64748b; font-size:9.5pt; padding:6px;")
            c_lay.addWidget(empty_c)

        outer.addWidget(chatters_box)

        chart_box = QFrame()
        chart_box.setObjectName("sectionBox")
        ch_lay = QVBoxLayout(chart_box)
        ch_lay.setContentsMargins(14, 10, 14, 10)
        ch_lay.setSpacing(4)

        ch_top = QHBoxLayout()
        ch_title = QLabel("📈  المشاهدين خلال البث")
        ch_title.setStyleSheet("font-size:10.5pt; font-weight:800;")
        ch_peak = QLabel(f"ذروة {fmt_num(summary_data.get('peak_viewers', 0))} • الساعة {summary_data.get('peak_time', '--:--')}")
        ch_peak.setStyleSheet("color:#94a3b8; font-size:8.5pt;")
        ch_top.addWidget(ch_title)
        ch_top.addStretch(1)
        ch_top.addWidget(ch_peak)
        ch_lay.addLayout(ch_top)

        chart_widget = ViewerChartWidget(summary_data.get("viewer_history", []))
        ch_lay.addWidget(chart_widget)
        outer.addWidget(chart_box)

        close_btn = QPushButton("إغلاق الملخص")
        close_btn.setObjectName("closeSummary")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        outer.addWidget(close_btn)

    def _stat_box(self, title, big_val, sub_txt, accent=False, sub_color="#94a3b8"):
        box = QFrame()
        box.setObjectName("statCardAccent" if accent else "statCard")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(3)

        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("color:#cbd5e1; font-size:9.5pt; font-weight:700;")
        v_lbl = QLabel(str(big_val))
        v_lbl.setStyleSheet("color:#ffffff; font-size:21pt; font-weight:900;")
        s_lbl = QLabel(sub_txt)
        s_lbl.setStyleSheet(f"color:{sub_color}; font-size:8.5pt; font-weight:600;")

        lay.addWidget(t_lbl)
        lay.addWidget(v_lbl)
        lay.addWidget(s_lbl)
        return box


class AboutDialog(QDialog):
    def __init__(self, parent, t):
        super().__init__(parent)
        self.setWindowTitle(t("about_window"))
        self.setModal(True)
        self.setMinimumWidth(440)
        self.setStyleSheet(f"""
            QDialog {{ background: #0e1222; }}
            QLabel {{ color: {C_TEXT}; background: transparent; }}
            QPushButton {{ background: rgba(255,255,255,16); border: 1px solid rgba(255,255,255,40);
                border-radius: 12px; padding: 11px 14px; color: #f4f2ff; font-weight: 600; }}
            QPushButton:hover {{ background: rgba(255,255,255,35); }}
            QPushButton#profile {{ background: rgba(168,85,247,55); border-color: rgba(192,132,252,130); }}
            QPushButton#profile:hover {{ background: rgba(168,85,247,100); }}
            QPushButton#support {{ background: rgba(251,191,36,45); border-color: rgba(251,191,36,150); color: #fff3c4; }}
            QPushButton#support:hover {{ background: rgba(251,191,36,90); }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 26, 28, 22)
        layout.setSpacing(13)

        badge = QLabel(t("about_badge"))
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(f"color:{ACCENT_SOFT}; font-size:9pt; font-weight:700; letter-spacing:2px;")
        layout.addWidget(badge)

        title = QLabel(t("about_title"))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:22pt; font-weight:700; color:#ffffff;")
        layout.addWidget(title)

        dev = QLabel(DEVELOPER_NAME)
        dev.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dev.setStyleSheet(f"font-size:15pt; font-weight:700; color:{ACCENT_SOFT};")
        layout.addWidget(dev)

        story = QLabel(t("about_story"))
        story.setWordWrap(True)
        story.setAlignment(Qt.AlignmentFlag.AlignCenter)
        story.setStyleSheet("font-size:11pt; color:#cbd5e1;")
        layout.addWidget(story)

        tiktok = QPushButton("♪   TikTok  ·  @brianksa")
        tiktok.setObjectName("profile")
        tiktok.setCursor(Qt.CursorShape.PointingHandCursor)
        tiktok.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(TIKTOK_URL)))
        layout.addWidget(tiktok)

        x_button = QPushButton("𝕏   X  ·  @yyppv")
        x_button.setObjectName("profile")
        x_button.setCursor(Qt.CursorShape.PointingHandCursor)
        x_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(X_URL)))
        layout.addWidget(x_button)

        support = QPushButton("♥   " + t("about_support") + "  ·  creators.sa/bri7")
        support.setObjectName("support")
        support.setCursor(Qt.CursorShape.PointingHandCursor)
        support.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(SUPPORT_URL)))
        layout.addWidget(support)

        close_btn = QPushButton(t("about_close"))
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)


class TikTokChat(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings(os.path.join(user_data_dir(), "tiktok_live_chat.ini"), QSettings.Format.IniFormat)
        self._load_settings()
        self.stream_mode = False

        self.setWindowTitle(APP_NAME)
        self.resize(1280, 820)
        self.setMinimumSize(900, 600)
        flags = (Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint
                 | Qt.WindowType.WindowMinMaxButtonsHint | Qt.WindowType.WindowCloseButtonHint
                 | Qt.WindowType.WindowSystemMenuHint)
        if self.always_on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMouseTracking(True)
        self._cur_edges = None
        self._manual_max = False
        self._normal_geo = None
        self._pending_move = None

        icon_path = resource_path("chat.png")
        if os.path.isfile(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.worker = None
        self.client = None
        self.loop = None
        self.state = "idle"
        self.failed = False
        self.closing = False
        self.session_connected = False
        self.last_error = ""
        self.stop_event = threading.Event()
        self._img_sent = set()
        self._img_fail = set()
        self._img_pending = set()
        self._comment_queue = queue.SimpleQueue()

        self.gift_overlay = GiftOverlay()

        self.bridge = Bridge()
        self.bridge.message.connect(self.add_message)
        self.bridge.chat.connect(self.add_chat)
        self.bridge.interaction.connect(self.add_interaction)
        self.bridge.gift.connect(self.add_gift)
        self.bridge.giftimage.connect(self.register_gift_image)
        self.bridge.joined.connect(self.on_user_joined)
        self.bridge.session_ended.connect(self.show_stream_summary)
        self.bridge.status.connect(self.set_status)
        self.bridge.state.connect(self.set_state)
        self.bridge.error.connect(self.show_error)
        self.bridge.viewers.connect(self.update_viewers)
        self.bridge.likes.connect(self.add_likes)
        self.bridge.diamonds.connect(self.add_diamonds)
        self.bridge.followers.connect(self.add_followers)

        self.show_timestamps = self._sv("timestamps", True, bool)
        self.show_events = self._sv("show_events", True, bool)
        self.auto_scroll = self._sv("auto_scroll", True, bool)
        self.settings_open = False
        self.drag_pos = None

        self.stream_start_time = None
        self.peak_viewers = 0
        self.peak_time_str = fmt_time_ar(datetime.datetime.now())
        self.viewer_history = []
        self.chatter_counts = {}

        self.total_viewers = 0
        self.total_likes = 0
        self.total_diamonds = 0
        self.total_followers = 0
        self.chat_count = 0
        self.gift_count = 0
        self.donors = {}
        self.gift_img_keys = {}
        self.gift_images = {}
        self.chat_rows = []
        self.gift_rows = []
        self.gift_entries = []
        self.interaction_rows = []
        self.log_chat = []
        self.log_gift = []
        self.log_interactions = []
        self.interaction_count = 0
        self.status_code = "disconnected"
        self.status_color = C_AMBER

        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(600)
        self._save_timer.timeout.connect(self.save_settings)
        self._look_timer = QTimer(self)
        self._look_timer.setSingleShot(True)
        self._look_timer.setInterval(16)
        self._look_timer.timeout.connect(self._update_backdrop)
        self._font_timer = QTimer(self)
        self._font_timer.setSingleShot(True)
        self._font_timer.setInterval(40)
        self._font_timer.timeout.connect(self._apply_font)
        self._comment_timer = QTimer(self)
        self._comment_timer.setInterval(35)
        self._comment_timer.timeout.connect(self._drain_comment_queue)

        self.setup_ui()
        for w in self.findChildren(QWidget):
            w.setMouseTracking(True)
        self.panel.setMouseTracking(True)
        QApplication.instance().installEventFilter(self)
        self._apply_static_style()
        self._restore_layout()
        self.retranslate()
        self._apply_font()
        self._apply_mode()
        self.set_state("idle")
        self._comment_timer.start()

        if IMPORT_ERROR:
            self.connect_btn.setEnabled(False)
            self.add_message("SYSTEM", self.t("m_import"), C_RED, "error")
            print("[TikTokLive import error]\n" + IMPORT_ERROR, flush=True)

    # ---------------- i18n ----------------
    def t(self, key, **kw):
        text = TR.get(self.lang, TR["en"]).get(key)
        if text is None:
            text = TR["en"].get(key, key)
        return text.format(**kw) if kw else text

    # ---------------- Settings persistence ----------------
    def _sv(self, key, default, typ):
        try:
            return self.settings.value(key, default, type=typ)
        except Exception:
            return default

    def _load_settings(self):
        self.lang = self._sv("language", "en", str)
        if self.lang not in TR:
            self.lang = "en"
        self.saved_username = normalize_username(self._sv("username", "", str))
        self.font_size = max(9, min(30, self._sv("font_size", 13, int)))
        self.opacity_value = max(0, min(100, self._sv("win_opacity", 92, int)))
        self.bg_value = max(0, min(100, self._sv("overlay_bg", 15, int)))
        self.transparent_mode = self._sv("transparent", False, bool)
        self.text_shadow = self._sv("text_shadow", True, bool)
        self.always_on_top = self._sv("always_on_top", True, bool)
        self.auto_reconnect = self._sv("auto_reconnect", True, bool)
        self.wait_for_live = self._sv("wait_for_live", True, bool)
        self.show_top = self._sv("show_top", True, bool)
        self.msg_backing = self._sv("msg_backing", True, bool)

    def save_settings(self):
        try:
            s = self.settings
            s.setValue("language", self.lang)
            s.setValue("username", normalize_username(self.username.text()))
            s.setValue("font_size", self.font_size)
            s.setValue("win_opacity", self.opacity_value)
            s.setValue("overlay_bg", self.bg_value)
            s.setValue("transparent", self.transparent_mode)
            s.setValue("text_shadow", self.text_shadow)
            s.setValue("always_on_top", self.top_check.isChecked())
            s.setValue("timestamps", self.show_timestamps)
            s.setValue("show_events", self.show_events)
            s.setValue("auto_scroll", self.auto_scroll)
            s.setValue("auto_reconnect", self.auto_reconnect)
            s.setValue("wait_live", self.wait_for_live)
            s.setValue("show_top", self.show_top)
            s.setValue("msg_backing", self.msg_backing)
            if not self.stream_mode and not self._manual_max and not self.isMaximized():
                s.setValue("geometry", self.saveGeometry())
            s.setValue("splitter_main", self.splitter.saveState())
            s.setValue("splitter_right", self.right_split.saveState())
            s.sync()
        except Exception:
            pass

    def schedule_save(self):
        if hasattr(self, "_save_timer"):
            self._save_timer.start()

    def _restore_layout(self):
        try:
            geo = self.settings.value("geometry")
            if geo is not None:
                self.restoreGeometry(geo)
            st = self.settings.value("splitter_main")
            if st is not None:
                self.splitter.restoreState(st)
            st = self.settings.value("splitter_right")
            if st is not None:
                self.right_split.restoreState(st)
        except Exception:
            pass

    # ---------------- UI ----------------
    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.root_layout = root

        self.panel = Backdrop(self)
        root.addWidget(self.panel)

        layout = QVBoxLayout(self.panel)
        layout.setContentsMargins(20, 15, 20, 18)
        layout.setSpacing(12)
        self.content_layout = layout
        self.pane_chrome = []
        self.cards = []

        # ---- Stream Mode floating controls ----
        self.stream_controls = QFrame(self.panel)
        self.stream_controls.setObjectName("streamControls")
        self.stream_controls.setStyleSheet(f"""
            QFrame#streamControls {{ background: rgba(14,18,34,225); border: 1px solid rgba(168,85,247,90); border-radius: 14px; }}
            QFrame#streamControls QLabel {{ color: #e2e8f0; background: transparent; font-size: 9pt; font-weight: 600; }}
            QFrame#streamControls QPushButton {{ background: rgba(255,255,255,18); border: 1px solid rgba(255,255,255,45);
                border-radius: 10px; padding: 5px 12px; color: #f8fafc; font-weight: 600; }}
            QFrame#streamControls QPushButton:hover {{ background: rgba(168,85,247,70); }}
            QFrame#streamControls QSlider::groove:horizontal {{ height: 4px; background: rgba(255,255,255,40); border-radius: 2px; }}
            QFrame#streamControls QSlider::sub-page:horizontal {{ background: {ACCENT}; border-radius: 2px; }}
            QFrame#streamControls QSlider::handle:horizontal {{ background: white; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }}
        """)
        sc_lay = QHBoxLayout(self.stream_controls)
        sc_lay.setContentsMargins(14, 7, 14, 7)
        sc_lay.setSpacing(9)
        self.sc_lbl_text = QLabel()
        sc_lay.addWidget(self.sc_lbl_text)
        self.sc_font_slider = self._make_slider(9, 30, self.font_size, 90)
        self.sc_font_slider.valueChanged.connect(self.change_font)
        sc_lay.addWidget(self.sc_font_slider)
        self.sc_font_label = QLabel(str(self.font_size))
        self.sc_font_label.setFixedWidth(20)
        sc_lay.addWidget(self.sc_font_label)
        self.sc_lbl_opacity = QLabel()
        sc_lay.addWidget(self.sc_lbl_opacity)
        self.sc_opacity_slider = self._make_slider(0, 100, self._active_opacity(), 150)
        self.sc_opacity_slider.valueChanged.connect(self.change_opacity)
        sc_lay.addWidget(self.sc_opacity_slider)
        self.sc_opacity_label = QLabel(f"{self._active_opacity()}%")
        self.sc_opacity_label.setFixedWidth(38)
        sc_lay.addWidget(self.sc_opacity_label)
        self.sc_transparent_check = Switch()
        self.sc_transparent_check.setChecked(self.transparent_mode)
        self.sc_transparent_check.toggled.connect(self.set_transparent)
        sc_lay.addWidget(self.sc_transparent_check)
        sc_lay.addStretch(1)
        self.sc_collapse_btn = QPushButton()
        self.sc_collapse_btn.clicked.connect(self.collapse_stream_controls)
        sc_lay.addWidget(self.sc_collapse_btn)
        self.sc_exit_btn = QPushButton()
        self.sc_exit_btn.clicked.connect(self.toggle_stream_mode)
        sc_lay.addWidget(self.sc_exit_btn)
        self.stream_controls.hide()

        self.show_controls_btn = QPushButton("⚙", self.panel)
        self.show_controls_btn.setFixedSize(38, 38)
        self.show_controls_btn.setStyleSheet("""
            QPushButton { background: rgba(14,18,34,225); border: 1px solid rgba(168,85,247,90);
                border-radius: 19px; color: white; font-size: 15pt; }
            QPushButton:hover { background: rgba(168,85,247,120); }
        """)
        self.show_controls_btn.clicked.connect(self.expand_stream_controls)
        self.show_controls_btn.hide()

        # ---- Header ----
        self.header_widget = QWidget()
        header = QHBoxLayout(self.header_widget)
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(12)

        self.logo = QLabel()
        self.logo.setFixedSize(50, 50)
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_path = resource_path("chat.png")
        logo_pixmap = QPixmap(icon_path) if os.path.isfile(icon_path) else QPixmap()
        if not logo_pixmap.isNull():
            self.logo.setPixmap(logo_pixmap.scaled(
                48, 48,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
            self.logo.setStyleSheet("background:transparent; border:0;")
        else:
            self.logo.setText("❖")
            self.logo.setStyleSheet(
                "color:white; font-size:19pt; font-weight:900; border-radius:15px; "
                "background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #a855f7,stop:1 #4f46e5); "
                "border:1px solid rgba(216,180,254,210);"
            )
        header.addWidget(self.logo)

        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        self.title_label = QLabel()
        self.title_label.setObjectName("title")
        self.title_label.setFont(QFont("Segoe UI", 17, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color:#ffffff;")
        title_box.addWidget(self.title_label)
        self.subtitle_label = QLabel()
        self.subtitle_label.setStyleSheet(f"color:{ACCENT_SOFT}; font-size:8.5pt; font-weight:600; letter-spacing:0.5px;")
        title_box.addWidget(self.subtitle_label)
        header.addLayout(title_box)
        header.addStretch(1)

        self.status_label = QLabel()
        header.addWidget(self.status_label)

        self.summary_btn = QPushButton()
        self.summary_btn.setObjectName("accent")
        self.summary_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.summary_btn.clicked.connect(self.show_stream_summary)
        header.addWidget(self.summary_btn)

        self.lang_btn = QPushButton()
        self.lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lang_btn.clicked.connect(self.toggle_language)
        header.addWidget(self.lang_btn)

        self.settings_btn = QPushButton()
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.clicked.connect(self.toggle_settings)
        header.addWidget(self.settings_btn)

        self.about_btn = QPushButton()
        self.about_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.about_btn.clicked.connect(self.show_about)
        header.addWidget(self.about_btn)

        header.addSpacing(6)

        try:
            fams = set(QFontDatabase.families())
        except Exception:
            fams = set()
        icon_family = next((f for f in ("Segoe Fluent Icons", "Segoe MDL2 Assets") if f in fams), None)
        if icon_family:
            self._glyphs = ("\uE921", "\uE922", "\uE923", "\uE8BB")
        else:
            self._glyphs = ("—", "☐", "❐", "✕")

        def caption_button(glyph, object_name, slot):
            b = QPushButton(glyph)
            b.setObjectName(object_name)
            b.setFixedSize(44, 34)
            b.setCursor(Qt.CursorShape.ArrowCursor)
            f = QFont(icon_family) if icon_family else QFont()
            f.setPixelSize(10 if icon_family else 14)
            b.setFont(f)
            b.clicked.connect(slot)
            return b

        self.min_btn = caption_button(self._glyphs[0], "winbtn", self.showMinimized)
        self.max_btn = caption_button(self._glyphs[1], "winbtn", self.toggle_maximize)
        self.close_btn = caption_button(self._glyphs[3], "winclose", self.close)
        for b in (self.min_btn, self.max_btn, self.close_btn):
            header.addWidget(b)
        layout.addWidget(self.header_widget)

        # ---- Connection row ----
        self.conn_row_widget = QWidget()
        conn_row = QHBoxLayout(self.conn_row_widget)
        conn_row.setContentsMargins(0, 0, 0, 0)
        conn_row.setSpacing(10)

        self.input_wrap = QFrame()
        self.input_wrap.setObjectName("inputWrap")
        iw = QHBoxLayout(self.input_wrap)
        iw.setContentsMargins(16, 0, 10, 0)
        iw.setSpacing(8)
        at = QLabel("@")
        at.setStyleSheet(f"color:{ACCENT_SOFT}; font-size:13pt; font-weight:700; background:transparent;")
        iw.addWidget(at)
        self.username = QLineEdit()
        self.username.setObjectName("userInput")
        self.username.setText(self.saved_username)
        self.username.setMinimumHeight(48)
        self.username.returnPressed.connect(self.on_connect_clicked)
        self.username.textChanged.connect(lambda _t: self.schedule_save())
        iw.addWidget(self.username, 1)
        conn_row.addWidget(self.input_wrap, 1)

        self.connect_btn = QPushButton()
        self.connect_btn.setObjectName("primary")
        self.connect_btn.setProperty("mode", "connect")
        self.connect_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.connect_btn.setMinimumHeight(48)
        self.connect_btn.setMinimumWidth(160)
        self.connect_btn.clicked.connect(self.on_connect_clicked)
        conn_row.addWidget(self.connect_btn)
        self.version_label = QLabel("TikTokLiveChat v2.0")
        self.version_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.version_label.setMinimumWidth(135)
        self.version_label.setStyleSheet(f"color:{C_DIM}; font-size:9pt; font-weight:600; background:transparent;")
        conn_row.addWidget(self.version_label)
        layout.addWidget(self.conn_row_widget)

        # ---- Stats strip ----
        self.counters_widget = Card(fill=18, edge=42, accent_border=True)
        self.cards.append(self.counters_widget)
        counters_row = QHBoxLayout(self.counters_widget)
        counters_row.setContentsMargins(8, 2, 8, 2)
        counters_row.setSpacing(0)
        self.viewers_card = StatItem("", C_CYAN)
        self.likes_card = StatItem("", C_PINK)
        self.diamonds_card = StatItem("", C_AMBER)
        self.followers_card = StatItem("", C_MINT)
        items = (self.viewers_card, self.likes_card, self.diamonds_card, self.followers_card)
        self.followers_card.show()
        for i, item in enumerate(items):
            counters_row.addWidget(item, 1)
            if i != len(items) - 1:
                div = QFrame()
                div.setFixedWidth(1)
                div.setStyleSheet("background: rgba(255,255,255,26); border:0; margin:12px 0;")
                counters_row.addWidget(div)
        layout.addWidget(self.counters_widget)

        # ---- Chat | Gifts + Top supporters ----
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(12)

        # chat pane + JOIN FOOTER BAR
        chats_card, chats_lay = self._make_pane()
        chats_header_w = QWidget()
        chats_header = QHBoxLayout(chats_header_w)
        chats_header.setContentsMargins(0, 0, 6, 0)
        chats_header.setSpacing(9)
        self.chats_title = QLabel()
        chats_header.addWidget(self.chats_title)
        self.chat_chip = QLabel("0")
        self.chat_chip.setObjectName("chip")
        chats_header.addWidget(self.chat_chip)
        chats_header.addStretch(1)
        self.auto_scroll_chat = Switch()
        self.auto_scroll_chat.setChecked(self.auto_scroll)
        self.auto_scroll_chat.toggled.connect(self.set_auto_scroll)
        chats_header.addWidget(self.auto_scroll_chat)
        chats_lay.addWidget(chats_header_w)
        sep = self._make_sep()
        chats_lay.addWidget(sep)
        self.pane_chrome += [chats_header_w, sep]
        self.chat = ChatBrowser()
        self._configure_text_browser(self.chat)
        chats_lay.addWidget(self.chat, 1)

        # ---- Viewer Join Footer Bar directly under Live Chat ----
        self.join_bar = QFrame()
        self.join_bar.setObjectName("joinBar")
        self.join_bar.setFixedHeight(36)
        jb_lay = QHBoxLayout(self.join_bar)
        jb_lay.setContentsMargins(14, 0, 14, 0)
        jb_lay.setSpacing(8)
        join_dot = QLabel("✦")
        join_dot.setStyleSheet(f"color:{C_CYAN}; font-size:10pt; font-weight:800;")
        self.join_label = QLabel()
        self.join_label.setStyleSheet(f"color:{C_CYAN}; font-size:10pt; font-weight:700; letter-spacing:0.3px;")
        jb_lay.addWidget(join_dot)
        jb_lay.addWidget(self.join_label, 1)
        chats_lay.addWidget(self.join_bar)

        # gifts pane
        gifts_card, gifts_lay = self._make_pane()
        gifts_header_w = QWidget()
        gifts_header = QHBoxLayout(gifts_header_w)
        gifts_header.setContentsMargins(0, 0, 6, 0)
        gifts_header.setSpacing(9)
        self.gifts_title = QLabel()
        gifts_header.addWidget(self.gifts_title)
        self.gift_chip = QLabel("0")
        self.gift_chip.setObjectName("chip")
        gifts_header.addWidget(self.gift_chip)
        gifts_header.addStretch(1)
        self.auto_scroll_gift = Switch()
        self.auto_scroll_gift.setChecked(self.auto_scroll)
        self.auto_scroll_gift.toggled.connect(self.set_auto_scroll)
        self.auto_scroll_gift.hide()
        self.gifts_clear_btn = QPushButton("♧  Clear")
        self.gifts_clear_btn.setObjectName("subtleAction")
        self.gifts_clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gifts_clear_btn.clicked.connect(self.clear_all)
        gifts_header.addWidget(self.gifts_clear_btn)
        gifts_lay.addWidget(gifts_header_w)
        sep = self._make_sep()
        gifts_lay.addWidget(sep)
        self.pane_chrome += [gifts_header_w, sep]
        self.gift = ChatBrowser()
        self._configure_text_browser(self.gift)
        gifts_lay.addWidget(self.gift, 1)

        # Interactions pane
        self.interactions_card, interactions_lay = self._make_pane()
        interactions_header_w = QWidget()
        interactions_header = QHBoxLayout(interactions_header_w)
        interactions_header.setContentsMargins(0, 0, 6, 0)
        interactions_header.setSpacing(9)
        self.interactions_title = QLabel()
        interactions_header.addWidget(self.interactions_title)
        self.interaction_chip = QLabel("0")
        self.interaction_chip.setObjectName("chip")
        interactions_header.addWidget(self.interaction_chip)
        interactions_header.addStretch(1)
        self.auto_scroll_interactions = Switch()
        self.auto_scroll_interactions.setChecked(self.auto_scroll)
        self.auto_scroll_interactions.toggled.connect(self.set_auto_scroll)
        interactions_header.addWidget(self.auto_scroll_interactions)
        interactions_lay.addWidget(interactions_header_w)
        interactions_sep = self._make_sep()
        interactions_lay.addWidget(interactions_sep)
        self.pane_chrome += [interactions_header_w, interactions_sep]
        self.interactions = ChatBrowser()
        self._configure_text_browser(self.interactions)
        interactions_lay.addWidget(self.interactions, 1)

        # top supporters pane
        self.top_card, top_lay = self._make_pane()
        top_header_w = QWidget()
        top_header = QHBoxLayout(top_header_w)
        top_header.setContentsMargins(0, 0, 6, 0)
        self.top_title = QLabel()
        top_header.addWidget(self.top_title)
        top_header.addStretch(1)
        top_lay.addWidget(top_header_w)
        sep = self._make_sep()
        top_lay.addWidget(sep)
        self.pane_chrome += [top_header_w, sep]
        self.top_view = ChatBrowser()
        self._configure_text_browser(self.top_view)
        top_lay.addWidget(self.top_view, 1)
        self.top_card.setVisible(self.show_top)

        for lbl in (self.chats_title, self.gifts_title, self.interactions_title, self.top_title):
            lbl.setStyleSheet("color:#ffffff; font-size:11pt; font-weight:700;")

        self.right_split = QSplitter(Qt.Orientation.Vertical)
        self.right_split.setChildrenCollapsible(False)
        self.right_split.setHandleWidth(12)
        self.right_split.addWidget(gifts_card)
        self.right_split.addWidget(self.interactions_card)
        self.right_split.addWidget(self.top_card)
        self.right_split.setSizes([250, 210, 170])

        self.splitter.addWidget(chats_card)
        self.splitter.addWidget(self.right_split)
        self.splitter.setSizes([730, 300])
        layout.addWidget(self.splitter, 1)

        # ---- Collapsible settings ----
        self.settings_widget = Card(fill=18, edge=40)
        sv = QVBoxLayout(self.settings_widget)
        sv.setContentsMargins(18, 12, 18, 12)
        sv.setSpacing(10)

        row_f = QHBoxLayout()
        row_f.setSpacing(10)
        self.lbl_text_size = QLabel()
        row_f.addWidget(self.lbl_text_size)
        self.font_slider = self._make_slider(9, 30, self.font_size)
        self.font_slider.valueChanged.connect(self.change_font)
        row_f.addWidget(self.font_slider, 1)
        self.font_label = QLabel(str(self.font_size))
        self.font_label.setFixedWidth(26)
        row_f.addWidget(self.font_label)
        row_f.addSpacing(22)
        self.lbl_opacity = QLabel()
        row_f.addWidget(self.lbl_opacity)
        self.opacity_slider = self._make_slider(0, 100, self._active_opacity())
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        row_f.addWidget(self.opacity_slider, 1)
        self.opacity_label = QLabel(f"{self._active_opacity()}%")
        self.opacity_label.setFixedWidth(40)
        row_f.addWidget(self.opacity_label)
        sv.addLayout(row_f)

        row_s = QHBoxLayout()
        row_s.setSpacing(14)
        self.transparent_check = Switch()
        self.transparent_check.setChecked(self.transparent_mode)
        self.transparent_check.toggled.connect(self.set_transparent)
        self.shadow_check = Switch()
        self.shadow_check.setChecked(self.text_shadow)
        self.shadow_check.toggled.connect(self.set_text_shadow)
        self.reconnect_check = Switch()
        self.reconnect_check.setChecked(self.auto_reconnect)
        self.reconnect_check.toggled.connect(self.set_auto_reconnect)
        self.waitlive_check = Switch()
        self.waitlive_check.setChecked(self.wait_for_live)
        self.waitlive_check.toggled.connect(self.set_wait_live)
        self.topview_check = Switch()
        self.topview_check.setChecked(self.show_top)
        self.topview_check.toggled.connect(self.set_show_top)
        self.backing_check = Switch()
        self.backing_check.setChecked(self.msg_backing)
        self.backing_check.toggled.connect(self.set_msg_backing)
        row_s2 = QHBoxLayout()
        row_s2.setSpacing(14)
        for sw in (self.transparent_check, self.shadow_check, self.backing_check):
            row_s.addWidget(sw)
        for sw in (self.reconnect_check, self.waitlive_check, self.topview_check):
            row_s2.addWidget(sw)
        row_s.addStretch(1)
        row_s2.addStretch(1)
        sv.addLayout(row_s)
        sv.addLayout(row_s2)
        self.hint_lbl = QLabel()
        self.hint_lbl.setWordWrap(True)
        self.hint_lbl.setStyleSheet(f"color:{C_DIM}; font-size:8.5pt;")
        sv.addWidget(self.hint_lbl)

        row_a = QHBoxLayout()
        row_a.setSpacing(8)
        self.clear_btn = QPushButton()
        self.clear_btn.clicked.connect(self.clear_all)
        self.copy_all_btn = QPushButton()
        self.copy_all_btn.clicked.connect(self.copy_all)
        self.save_btn = QPushButton()
        self.save_btn.clicked.connect(self.save_log)
        for b in (self.clear_btn, self.copy_all_btn, self.save_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            row_a.addWidget(b)
        row_a.addStretch(1)
        self.top_check = Switch()
        self.top_check.setChecked(self.always_on_top)
        self.top_check.toggled.connect(self.toggle_top)
        self.ts_check = Switch()
        self.ts_check.setChecked(self.show_timestamps)
        self.ts_check.toggled.connect(self.toggle_timestamps)
        self.ev_check = Switch()
        self.ev_check.setChecked(self.show_events)
        self.ev_check.toggled.connect(self.toggle_events)
        row_a.addWidget(self.top_check)
        row_a.addSpacing(10)
        row_a.addWidget(self.ts_check)
        row_a.addSpacing(10)
        row_a.addWidget(self.ev_check)
        sv.addLayout(row_a)
        self.settings_widget.hide()
        layout.addWidget(self.settings_widget)

    @staticmethod
    def _make_slider(lo, hi, value, width=None):
        s = QSlider(Qt.Orientation.Horizontal)
        s.setRange(lo, hi)
        s.setValue(value)
        s.setSingleStep(1)
        s.setPageStep(5)
        s.setTracking(True)
        s.setCursor(Qt.CursorShape.PointingHandCursor)
        if width:
            s.setFixedWidth(width)
        return s

    def _make_pane(self):
        card = Card(fill=16, edge=34)
        self.cards.append(card)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 13, 10, 10)
        lay.setSpacing(8)
        return card, lay

    @staticmethod
    def _make_sep():
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(255,255,255,24); border:0;")
        return sep

    def _configure_text_browser(self, browser):
        browser.setOpenExternalLinks(False)
        browser.setReadOnly(True)
        browser.setFrameShape(QFrame.Shape.NoFrame)
        browser.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        browser.setContextMenuPolicy(Qt.ContextMenuPolicy.DefaultContextMenu)
        browser.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        pal = browser.palette()
        pal.setColor(QPalette.ColorRole.PlaceholderText, QColor(255, 255, 255, 95))
        browser.setPalette(pal)
        browser.document().setDefaultStyleSheet(
            "body, div, p, span, td { direction:ltr; text-align:left; unicode-bidi:plaintext; }"
        )

    def _apply_static_style(self):
        """Antigravity CSS-inspired QSS: Deep dark glass, luminous borders, neon gradients."""
        self.setStyleSheet(f"""
            QWidget {{ color:{C_TEXT}; }}
            QLabel {{ background:transparent; }}
            QMessageBox {{ background:#0d101f; }}
            QMessageBox QLabel {{ color:{C_TEXT}; }}
            QToolTip {{ background:#15192e; color:{C_TEXT}; border:1px solid rgba(168,85,247,90); padding:5px; }}

            QFrame#inputWrap {{
                background:rgba(24, 30, 56, 160);
                border:1px solid rgba(168, 85, 247, 110);
                border-radius:14px;
            }}
            QFrame#inputWrap:focus-within {{
                border:1px solid rgba(56, 189, 248, 190);
            }}
            QLineEdit#userInput {{
                background:transparent; border:0; padding:4px 2px; color:#ffffff;
                font-size:11pt; selection-background-color:{ACCENT};
            }}

            QFrame#joinBar {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(56, 189, 248, 34), stop:1 rgba(99, 102, 241, 22));
                border: 1px solid rgba(56, 189, 248, 95);
                border-radius: 11px;
                margin-right: 6px;
            }}

            QPushButton {{
                background:rgba(30, 36, 66, 150);
                border:1px solid rgba(148, 163, 184, 55);
                border-radius:12px; padding:8px 15px; color:{C_TEXT}; font-weight:600;
            }}
            QPushButton:hover {{
                background:rgba(168, 85, 247, 50);
                border-color:rgba(192, 132, 252, 140);
            }}
            QPushButton:pressed {{ background:rgba(255,255,255,16); }}
            QPushButton:disabled {{ background:rgba(255,255,255,10); border-color:rgba(255,255,255,24); color:#64748b; }}

            QPushButton#accent {{
                background:rgba(139, 92, 246, 65);
                border:1px solid rgba(192, 132, 252, 145);
                color:#f3e8ff;
            }}
            QPushButton#accent:hover {{
                background:rgba(168, 85, 247, 115);
                border-color:rgba(233, 213, 255, 210);
            }}

            QPushButton#primary {{
                color:white; font-weight:700; font-size:10.5pt; border-radius:14px;
                background:qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #9333ea, stop:1 #4f46e5);
                border:1px solid rgba(216,180,254,190);
            }}
            QPushButton#primary:hover {{
                background:qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #a855f7, stop:1 #6366f1);
                border-color:rgba(243,232,255,240);
            }}
            QPushButton#primary:disabled {{ color:#94a3b8; background:rgba(255,255,255,14); border:1px solid rgba(255,255,255,26); }}
            QPushButton#primary[mode="disconnect"] {{ background:rgba(244,63,94,160); border-color:rgba(254,205,211,190); }}
            QPushButton#primary[mode="disconnect"]:hover {{ background:rgba(244,63,94,210); }}

            QPushButton#winbtn, QPushButton#winclose {{ padding:0; border:0; border-radius:8px; background:transparent; }}
            QPushButton#winbtn:hover {{ background:rgba(255,255,255,32); }}
            QPushButton#winbtn:pressed {{ background:rgba(255,255,255,18); }}
            QPushButton#winclose:hover {{ background:#e11d48; }}
            QPushButton#winclose:pressed {{ background:#be123c; }}

            QLabel#chip {{
                background:rgba(168, 85, 247, 55);
                border:1px solid rgba(192, 132, 252, 95);
                border-radius:9px; padding:1px 9px; color:#f3e8ff; font-size:8pt; font-weight:700;
            }}

            QSlider::groove:horizontal {{ height:4px; background:rgba(255,255,255,40); border-radius:2px; }}
            QSlider::sub-page:horizontal {{ background:{ACCENT}; border-radius:2px; }}
            QSlider::handle:horizontal {{ background:#ffffff; width:14px; height:14px; margin:-5px 0; border-radius:7px; }}

            QSplitter::handle {{ background:rgba(168,85,247,26); border-radius:3px; }}
            QPushButton#subtleAction {{ padding:5px 11px; border-radius:11px; background:rgba(30,36,66,120); border:1px solid rgba(148,163,184,55); font-size:9pt; }}
            QPushButton#subtleAction:hover {{ background:rgba(168,85,247,80); }}

            QTextBrowser {{ background:transparent; border:0; padding:4px 6px 4px 0; color:{C_TEXT};
                selection-background-color:rgba(168,85,247,170); }}

            QScrollBar:vertical {{ background:transparent; width:8px; margin:2px; }}
            QScrollBar::handle:vertical {{ background:rgba(168,85,247,85); border-radius:4px; min-height:30px; }}
            QScrollBar::handle:vertical:hover {{ background:rgba(192,132,252,150); }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background:transparent; }}
            QScrollBar:horizontal {{ height:0; }}
        """)

    def _apply_font(self):
        f = QFont()
        f.setFamilies(["Segoe UI Variable Text", "Segoe UI", "Segoe UI Emoji"])
        f.setPointSize(self.font_size)
        self.chat.setFont(f)
        self.gift.setFont(f)
        self.interactions.setFont(f)
        f2 = QFont(f)
        f2.setPointSize(11)
        self.top_view.setFont(f2)

    def retranslate(self):
        t = self.t
        self.title_label.setText(t("app_title"))
        self.subtitle_label.setText(t("app_subtitle"))
        self.summary_btn.setText(t("preview_summary"))
        self.lang_btn.setText(t("lang_btn"))
        self.settings_btn.setText(t("hide_settings") if self.settings_open else t("settings"))
        self.about_btn.setText(t("about"))
        self.username.setPlaceholderText(t("user_placeholder"))
        self.viewers_card.set_title(t("viewers"))
        self.likes_card.set_title(t("likes"))
        self.diamonds_card.set_title(t("diamonds"))
        self.followers_card.set_title(t("followers"))
        self.chats_title.setText(t("live_chat"))
        self.gifts_title.setText(t("gifts"))
        self.interactions_title.setText("⚡  " + t("interactions"))
        self.top_title.setText("🏆  " + t("top_supporters"))
        self.gifts_clear_btn.setText("♧  " + t("clear"))
        self.auto_scroll_chat.setText(t("autoscroll"))
        self.auto_scroll_gift.setText(t("autoscroll"))
        self.auto_scroll_interactions.setText(t("autoscroll"))
        self.chat.setPlaceholderText(t("wait_comments"))
        self.gift.setPlaceholderText(t("wait_gifts"))
        self.interactions.setPlaceholderText(t("wait_interactions"))
        self.top_view.setPlaceholderText(t("wait_top"))
        if not self.join_label.text() or self.join_label.text() in (TR["en"]["wait_join"], TR["ar"]["wait_join"]):
            self.join_label.setText(t("wait_join"))
        self.lbl_text_size.setText(t("text_size"))
        self.transparent_check.setText(t("transparent"))
        self.transparent_check.setToolTip(t("transparent_tip"))
        self.shadow_check.setText(t("text_shadow"))
        self.shadow_check.setToolTip(t("shadow_tip"))
        self.backing_check.setText(t("msg_backing"))
        self.backing_check.setToolTip(t("backing_tip"))
        self._update_window_buttons()
        self.sc_transparent_check.setText(t("sc_transparent"))
        self.sc_transparent_check.setToolTip(t("transparent_tip"))
        self.reconnect_check.setText(t("auto_reconnect"))
        self.waitlive_check.setText(t("wait_live"))
        self.topview_check.setText(t("show_top"))
        self.hint_lbl.setText(t("transparent_hint"))
        self.clear_btn.setText(t("clear"))
        self.copy_all_btn.setText(t("copy"))
        self.save_btn.setText(t("export"))
        self.top_check.setText(t("on_top"))
        self.ts_check.setText(t("timestamps"))
        self.ev_check.setText(t("events"))
        self.sc_lbl_text.setText(t("sc_text"))
        self.sc_collapse_btn.setText(t("sc_hide"))
        self.sc_exit_btn.setText(t("sc_exit"))
        self._sync_sliders()
        self.status_label.setText("●  " + t("st_" + self.status_code).upper())
        self.set_status_style(self.status_color)
        self._update_connect_button()
        self.update_top_view()

    def toggle_language(self):
        self.lang = "ar" if self.lang == "en" else "en"
        self.retranslate()
        self.schedule_save()

    # ---------------- Look ----------------
    def transparent_active(self):
        return self.transparent_mode

    def _opacity_alpha(self):
        return int(30 + self.opacity_value * 2.25)

    def _active_opacity(self):
        return self.bg_value if self.transparent_mode else self.opacity_value

    def _drag_zone_h(self):
        if self.stream_mode:
            return 62
        try:
            return self.header_widget.mapTo(self, QPoint(0, self.header_widget.height())).y() + 8
        except Exception:
            return 70

    def _schedule_backdrop(self):
        if not self._look_timer.isActive():
            self._look_timer.start()

    def _backing_alpha(self):
        if not self.msg_backing:
            return 0
        if self.transparent_mode:
            return int(max(50, 160 - self.bg_value))
        return int(max(0, 150 - self.opacity_value * 1.7))

    def _update_backdrop(self):
        maxed = self._is_maxed()
        radius = 0 if maxed else 16
        if self.transparent_mode:
            b = self.bg_value
            self.panel.set_look(int(b * 2.0), 0 if maxed else int(b * 0.45), radius)
            fill = int(b * 0.35)
            edge = int(b * 0.5)
            for c in self.cards:
                c.set_look(fill, edge)
        else:
            self.panel.set_look(self._opacity_alpha(), 0 if maxed else 65, radius)
            for c in self.cards:
                c.set_look(None, None)
        plate = self._backing_alpha()
        for view in (self.chat, self.gift, self.interactions, self.top_view):
            view.set_backing(plate)
        self.panel.set_hit_header(self._drag_zone_h())

    def set_msg_backing(self, checked):
        self.msg_backing = bool(checked)
        self._update_backdrop()
        self.schedule_save()

    def _set_text_shadow(self, on):
        for view in (self.chat, self.gift, self.interactions, self.top_view):
            if on:
                if view.graphicsEffect() is None:
                    eff = QGraphicsDropShadowEffect(view)
                    eff.setBlurRadius(5)
                    eff.setOffset(1, 1)
                    eff.setColor(QColor(0, 0, 0, 255))
                    view.setGraphicsEffect(eff)
            elif view.graphicsEffect() is not None:
                view.setGraphicsEffect(None)

    def _apply_mode(self):
        clean = self.stream_mode and self.transparent_mode
        for w in self.pane_chrome:
            w.setVisible(not clean)
        policy = Qt.ScrollBarPolicy.ScrollBarAlwaysOff if clean else Qt.ScrollBarPolicy.ScrollBarAsNeeded
        for view in (self.chat, self.gift, self.interactions, self.top_view):
            view.setVerticalScrollBarPolicy(policy)
        self._set_text_shadow(self.transparent_mode and self.text_shadow)
        self._update_backdrop()

    def set_text_shadow(self, checked):
        self.text_shadow = bool(checked)
        self._apply_mode()
        self.schedule_save()

    def set_transparent(self, checked):
        self.transparent_mode = bool(checked)
        for sw in (self.transparent_check, self.sc_transparent_check):
            sw.blockSignals(True)
            sw.setChecked(self.transparent_mode)
            sw.blockSignals(False)
            sw.update()
        self._sync_sliders()
        self._apply_mode()
        self.schedule_save()

    def _sync_sliders(self):
        value = self._active_opacity()
        for slider in (self.opacity_slider, self.sc_opacity_slider):
            if slider.value() != value:
                slider.blockSignals(True)
                slider.setValue(value)
                slider.blockSignals(False)
        self.opacity_label.setText(f"{value}%")
        self.sc_opacity_label.setText(f"{value}%")
        self.lbl_opacity.setText(self.t("bg_opacity") if self.transparent_mode else self.t("opacity"))
        self.sc_lbl_opacity.setText(self.t("sc_bg") if self.transparent_mode else self.t("sc_opacity"))

    def change_opacity(self, value):
        value = int(value)
        if self.transparent_mode:
            self.bg_value = value
        else:
            self.opacity_value = value
        for slider in (self.opacity_slider, self.sc_opacity_slider):
            if slider.value() != value:
                slider.blockSignals(True)
                slider.setValue(value)
                slider.blockSignals(False)
        self.opacity_label.setText(f"{value}%")
        self.sc_opacity_label.setText(f"{value}%")
        self._schedule_backdrop()
        self.schedule_save()

    def change_font(self, value):
        self.font_size = int(value)
        self.font_label.setText(str(value))
        self.sc_font_label.setText(str(value))
        self.font_slider.blockSignals(True)
        self.font_slider.setValue(value)
        self.font_slider.blockSignals(False)
        self.sc_font_slider.blockSignals(True)
        self.sc_font_slider.setValue(value)
        self.sc_font_slider.blockSignals(False)
        if not self._font_timer.isActive():
            self._font_timer.start()
        self.schedule_save()

    def toggle_settings(self):
        self.settings_open = not self.settings_open
        self.settings_widget.setVisible(self.settings_open)
        self.settings_btn.setText(self.t("hide_settings") if self.settings_open else self.t("settings"))

    def set_auto_reconnect(self, checked):
        self.auto_reconnect = bool(checked)
        self.schedule_save()

    def set_wait_live(self, checked):
        self.wait_for_live = bool(checked)
        self.schedule_save()

    def set_show_top(self, checked):
        self.show_top = bool(checked)
        self.top_card.setVisible(self.show_top)
        self.schedule_save()

    # ---------------- Counters & Analytics ----------------
    def _refresh_counters(self):
        self.viewers_card.set_value(self.total_viewers)
        self.likes_card.set_value(self.total_likes)
        self.followers_card.set_value(self.total_followers)
        self.diamonds_card.set_value(self.total_diamonds)
        self.chat_chip.setText(fmt_num(self.chat_count))
        self.gift_chip.setText(fmt_num(self.gift_count))
        self.interaction_chip.setText(fmt_num(self.interaction_count))

    def update_viewers(self, value):
        v = max(0, int(value))
        self.total_viewers = v
        self.viewer_history.append(v)
        if len(self.viewer_history) > 300:
            del self.viewer_history[0]
        if v >= self.peak_viewers:
            self.peak_viewers = v
            self.peak_time_str = fmt_time_ar(datetime.datetime.now())
        self._refresh_counters()

    def add_likes(self, value):
        self.total_likes += max(0, int(value))
        self._refresh_counters()

    def add_diamonds(self, value):
        self.total_diamonds += max(0, int(value))
        self._refresh_counters()

    def add_followers(self, value):
        self.total_followers += max(0, int(value))
        self._refresh_counters()

    def on_user_joined(self, username):
        clean_name = replace_emoji(str(username))
        self.join_label.setText(f"{clean_name} joined")

    def show_stream_summary(self):
        now = datetime.datetime.now()
        if self.stream_start_time is not None:
            elapsed = now - self.stream_start_time
            total_sec = max(1, int(elapsed.total_seconds()))
            hours, rem = divmod(total_sec, 3600)
            mins, secs = divmod(rem, 60)
            dur_str = f"{hours}:{mins:02d}:{secs:02d}" if hours > 0 else f"{mins}:{secs:02d}"
        else:
            dur_str = "0:00"

        top_donors = sorted(self.donors.items(), key=lambda kv: kv[1][0], reverse=True)[:3]
        top_chatters = sorted(self.chatter_counts.items(), key=lambda kv: kv[1], reverse=True)[:5]

        summary_data = {
            "username": normalize_username(self.username.text()) or "streamer",
            "date_str": fmt_date_ar(now),
            "duration": dur_str,
            "messages": self.chat_count,
            "gifts": self.gift_count,
            "diamonds": self.total_diamonds,
            "likes": self.total_likes,
            "followers": self.total_followers,
            "peak_viewers": max(self.peak_viewers, self.total_viewers),
            "peak_time": self.peak_time_str,
            "top_donors": top_donors,
            "top_chatters": top_chatters,
            "viewer_history": list(self.viewer_history),
        }
        dlg = StreamSummaryDialog(self, summary_data)
        dlg.exec()

    # ---------------- Rendering / logs ----------------
    def _row(self, inner, bar=None):
        bar_td = f'<td width="3" bgcolor="{bar}"></td>' if bar else '<td width="3"></td>'
        ts = ""
        if self.show_timestamps:
            ts = (f'<td width="66" valign="top" style="color:{C_TIME};font-size:8.5pt;white-space:nowrap;">'
                  f'{datetime.datetime.now().strftime("%H:%M:%S")}</td>')
        return (
            '<table width="100%" cellspacing="0" cellpadding="3" style="margin-top:2px;margin-bottom:2px;">'
            f'<tr>{bar_td}<td width="6"></td>{ts}'
            f'<td dir="ltr" style="direction:ltr;text-align:left;unicode-bidi:plaintext;">{inner}</td></tr></table>'
        )

    def _role_badges(self, roles):
        out = ""
        for r in ROLE_ORDER:
            if r in roles:
                out += (f'<span style="background-color:{ROLE_COLORS[r]};color:#090d16;font-size:8pt;'
                        f'font-weight:700;"> {html.escape(self.t("role_" + r))} </span> ')
        return out

    def _comment_html(self, name, message, roles):
        name_s = html.escape(replace_emoji(str(name)))
        msg_s = html.escape(replace_emoji(str(message))).replace("\n", "<br>")
        primary = next((r for r in ROLE_ORDER if r in roles), None)
        color = ROLE_COLORS[primary] if primary else ACCENT_SOFT
        msg_weight = "600" if primary == "streamer" else "400"
        return self._row(
            f'{self._role_badges(roles)}<span style="color:{color};font-weight:700;">{name_s}</span>'
            f'<span style="color:{C_DIM};">  </span>'
            f'<span style="color:#ffffff;font-weight:{msg_weight};">{msg_s}</span>',
            bar=color if primary else None)

    def _row_html(self, name, message, color, kind):
        name_s = html.escape(replace_emoji(str(name)))
        msg_s = html.escape(replace_emoji(str(message))).replace("\n", "<br>")
        if kind == "comment":
            return self._comment_html(name, message, [])
        if kind == "like":
            return self._row(
                f'<span style="color:{C_PINK};font-weight:600;">♥ {name_s}</span>'
                f'<span style="color:{C_EVENT};"> {msg_s}</span>')
        if kind == "follow":
            return self._row(
                f'<span style="color:{C_MINT};font-weight:600;">＋ {name_s}</span>'
                f'<span style="color:{C_EVENT};"> {msg_s}</span>')
        if kind == "share":
            return self._row(
                f'<span style="color:{ACCENT_SOFT};font-weight:600;">↗ {name_s}</span>'
                f'<span style="color:{C_EVENT};"> {msg_s}</span>')
        if kind == "system":
            return self._row(f'<span style="color:{color};font-style:italic;">{name_s} — {msg_s}</span>')
        if kind == "error":
            return self._row(
                f'<span style="color:{C_RED};font-weight:700;">⚠ ERROR</span>'
                f'<span style="color:#fecdd3;"> {msg_s}</span>')
        return self._row(f'<span style="color:{color};font-weight:700;">{name_s}</span>: {msg_s}')

    def _gift_html(self, name, gift_name, count, diamonds, url):
        name_s = html.escape(replace_emoji(str(name)))
        gift_s = html.escape(replace_emoji(str(gift_name)))
        key = self.gift_img_keys.get(url) if url else None
        if key and key in self.gift_images:
            icon = f'<img src="{key}" width="40" height="40">'
        else:
            icon = '<span style="font-size:22pt;">🎁</span>'
        ts = ""
        if self.show_timestamps:
            ts = f'<span style="color:{C_TIME};font-size:8.5pt;">{datetime.datetime.now().strftime("%H:%M:%S")}</span><br>'
        return (
            '<table width="100%" cellspacing="0" cellpadding="0" style="margin-top:6px;margin-bottom:6px;"><tr>'
            f'<td width="3" bgcolor="{C_AMBER}"></td>'
            '<td width="8"></td>'
            f'<td width="48" valign="middle">{icon}</td>'
            '<td valign="middle" dir="ltr" style="direction:ltr;text-align:left;unicode-bidi:plaintext;">'
            f'{ts}<span style="color:#fde68a;font-weight:700;">{name_s}</span><br>'
            f'<span style="color:{C_EVENT};">{html.escape(self.t("m_sent"))} </span>'
            f'<span style="color:#ffffff;font-weight:700;">{int(count)}× {gift_s}</span>'
            f'<span style="color:{C_CYAN};font-weight:600;">   +{int(diamonds)} 💎</span>'
            '</td></tr></table>'
        )

    def _append_rows(self, browser, rows, html_rows, limit):
        if not html_rows:
            return
        html_rows = list(html_rows)
        old_scroll = browser.verticalScrollBar().value()
        rows.extend(html_rows)
        browser.setUpdatesEnabled(False)
        try:
            if len(rows) > limit + 100:
                del rows[:-limit]
                browser.setHtml("".join(rows))
                if browser is self.gift:
                    self._restore_gift_images()
            else:
                for row_html in html_rows:
                    browser.append(row_html)
        finally:
            browser.setUpdatesEnabled(True)
            browser.viewport().update()
        if self.auto_scroll:
            self._scroll_to_end(browser)
        else:
            QTimer.singleShot(0, lambda b=browser, v=old_scroll: b.verticalScrollBar().setValue(v))

    def _append_row(self, browser, rows, row_html, limit):
        self._append_rows(browser, rows, [row_html], limit)

    def _log(self, store, text):
        store.append(f"{datetime.datetime.now().strftime('%H:%M:%S')}  {text}")
        if len(store) > LOG_LIMIT:
            del store[:LOG_LIMIT // 10]

    def _drain_comment_queue(self):
        batch = []
        for _ in range(COMMENT_BATCH_SIZE):
            try:
                batch.append(self._comment_queue.get_nowait())
            except queue.Empty:
                break
        if not batch:
            return

        rendered = []
        for name, message, roles in batch:
            rendered.append(self._comment_html(name, message, roles))
            self._log(self.log_chat, f"{name}: {message}")
            self.chatter_counts[str(name)] = self.chatter_counts.get(str(name), 0) + 1
        self._append_rows(self.chat, self.chat_rows, rendered, CHAT_ROW_LIMIT)
        self.chat_count += len(batch)
        self.chat_chip.setText(fmt_num(self.chat_count))

    def add_message(self, name, message, color="#ffffff", kind="comment"):
        if kind == "comment":
            self.add_chat(name, message, "")
            return
        if kind in ("like", "follow", "share") and not self.show_events:
            return
        self.add_interaction(name, message, color, kind)

    def add_chat(self, name, message, roles_csv):
        roles = [r for r in roles_csv.split(",") if r]
        self._append_row(self.chat, self.chat_rows, self._comment_html(name, message, roles), CHAT_ROW_LIMIT)
        self._log(self.log_chat, f"{name}: {message}")
        self.chatter_counts[str(name)] = self.chatter_counts.get(str(name), 0) + 1
        self.chat_count += 1
        self.chat_chip.setText(fmt_num(self.chat_count))

    def add_interaction(self, name, message, color="#ffffff", kind="system"):
        if kind in ("like", "follow", "share") and not self.show_events:
            return
        self._append_row(
            self.interactions, self.interaction_rows,
            self._row_html(name, message, color, kind), INTERACTION_ROW_LIMIT
        )
        self._log(self.log_interactions, f"{name}: {message}")
        self.interaction_count += 1
        self.interaction_chip.setText(fmt_num(self.interaction_count))

    def register_gift_image(self, url, data):
        try:
            img = QImage.fromData(data)
            if img.isNull():
                return
            img = img.scaled(96, 96, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            key = self.gift_img_keys.get(url)
            if key is None:
                key = f"giftimg{len(self.gift_img_keys) + 1}"
                self.gift_img_keys[url] = key
            self.gift_images[key] = img
            self.gift.document().addResource(QTextDocument.ResourceType.ImageResource, QUrl(key), img)

            if any(entry[4] == url for entry in self.gift_entries):
                self.gift_rows = [self._gift_html(*entry) for entry in self.gift_entries]
                self.gift.setHtml("".join(self.gift_rows))
                self._restore_gift_images()
                self._scroll_to_end(self.gift)
        except Exception:
            pass

    def _restore_gift_images(self):
        for key, img in self.gift_images.items():
            self.gift.document().addResource(QTextDocument.ResourceType.ImageResource, QUrl(key), img)

    async def _fetch_gift_image_background(self, url):
        try:
            data = await asyncio.get_running_loop().run_in_executor(None, fetch_image_bytes, url)
            if data:
                self._img_sent.add(url)
                self.bridge.giftimage.emit(url, data)
            else:
                self._img_fail.add(url)
        except Exception:
            self._img_fail.add(url)
        finally:
            self._img_pending.discard(url)

    def add_gift(self, name, gift_name, count, diamonds, url=""):
        entry = (name, gift_name, count, diamonds, url)
        self.gift_entries.append(entry)
        if len(self.gift_entries) > GIFT_ROW_LIMIT + 100:
            del self.gift_entries[:-GIFT_ROW_LIMIT]
        self._append_row(self.gift, self.gift_rows, self._gift_html(*entry), GIFT_ROW_LIMIT)
        self._log(self.log_gift, f"{name}: {count}x {gift_name} (+{diamonds} diamonds)")
        self.gift_count += 1
        self.gift_chip.setText(fmt_num(self.gift_count))
        if diamonds > 0:
            d_entry = self.donors.setdefault(str(name), [0, 0])
            d_entry[0] += int(diamonds)
            d_entry[1] += int(count)
            self.update_top_view()

        key = self.gift_img_keys.get(url) if url else None
        qimg = self.gift_images.get(key) if key else None
        self.gift_overlay.trigger_gift(name, gift_name, count, qimage=qimg, parent_widget=self)

    def update_top_view(self):
        if not self.donors:
            self.top_view.clear()
            return
        ranked = sorted(self.donors.items(), key=lambda kv: kv[1][0], reverse=True)[:10]
        top_value = ranked[0][1][0] or 1
        medals = ["🥇", "🥈", "🥉"]
        parts = []
        for i, (name, (diamonds, _gifts)) in enumerate(ranked):
            rank = medals[i] if i < 3 else f'<span style="color:{C_DIM};">#{i + 1}</span>'
            pct = max(4, int(100 * diamonds / top_value))
            bar_color = C_AMBER if i == 0 else ACCENT
            parts.append(
                '<table width="100%" cellspacing="0" cellpadding="2" style="margin-top:4px;">'
                f'<tr><td width="32">{rank}</td>'
                f'<td dir="ltr" style="color:{C_TEXT};font-weight:600;">{html.escape(replace_emoji(name))}</td>'
                f'<td align="right" style="color:{C_CYAN};font-weight:700;">{fmt_num(diamonds)} 💎</td></tr>'
                '<tr><td></td><td colspan="2">'
                f'<table width="{pct}%" cellspacing="0" cellpadding="0"><tr>'
                f'<td height="3" bgcolor="{bar_color}" style="font-size:2pt;"> </td></tr></table>'
                '</td></tr></table>'
            )
        self.top_view.setHtml("".join(parts))

    def _scroll_to_end(self, widget):
        if self.auto_scroll:
            bar = widget.verticalScrollBar()
            bar.setValue(bar.maximum())

    # ---------------- Status / state ----------------
    def set_status_style(self, color):
        qcolor = QColor(str(color))
        if not qcolor.isValid():
            qcolor = QColor(C_AMBER)
        r, g, b = qcolor.red(), qcolor.green(), qcolor.blue()
        self.status_label.setStyleSheet(
            f"color: rgb({r},{g},{b}); background: rgba({r},{g},{b},26); "
            f"border: 1px solid rgba({r},{g},{b},110); border-radius: 15px; "
            "font-size: 8.5pt; font-weight: 700; letter-spacing: 0.8px; padding: 6px 14px;"
        )

    def set_status(self, code, color):
        self.status_code = code
        self.status_color = color
        self.status_label.setText("●  " + self.t("st_" + code).upper())
        self.set_status_style(color)

    def _set_connect_mode(self, mode):
        self.connect_btn.setProperty("mode", mode)
        self.connect_btn.style().unpolish(self.connect_btn)
        self.connect_btn.style().polish(self.connect_btn)

    def _update_connect_button(self):
        st = self.state
        if st == "connected":
            self.connect_btn.setText(self.t("disconnect"))
            self.connect_btn.setEnabled(True)
            self._set_connect_mode("disconnect")
        elif st in ("connecting", "retrying"):
            self.connect_btn.setText(self.t("cancel"))
            self.connect_btn.setEnabled(True)
            self._set_connect_mode("disconnect")
        elif st == "stopping":
            self.connect_btn.setText(self.t("stopping"))
            self.connect_btn.setEnabled(False)
            self._set_connect_mode("connect")
        else:
            self.connect_btn.setText(self.t("retry") if self.failed else self.t("connect"))
            self.connect_btn.setEnabled(not self.closing and not IMPORT_ERROR)
            self._set_connect_mode("connect")

    def set_state(self, state):
        self.state = state
        self._update_connect_button()

    def show_error(self, text):
        self.last_error = str(text)
        self.failed = True
        self.set_status("error", C_RED)
        self._update_connect_button()
        meaningful = [line.strip() for line in self.last_error.splitlines() if line.strip()]
        detail = meaningful[-1] if meaningful else "Unknown connection error"
        self.add_message("CONNECTION", detail, C_RED, "error")
        print("[TikTokLive connection error]\n" + self.last_error, flush=True)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Critical)
        box.setWindowTitle(self.t("err_title"))
        box.setText(self.t("err_text"))
        box.setInformativeText(self.t("err_info"))
        box.setDetailedText(self.last_error)
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        box.exec()

    def show_about(self):
        AboutDialog(self, self.t).exec()

    def toggle_timestamps(self, checked):
        self.show_timestamps = bool(checked)
        self.schedule_save()

    def toggle_events(self, checked):
        self.show_events = bool(checked)
        self.schedule_save()

    def clear_all(self):
        while True:
            try:
                self._comment_queue.get_nowait()
            except queue.Empty:
                break
        self.chat.clear()
        self.gift.clear()
        self.interactions.clear()
        self.chat_rows.clear()
        self.gift_rows.clear()
        self.gift_entries.clear()
        self.interaction_rows.clear()
        self.log_chat.clear()
        self.log_gift.clear()
        self.log_interactions.clear()
        self.interaction_count = 0
        self._restore_gift_images()
        self.donors.clear()
        self.chatter_counts.clear()
        self.viewer_history.clear()
        self.peak_viewers = 0
        self.update_top_view()
        self.total_likes = 0
        self.total_followers = 0
        self.total_diamonds = 0
        self.chat_count = 0
        self.gift_count = 0
        self.join_label.setText(self.t("wait_join"))
        self._refresh_counters()

    def _full_log_text(self):
        text = ("LIVE CHAT\n" + "\n".join(self.log_chat)
                + "\n\nINTERACTIONS\n" + "\n".join(self.log_interactions)
                + "\n\nGIFTS\n" + "\n".join(self.log_gift))
        if self.donors:
            text += "\n\nTOP SUPPORTERS\n"
            for name, (diamonds, gifts) in sorted(self.donors.items(), key=lambda kv: kv[1][0], reverse=True):
                text += f"{name}: {diamonds} diamonds ({gifts} gifts)\n"
        return text

    def copy_all(self):
        QApplication.clipboard().setText(self._full_log_text())
        self.set_status("copied", C_MINT)

    def save_log(self):
        default_name = f"tiktok-live-chat-{datetime.datetime.now():%Y%m%d-%H%M%S}.txt"
        path, _ = QFileDialog.getSaveFileName(self, self.t("export_title"), default_name, "Text files (*.txt)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(self._full_log_text())
            self.set_status("exported", C_MINT)
        except OSError as exc:
            QMessageBox.critical(self, self.t("export_failed"), f"{exc}")

    def set_auto_scroll(self, value):
        self.auto_scroll = bool(value)
        for checkbox in (self.auto_scroll_chat, self.auto_scroll_gift, self.auto_scroll_interactions):
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(value))
            checkbox.blockSignals(False)
            checkbox.update()
        self.schedule_save()

    def toggle_top(self, checked):
        if not self.stream_mode:
            self._set_on_top(bool(checked))
        self.schedule_save()

    # ---------------- Stream Mode ----------------
    def _set_on_top(self, on):
        if bool(self.windowFlags() & Qt.WindowType.WindowStaysOnTopHint) != bool(on):
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, bool(on))
            self.show()

    def _position_stream_controls(self):
        margin = 10
        bar_height = 46
        min_w = self.stream_controls.minimumSizeHint().width()
        width = max(min_w, self.panel.width() - 2 * margin)
        x = max(margin, (self.panel.width() - width) // 2)
        self.stream_controls.setGeometry(x, margin, width, bar_height)
        self.show_controls_btn.move(self.panel.width() - self.show_controls_btn.width() - 11, 10)

    def collapse_stream_controls(self):
        self.stream_controls.hide()
        self.show_controls_btn.show()
        self.show_controls_btn.raise_()

    def expand_stream_controls(self):
        self.show_controls_btn.hide()
        self.stream_controls.show()
        self.stream_controls.raise_()
        self._position_stream_controls()

    def toggle_stream_mode(self):
        if not self.stream_mode:
            self._restore_if_maximized()
        self.stream_mode = not self.stream_mode
        hide_widgets = (self.header_widget, self.conn_row_widget, self.counters_widget)
        if self.stream_mode:
            for widget in hide_widgets:
                widget.hide()
            self.settings_widget.hide()
            self.setMinimumSize(720, 260)
            self.content_layout.setContentsMargins(10, 62, 10, 10)
            self.sc_transparent_check.blockSignals(True)
            self.sc_transparent_check.setChecked(self.transparent_mode)
            self.sc_transparent_check.blockSignals(False)
            self._set_on_top(True)
            self._sync_sliders()
            self._apply_mode()
            self._position_stream_controls()
            self.stream_controls.show()
            self.stream_controls.raise_()
            self.show_controls_btn.hide()
        else:
            self.stream_controls.hide()
            self.show_controls_btn.hide()
            for widget in hide_widgets:
                widget.show()
            self.settings_widget.setVisible(self.settings_open)
            self.setMinimumSize(780, 540)
            self.content_layout.setContentsMargins(22, 16, 22, 18)
            self._set_on_top(self.top_check.isChecked())
            self._sync_sliders()
            self._apply_mode()
            self._update_window_buttons()
        self.panel.set_hit_header(self._drag_zone_h())

    # ---------------- Frameless window: drag + resize from the edges ----------------
    def _edge_flags(self, pos):
        if self._is_maxed():
            return (False, False, False, False)
        m = 7
        w, h = self.width(), self.height()
        return (pos.x() <= m, pos.x() >= w - m, pos.y() <= m, pos.y() >= h - m)

    @staticmethod
    def _to_qt_edges(left, right, top, bottom):
        result = None
        for flag, on in ((Qt.Edge.LeftEdge, left), (Qt.Edge.RightEdge, right),
                         (Qt.Edge.TopEdge, top), (Qt.Edge.BottomEdge, bottom)):
            if on:
                result = flag if result is None else (result | flag)
        return result

    def _update_edge_cursor(self, flags):
        if flags == self._cur_edges:
            return
        self._cur_edges = flags
        left, right, top, bottom = flags
        if (left and top) or (right and bottom):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        elif (right and top) or (left and bottom):
            self.setCursor(Qt.CursorShape.SizeBDiagCursor)
        elif left or right:
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif top or bottom:
            self.setCursor(Qt.CursorShape.SizeVerCursor)
        else:
            self.unsetCursor()

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.MouseMove and not (event.buttons() & Qt.MouseButton.LeftButton):
            try:
                if isinstance(obj, QWidget) and obj.window() is self:
                    local = self.mapFromGlobal(event.globalPosition().toPoint())
                    self._update_edge_cursor(self._edge_flags(local))
            except Exception:
                pass
        return False

    def mousePressEvent(self, event):
        self._pending_move = None
        if event.button() == Qt.MouseButton.LeftButton and not self._is_maxed():
            pos = event.position().toPoint()
            left, right, top, bottom = self._edge_flags(pos)
            handle = self.windowHandle()
            if handle is not None:
                try:
                    if left or right or top or bottom:
                        edges = self._to_qt_edges(left, right, top, bottom)
                        if edges is not None:
                            handle.startSystemResize(edges)
                            event.accept()
                            return
                    elif self.stream_mode or pos.y() <= self._drag_zone_h():
                        self._pending_move = pos
                        event.accept()
                        return
                except Exception:
                    pass
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._pending_move is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            if (event.position().toPoint() - self._pending_move).manhattanLength() >= 4:
                self._pending_move = None
                handle = self.windowHandle()
                try:
                    if handle is not None and handle.startSystemMove():
                        event.accept()
                        return
                except Exception:
                    pass
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._pending_move = None
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if (event.button() == Qt.MouseButton.LeftButton and not self.stream_mode
                and event.position().toPoint().y() <= self._drag_zone_h()):
            self._pending_move = None
            self.toggle_maximize()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    # ---------------- Maximize / restore ----------------
    def _is_maxed(self):
        return self.isMaximized() or self._manual_max

    def toggle_maximize(self):
        if self.stream_mode:
            return
        if self.isMaximized():
            self.showNormal()
        elif self._manual_max:
            self._manual_max = False
            if self._normal_geo is not None:
                self.setGeometry(self._normal_geo)
        else:
            screen = self.screen() or QApplication.primaryScreen()
            if screen is not None:
                self._normal_geo = self.geometry()
                self._manual_max = True
                self.setGeometry(screen.availableGeometry())
        self._update_window_buttons()
        self._update_backdrop()

    def _restore_if_maximized(self):
        if self.isMaximized():
            self.showNormal()
        if self._manual_max:
            self._manual_max = False
            if self._normal_geo is not None:
                self.setGeometry(self._normal_geo)
        self._update_window_buttons()

    def _update_window_buttons(self):
        if not hasattr(self, "max_btn"):
            return
        maxed = self._is_maxed()
        self.max_btn.setText(self._glyphs[2] if maxed else self._glyphs[1])
        self.max_btn.setToolTip(self.t("win_restore") if maxed else self.t("win_max"))
        self.min_btn.setToolTip(self.t("win_min"))
        self.close_btn.setToolTip(self.t("win_close"))

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange and hasattr(self, "max_btn"):
            self._update_window_buttons()
            self._update_backdrop()
            if self._is_maxed():
                self.unsetCursor()
                self._cur_edges = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.stream_mode:
            self._position_stream_controls()
        else:
            self.schedule_save()
        self.panel.set_hit_header(self._drag_zone_h())

    def moveEvent(self, event):
        super().moveEvent(event)
        if not self.stream_mode:
            self.schedule_save()

    # ---------------- TikTok LIVE connection ----------------
    def on_connect_clicked(self):
        if self.state == "idle":
            self.connect_live()
        elif self.state in ("connecting", "connected", "retrying"):
            self.disconnect_live()

    def disconnect_live(self):
        self.stop_event.set()
        self.set_state("stopping")
        self.set_status("disconnecting", C_AMBER)
        client, loop = self.client, self.loop
        if client is not None and loop is not None and loop.is_running():
            try:
                asyncio.run_coroutine_threadsafe(client.disconnect(), loop)
            except Exception:
                pass

    def connect_live(self):
        if IMPORT_ERROR or TikTokLiveClient is None:
            self.add_message("ERROR", self.t("m_not_installed"), C_RED, "error")
            return
        name = normalize_username(self.username.text())
        if not name:
            self.add_message("NOTICE", self.t("m_enter_name"), C_AMBER, "system")
            self.username.setFocus()
            return
        if self.worker and self.worker.is_alive():
            self.add_message("NOTICE", self.t("m_running"), C_AMBER, "system")
            return

        if self.username.text() != name:
            self.username.setText(name)
        self.stop_event.clear()
        self.last_error = ""
        self.failed = False
        self.set_state("connecting")
        self.set_status("connecting", C_AMBER)
        self.add_message("SYSTEM", self.t("m_connecting", name=name), ACCENT_SOFT, "system")
        self.schedule_save()
        self.worker = threading.Thread(target=self.run_client, args=(name,), daemon=True, name="TikTokLiveWorker")
        self.worker.start()

    # ---- worker thread ----
    def _register_handlers(self, client, name):
        bridge = self.bridge

        @client.on(ConnectEvent)
        async def on_connect(event):
            self.session_connected = True
            if self.stream_start_time is None:
                self.stream_start_time = datetime.datetime.now()
            bridge.status.emit("connected", C_MINT)
            bridge.state.emit("connected")
            bridge.message.emit("SYSTEM", self.t("m_connected", name=name), C_MINT, "system")
            if self.stop_event.is_set():
                try:
                    await client.disconnect()
                except Exception:
                    pass

        @client.on(DisconnectEvent)
        async def on_disconnect(event):
            bridge.status.emit("disconnected", C_AMBER)
            bridge.message.emit("SYSTEM", self.t("m_closed"), C_AMBER, "system")

        @client.on(CommentEvent)
        async def on_comment(event):
            try:
                user = getattr(event, "user", None)
                nickname = getattr(user, "nickname", None) or getattr(user, "unique_id", None) or "Viewer"
                comment = getattr(event, "comment", None)
                if comment is None:
                    comment = getattr(event, "content", "")
                try:
                    roles = detect_roles(user, name)
                except Exception:
                    roles = []
                self._comment_queue.put((str(nickname), str(comment), roles))
            except Exception:
                print("[TikTokLive] Failed to process a comment event:\n" + traceback.format_exc(), flush=True)

        if JoinEvent is not None:
            @client.on(JoinEvent)
            async def on_join(event):
                try:
                    user = getattr(event, "user", None)
                    uid = getattr(user, "unique_id", None) or getattr(user, "nickname", None) or "Viewer"
                    bridge.joined.emit(str(uid))
                except Exception:
                    pass

        @client.on(GiftEvent)
        async def on_gift(event):
            gift = getattr(event, "gift", None)
            if gift is None:
                return
            if getattr(gift, "streakable", False) and bool(getattr(event, "streaking", False)):
                return
            user = getattr(event, "user", None)
            nickname = getattr(user, "nickname", None) or getattr(user, "unique_id", None) or "Viewer"
            gift_name = getattr(gift, "name", None) or "Gift"
            count = getattr(event, "repeat_count", 1) or 1
            diamond_count = getattr(gift, "diamond_count", None) or getattr(gift, "diamonds", 0) or 0
            try:
                count = max(1, int(count))
                total_diamonds = max(0, int(diamond_count)) * count
            except (TypeError, ValueError):
                count, total_diamonds = 1, 0

            url = ""
            try:
                url = gift_image_url(gift)
                if (url and url not in self._img_sent and url not in self._img_fail
                        and url not in self._img_pending):
                    self._img_pending.add(url)
                    asyncio.create_task(self._fetch_gift_image_background(url))
            except Exception:
                pass

            if total_diamonds:
                bridge.diamonds.emit(total_diamonds)
            bridge.gift.emit(str(nickname), str(gift_name), count, total_diamonds, url)

        @client.on(LikeEvent)
        async def on_like(event):
            user = getattr(event, "user", None)
            nickname = getattr(user, "nickname", None) or getattr(user, "unique_id", None) or "Viewer"
            count = getattr(event, "count", None) or getattr(event, "like_count", None) or 1
            try:
                count = max(1, int(count))
            except (TypeError, ValueError):
                count = 1
            bridge.likes.emit(count)
            bridge.interaction.emit(str(nickname), self.t("m_liked", n=count), C_PINK, "like")

        @client.on(FollowEvent)
        async def on_follow(event):
            user = getattr(event, "user", None)
            nickname = getattr(user, "nickname", None) or getattr(user, "unique_id", None) or "Viewer"
            bridge.followers.emit(1)
            bridge.interaction.emit(str(nickname), self.t("m_followed"), C_MINT, "follow")

        @client.on(ShareEvent)
        async def on_share(event):
            user = getattr(event, "user", None)
            nickname = getattr(user, "nickname", None) or getattr(user, "unique_id", None) or "Viewer"
            bridge.interaction.emit(str(nickname), self.t("m_shared"), ACCENT_SOFT, "share")

        if RoomUserSeqEvent is not None:
            @client.on(RoomUserSeqEvent)
            async def on_user_seq(event):
                for attr in ("total", "viewer_count", "user_count", "online_user_count"):
                    value = getattr(event, attr, None)
                    if value is not None:
                        try:
                            bridge.viewers.emit(int(value))
                            break
                        except (TypeError, ValueError):
                            pass

    async def _main(self, name):
        self.loop = asyncio.get_running_loop()
        client = TikTokLiveClient(unique_id=name)
        self.client = client
        self._register_handlers(client, name)
        print(f"[TikTokLive] Connecting to @{name}…", flush=True)
        await client.connect()
        print(f"[TikTokLive] Connection ended for @{name}.", flush=True)

    def _connect_once(self, name):
        self.session_connected = False
        try:
            asyncio.run(self._main(name))
            return "ended", None
        except Exception as exc:
            tb = traceback.format_exc()
            exc_name = type(exc).__name__
            if exc_name in OFFLINE_ERRORS or "offline" in str(exc).lower():
                return "offline", tb
            if exc_name in FATAL_ERRORS:
                return "fatal", tb
            return "error", tb
        finally:
            self.client = None
            self.loop = None

    def run_client(self, name):
        attempt = 0
        bridge = self.bridge
        had_live_session = False
        try:
            while not self.stop_event.is_set() and not self.closing:
                bridge.state.emit("connecting")
                result, tb = self._connect_once(name)
                if self.session_connected:
                    had_live_session = True
                if self.stop_event.is_set() or self.closing:
                    break
                was_live = self.session_connected

                if result == "fatal":
                    bridge.error.emit(tb)
                    break

                if result == "offline":
                    if self.wait_for_live:
                        delay = 20
                        bridge.message.emit("SYSTEM", self.t("m_wait_live", name=name), C_AMBER, "system")
                    else:
                        bridge.message.emit("SYSTEM", self.t("m_offline", name=name), C_AMBER, "system")
                        break
                else:
                    if not self.auto_reconnect:
                        if result == "error":
                            bridge.error.emit(tb)
                        break
                    attempt = 0 if was_live else attempt + 1
                    if result == "error" and attempt >= 6:
                        bridge.error.emit(tb)
                        break
                    if result == "error" and tb:
                        last = [ln.strip() for ln in tb.splitlines() if ln.strip()]
                        if last:
                            bridge.message.emit("CONNECTION", last[-1], C_RED, "system")
                    delay = min(30, 2 * (2 ** min(attempt, 4)))
                    bridge.message.emit("SYSTEM", self.t("m_reconnect", n=delay), C_AMBER, "system")

                bridge.status.emit("retrying", C_AMBER)
                bridge.state.emit("retrying")
                if self.stop_event.wait(delay):
                    break
        finally:
            self.client = None
            self.loop = None
            bridge.state.emit("idle")
            if not self.closing:
                bridge.status.emit("disconnected", C_AMBER)
                if self.stop_event.is_set():
                    bridge.message.emit("SYSTEM", self.t("m_stopped"), C_AMBER, "system")
                if had_live_session:
                    bridge.session_ended.emit()

    def closeEvent(self, event):
        try:
            QApplication.instance().removeEventFilter(self)
        except Exception:
            pass
        self.closing = True
        self.stop_event.set()
        self.gift_overlay.close()
        client = self.client
        loop = self.loop
        if client is not None and loop is not None and loop.is_running():
            try:
                future = asyncio.run_coroutine_threadsafe(client.disconnect(), loop)
                future.result(timeout=2.0)
            except Exception:
                pass
        self.save_settings()
        event.accept()


if __name__ == "__main__":
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TikTokLiveChat.App")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName(APP_NAME)
    base_font = QFont()
    base_font.setFamilies(["Segoe UI Variable Text", "Segoe UI", "Segoe UI Emoji"])
    base_font.setPointSize(10)
    app.setFont(base_font)

    icon_path = resource_path("chat.png")
    if os.path.isfile(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = TikTokChat()
    window.show()
    sys.exit(app.exec())