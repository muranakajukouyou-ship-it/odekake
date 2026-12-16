# ============================================================
# おでかけ逆算帖（半径3mアプリ）
# スケジュール帖＋お出かけ逆算＋天気＋電車運行情報＋持ち物チェック
# 出発地点と目的地（駅）を選ぶと、天気の地点と路線が自動で決まります。
# ============================================================

import json
import os
import urllib.request
import webbrowser
from datetime import datetime, timedelta
from tkinter import messagebox

import customtkinter as ctk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "odekake_data.json")

# ---------- エリア（天気の地点） ----------
AREAS = {
    "池袋・豊島区": (35.7295, 139.7109),
    "渋谷区": (35.6580, 139.7016),
    "新宿区": (35.6938, 139.7034),
    "千代田・丸の内": (35.6812, 139.7671),
    "品川区": (35.6285, 139.7388),
    "目黒区": (35.6415, 139.6982),
    "世田谷区": (35.6466, 139.6532),
    "中野区": (35.7074, 139.6639),
    "杉並区": (35.6994, 139.6365),
    "練馬区": (35.7356, 139.6517),
    "板橋区": (35.7512, 139.7093),
    "北区・赤羽": (35.7775, 139.7209),
    "足立区": (35.7750, 139.8046),
    "江東区・豊洲": (35.6736, 139.7967),
    "墨田区・押上": (35.7100, 139.8107),
    "台東区・上野": (35.7141, 139.7774),
    "大田区・蒲田": (35.5623, 139.7161),
    "武蔵野市・吉祥寺": (35.7028, 139.5799),
    "立川市": (35.7137, 139.4130),
    "町田市": (35.5467, 139.4387),
    "さいたま市・大宮": (35.9063, 139.6239),
    "さいたま市・浦和": (35.8586, 139.6572),
    "川越市": (35.9251, 139.4858),
    "川崎市": (35.5308, 139.7029),
    "横浜市": (35.4658, 139.6223),
    "千葉市": (35.6073, 140.1063),
    "船橋市": (35.6947, 139.0006),
    "越谷市": (35.8911, 139.7909),
    "春日部市": (35.9753, 139.7520),
    "草加市": (35.8255, 139.8055),
}

# ---------- 駅 → エリア・路線 ----------
STATIONS = {
    "池袋": ("池袋・豊島区", ["JR山手線", "JR埼京線", "西武池袋線", "東武東上線", "東京メトロ丸ノ内線", "東京メトロ有楽町線", "東京メトロ副都心線"]),
    "渋谷": ("渋谷区", ["JR山手線", "JR埼京線", "東急東横線", "東急田園都市線", "京王井の頭線", "東京メトロ銀座線", "東京メトロ半蔵門線", "東京メトロ副都心線"]),
    "新宿": ("新宿区", ["JR山手線", "JR中央線", "JR埼京線", "小田急線", "京王線", "西武新宿線", "東京メトロ丸ノ内線", "都営新宿線", "都営大江戸線"]),
    "高田馬場": ("新宿区", ["JR山手線", "西武新宿線", "東京メトロ東西線"]),
    "東京": ("千代田・丸の内", ["JR山手線", "JR中央線", "JR京浜東北線", "東京メトロ丸ノ内線"]),
    "品川": ("品川区", ["JR山手線", "JR京浜東北線", "京急線"]),
    "目黒": ("目黒区", ["JR山手線", "東急目黒線", "東京メトロ南北線", "都営三田線"]),
    "下北沢": ("世田谷区", ["小田急線", "京王井の頭線"]),
    "中野": ("中野区", ["JR中央線", "東京メトロ東西線"]),
    "吉祥寺": ("武蔵野市・吉祥寺", ["JR中央線", "京王井の頭線"]),
    "赤羽": ("北区・赤羽", ["JR京浜東北線", "JR埼京線", "JR宇都宮線", "JR高崎線"]),
    "北千住": ("足立区", ["JR常磐線", "東武スカイツリーライン", "東京メトロ日比谷線", "東京メトロ千代田線", "つくばエクスプレス"]),
    "豊洲": ("江東区・豊洲", ["東京メトロ有楽町線", "ゆりかもめ"]),
    "押上": ("墨田区・押上", ["東京メトロ半蔵門線", "都営浅草線", "東武スカイツリーライン", "京成押上線"]),
    "上野": ("台東区・上野", ["JR山手線", "JR京浜東北線", "JR常磐線", "東京メトロ銀座線", "東京メトロ日比谷線"]),
    "蒲田": ("大田区・蒲田", ["JR京浜東北線", "東急池上線", "東急多摩川線"]),
    "立川": ("立川市", ["JR中央線", "JR南武線", "多摩モノレール"]),
    "町田": ("町田市", ["JR横浜線", "小田急線"]),
    "大宮": ("さいたま市・大宮", ["JR京浜東北線", "JR宇都宮線", "JR高崎線", "JR埼京線", "東武アーバンパークライン"]),
    "浦和": ("さいたま市・浦和", ["JR京浜東北線", "JR宇都宮線", "JR高崎線"]),
    "武蔵浦和": ("さいたま市・浦和", ["JR埼京線", "JR武蔵野線"]),
    "川越": ("川越市", ["JR川越線", "東武東上線", "西武新宿線"]),
    "川崎": ("川崎市", ["JR京浜東北線", "JR東海道線", "JR南武線", "京急線"]),
    "横浜": ("横浜市", ["JR京浜東北線", "JR東海道線", "JR横須賀線", "東急東横線", "京急線", "相鉄線"]),
    "千葉": ("千葉市", ["JR総武線", "JR京葉線", "京成線"]),
    "船橋": ("船橋市", ["JR総武線", "東武アーバンパークライン", "京成線"]),
    "南越谷": ("越谷市", ["JR武蔵野線"]),
    "新越谷": ("越谷市", ["東武スカイツリーライン"]),
    "越谷": ("越谷市", ["東武スカイツリーライン"]),
    "春日部": ("春日部市", ["東武スカイツリーライン", "東武アーバンパークライン"]),
    "草加": ("草加市", ["東武スカイツリーライン"]),
}

# ---------- 路線 → 運行情報ページ ----------
LINE_INFO = {
    "JR": "https://traininfo.jreast.co.jp/train_info/kanto.aspx",
    "東京メトロ": "https://www.tokyometro.jp/unkou/",
    "都営": "https://www.kotsu.metro.tokyo.jp/subway/schedule/",
    "東急": "https://www.tokyu.co.jp/unten2/unten.html",
    "京王": "https://www.keio.co.jp/unkou/unkou_pc.html",
    "小田急": "https://www.odakyu.jp/unkou/",
    "西武": "https://www.seiburailway.jp/railways/info/",
    "東武": "https://www.tobu.co.jp/service/status/",
    "京急": "https://unkou.keikyu.co.jp/",
    "京成": "https://www.keisei.co.jp/keisei/tetudou/unkou/",
    "相鉄": "https://www.sotetsu.co.jp/train/status/",
    "ゆりかもめ": "https://www.yurikamome.co.jp/ride-guidance/operation-information.html",
    "つくばエクスプレス": "https://www.mir.co.jp/service_info/",
    "多摩モノレール": "https://www.tama-monorail.co.jp/",
}
YAHOO_KANTO = "https://transit.yahoo.co.jp/diainfo/area/4"


def line_info_url(line):
    for key, url in LINE_INFO.items():
        if line.startswith(key):
            return url
    return YAHOO_KANTO


# ---------- 天気（Open-Meteo） ----------
WMO = {
    0: "快晴", 1: "晴れ", 2: "晴れ時々くもり", 3: "くもり",
    45: "霧", 48: "霧", 51: "霧雨", 53: "霧雨", 55: "霧雨",
    61: "雨", 63: "雨", 65: "大雨", 66: "みぞれ", 67: "みぞれ",
    71: "雪", 73: "雪", 75: "大雪", 77: "雪",
    80: "にわか雨", 81: "にわか雨", 82: "激しいにわか雨",
    85: "にわか雪", 86: "にわか雪", 95: "雷雨", 96: "雷雨", 99: "雷雨",
}


def fetch_weather(area):
    lat, lon = AREAS[area]
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min,"
        "precipitation_probability_max"
        "&timezone=Asia%2FTokyo&forecast_days=7"
    )
    with urllib.request.urlopen(url, timeout=10) as res:
        data = json.loads(res.read().decode("utf-8"))
    daily = data["daily"]
    result = {}
    for i, day in enumerate(daily["time"]):
        result[day] = {
            "weather": WMO.get(daily["weather_code"][i], "不明"),
            "max": daily["temperature_2m_max"][i],
            "min": daily["temperature_2m_min"][i],
            "rain": daily["precipitation_probability_max"][i],
        }
    return result


# ---------- 持ち物テンプレート ----------
TEMPLATES = {
    "ライブ用": ["チケット（スマホ）", "現金（ドリンク代）", "モバイルバッテリー", "バンドTシャツ", "ポイントカード", "耳栓", "タオル", "飲み物"],
    "日常用": ["財布", "スマホ", "鍵", "ハンカチ", "ティッシュ", "エコバッグ"],
    "仕事・訓練用": ["筆記用具", "ノート", "充電器", "水筒", "昼ごはん"],
}

# ---------- モダン・シノワズリ配色 ----------
BG_MAIN = "#F4EFE6"       # 柔らかい生成り背景
SURFACE = "#FFFDF9"        # カード・タブの白系サーフェス
SURFACE_SUB = "#ECE4D3"    # 落ち着いたサンドベージュ
SURFACE_CHIP = "#FBF7EE"   # チェック行などの淡いカード
INK = "#231F1C"            # 濃い墨色（可読性重視）
INK_MUTED = "#766D5B"      # 補助テキスト
GOLD = "#C5A059"           # アクセントのゴールド
GOLD_SOFT = "#DFC78E"      # 繊細な枠線用ゴールド
ACCENT = "#96212C"         # 深紅アクセント
ACCENT_HOVER = "#74151E"   # ホバー時の深紅
CARD_DARK = "#231F1C"      # 逆算結果のダークカード
CARD_TEXT = "#FAF6EE"      # ダークカード上の文字

ctk.set_appearance_mode("light")

FONT = "Yu Gothic UI"
FONT_MINCHO = "Yu Mincho"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("おでかけ逆算帖")
        self.geometry("680x780")
        self.minsize(640, 720)
        self.configure(fg_color=BG_MAIN)
        self.data = self.load()
        self.weather_cache = {}
        self.selected_index = None
        self.build()
        self.refresh_list()
        self.refresh_checks()

    # ----- 保存・読み込み -----
    def load(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                pass
        return {"home_station": "南越谷", "schedules": [], "checklist": []}

    def save(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    # ----- 画面構築 -----
    def build(self):
        # 上部ヘッダー
        head = ctk.CTkFrame(self, fg_color=ACCENT, corner_radius=0)
        head.pack(fill="x")

        head_inner = ctk.CTkFrame(head, fg_color="transparent")
        head_inner.pack(fill="x", padx=24, pady=16)

        ctk.CTkLabel(
            head_inner,
            text="おでかけ逆算帖",
            font=(FONT_MINCHO, 25, "bold"),
            text_color=CARD_TEXT,
        ).pack(side="left")

        station_box = ctk.CTkFrame(head_inner, fg_color="transparent")
        station_box.pack(side="right")

        ctk.CTkLabel(
            station_box,
            text="出発地点の最寄り駅",
            font=(FONT, 12, "bold"),
            text_color="#F3DFAA",
        ).pack(side="left", padx=(0, 8))

        self.home_box = ctk.CTkComboBox(
            station_box,
            width=155,
            height=34,
            values=sorted(STATIONS.keys()),
            font=(FONT, 13),
            fg_color=SURFACE,
            border_color="#D8B66E",
            border_width=1,
            text_color=INK,
            button_color="#D8B66E",
            button_hover_color=GOLD,
            dropdown_fg_color=SURFACE,
            dropdown_text_color=INK,
            dropdown_hover_color=SURFACE_SUB,
            corner_radius=10,
            command=lambda v: self.set_home(),
        )
        self.home_box.set(self.data.get("home_station", "南越谷"))
        self.home_box.pack(side="left")

        # 金色の細い区切り線
        ctk.CTkFrame(self, fg_color=GOLD, height=2, corner_radius=0).pack(fill="x")

        # メインタブ
        self.tabs = ctk.CTkTabview(
            self,
            fg_color=SURFACE,
            corner_radius=18,
            border_width=1,
            border_color=GOLD_SOFT,
            segmented_button_fg_color=SURFACE_SUB,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color=ACCENT_HOVER,
            segmented_button_unselected_color=SURFACE_SUB,
            segmented_button_unselected_hover_color="#DFD4BE",
            text_color=INK,
            text_color_disabled=INK_MUTED,
        )
        self.tabs.pack(fill="both", expand=True, padx=18, pady=16)

        self.tab_schedule = self.tabs.add("スケジュール・逆算")
        self.tab_check = self.tabs.add("持ち物チェック")

        self.build_schedule_tab()
        self.build_check_tab()

    def set_home(self):
        self.data["home_station"] = self.home_box.get()
        self.save()
        if self.selected_index is not None:
            self.show_detail(self.selected_index)

    def build_schedule_tab(self):
        # 入力カード
        form_card = ctk.CTkFrame(
            self.tab_schedule,
            fg_color=SURFACE_CHIP,
            corner_radius=14,
            border_width=1,
            border_color="#E6DEC8",
        )
        form_card.pack(fill="x", padx=8, pady=(6, 10))

        form = ctk.CTkFrame(form_card, fg_color="transparent")
        form.pack(fill="x", padx=14, pady=12)
        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        today = datetime.now().strftime("%Y-%m-%d")
        self.f_date = self.add_field(form, 0, 0, "日付", today)
        self.f_time = self.add_field(form, 0, 2, "到着時刻", "18:00")
        self.f_title = self.add_field(form, 1, 0, "用事", "")

        ctk.CTkLabel(
            form, text="目的地（駅）", font=(FONT, 13, "bold"), text_color=INK
        ).grid(row=1, column=2, sticky="e", padx=(12, 8), pady=6)

        self.f_dest = ctk.CTkComboBox(
            form,
            width=155,
            height=34,
            values=sorted(STATIONS.keys()),
            font=(FONT, 13),
            fg_color=SURFACE,
            border_color="#D8CEB8",
            border_width=1,
            text_color=INK,
            button_color=SURFACE_SUB,
            button_hover_color=GOLD_SOFT,
            dropdown_fg_color=SURFACE,
            dropdown_text_color=INK,
            dropdown_hover_color=SURFACE_SUB,
            corner_radius=10,
        )
        self.f_dest.set("渋谷")
        self.f_dest.grid(row=1, column=3, sticky="w", pady=6)

        self.f_move = self.add_field(form, 2, 0, "移動（分）", "60")
        self.f_prep = self.add_field(form, 2, 2, "支度（分）", "45")
        self.f_buffer = self.add_field(form, 3, 0, "余裕（分）", "15")

        ctk.CTkButton(
            form,
            text="予定を登録する",
            font=(FONT, 13, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color=CARD_TEXT,
            corner_radius=10,
            width=155,
            height=36,
            command=self.add_schedule,
        ).grid(row=3, column=3, sticky="w", pady=(8, 4))

        # 予定選択＆アクションバー
        pick_row = ctk.CTkFrame(self.tab_schedule, fg_color="transparent")
        pick_row.pack(fill="x", padx=8, pady=(2, 6))

        ctk.CTkLabel(
            pick_row,
            text="登録した予定（選ぶと逆算）",
            font=(FONT, 12, "bold"),
            text_color=INK_MUTED,
        ).pack(anchor="w", padx=4, pady=(0, 4))

        control_row = ctk.CTkFrame(pick_row, fg_color="transparent")
        control_row.pack(fill="x")

        self.schedule_box = ctk.CTkComboBox(
            control_row,
            width=360,
            height=34,
            values=[],
            font=(FONT, 13),
            fg_color=SURFACE,
            border_color="#D8CEB8",
            border_width=1,
            text_color=INK,
            button_color=SURFACE_SUB,
            button_hover_color=GOLD_SOFT,
            dropdown_fg_color=SURFACE,
            dropdown_text_color=INK,
            dropdown_hover_color=SURFACE_SUB,
            corner_radius=10,
            command=self.on_schedule_selected,
        )
        self.schedule_box.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            control_row,
            text="天気を更新",
            font=(FONT, 12, "bold"),
            fg_color=SURFACE_SUB,
            hover_color=GOLD_SOFT,
            text_color=INK,
            corner_radius=10,
            height=34,
            width=96,
            command=self.refresh_weather,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            control_row,
            text="削除",
            font=(FONT, 12, "bold"),
            fg_color=SURFACE_SUB,
            hover_color="#E6C2C6",
            text_color=ACCENT_HOVER,
            corner_radius=10,
            height=34,
            width=68,
            command=self.delete_schedule,
        ).pack(side="left")

        # 逆算結果カード
        card = ctk.CTkFrame(
            self.tab_schedule,
            fg_color=CARD_DARK,
            corner_radius=16,
            border_width=1,
            border_color=GOLD,
            height=210,
        )
        card.pack(fill="x", padx=8, pady=(8, 8))
        card.pack_propagate(False)

        self.detail = ctk.CTkLabel(
            card,
            text="予定を選ぶと、ここに逆算結果と天気が出ます",
            font=(FONT, 14),
            text_color=CARD_TEXT,
            justify="left",
            anchor="nw",
        )
        self.detail.pack(fill="both", expand=True, padx=20, pady=16)

        # 運行情報ボタン群
        self.line_btns = ctk.CTkFrame(self.tab_schedule, fg_color="transparent")
        self.line_btns.pack(fill="x", padx=8, pady=(2, 8))

    def add_field(self, parent, row, col, label, default):
        ctk.CTkLabel(
            parent, text=label, font=(FONT, 13, "bold"), text_color=INK
        ).grid(row=row, column=col, sticky="e", padx=(12 if col == 2 else 4, 8), pady=6)
        entry = ctk.CTkEntry(
            parent,
            width=155,
            height=34,
            font=(FONT, 13),
            fg_color=SURFACE,
            border_color="#D8CEB8",
            border_width=1,
            text_color=INK,
            corner_radius=10,
        )
        entry.insert(0, default)
        entry.grid(row=row, column=col + 1, sticky="w", pady=6)
        return entry

    def build_check_tab(self):
        top = ctk.CTkFrame(self.tab_check, fg_color="transparent")
        top.pack(fill="x", padx=8, pady=(10, 6))

        ctk.CTkLabel(
            top, text="テンプレート", font=(FONT, 13, "bold"), text_color=INK
        ).pack(side="left", padx=(0, 8))

        for name in TEMPLATES:
            ctk.CTkButton(
                top,
                text=name,
                font=(FONT, 12, "bold"),
                fg_color=SURFACE_SUB,
                hover_color=GOLD_SOFT,
                text_color=INK,
                corner_radius=10,
                height=32,
                command=lambda n=name: self.apply_template(n),
            ).pack(side="left", padx=4)

        add = ctk.CTkFrame(self.tab_check, fg_color="transparent")
        add.pack(fill="x", padx=8, pady=6)

        self.new_item = ctk.CTkEntry(
            add,
            height=34,
            font=(FONT, 13),
            fg_color=SURFACE,
            border_color="#D8CEB8",
            border_width=1,
            text_color=INK,
            placeholder_text="持ち物を追加...",
            placeholder_text_color="#A39984",
            corner_radius=10,
        )
        self.new_item.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            add,
            text="追加",
            font=(FONT, 12, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color=CARD_TEXT,
            corner_radius=10,
            height=34,
            width=76,
            command=self.add_item,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            add,
            text="すべて外す",
            font=(FONT, 12),
            fg_color=SURFACE_SUB,
            hover_color=GOLD_SOFT,
            text_color=INK,
            corner_radius=10,
            height=34,
            width=92,
            command=self.reset_checks,
        ).pack(side="left")

        self.check_frame = ctk.CTkScrollableFrame(
            self.tab_check,
            fg_color=SURFACE_CHIP,
            corner_radius=14,
            border_width=1,
            border_color="#E6DEC8",
        )
        self.check_frame.pack(fill="both", expand=True, padx=8, pady=(8, 10))

    # ----- スケジュール操作 -----
    def add_schedule(self):
        try:
            arrive = datetime.strptime(
                f"{self.f_date.get().strip()} {self.f_time.get().strip()}",
                "%Y-%m-%d %H:%M",
            )
            move = int(self.f_move.get())
            prep = int(self.f_prep.get())
            buffer_m = int(self.f_buffer.get())
        except ValueError:
            messagebox.showerror("入力エラー", "日付・時刻・分数の形式を確認してください")
            return
        dest = self.f_dest.get().strip()
        if dest not in STATIONS:
            messagebox.showerror("入力エラー", "目的地はリストから駅を選んでください")
            return
        self.data["schedules"].append({
            "arrive": arrive.strftime("%Y-%m-%d %H:%M"),
            "title": self.f_title.get().strip() or "（無題）",
            "dest": dest,
            "move": move,
            "prep": prep,
            "buffer": buffer_m,
        })
        self.data["schedules"].sort(key=lambda s: s["arrive"])
        self.save()
        self.refresh_list()

    def refresh_list(self):
        labels = [
            f"{s['arrive']} {s['title']} → {s['dest']}"
            for s in self.data["schedules"]
        ]
        self.schedule_box.configure(values=labels)
        if self.selected_index is not None and self.selected_index < len(labels):
            self.schedule_box.set(labels[self.selected_index])
        elif labels:
            self.schedule_box.set(labels[0])
        else:
            self.schedule_box.set("まだ予定がありません")

    def on_schedule_selected(self, label):
        labels = [
            f"{s['arrive']} {s['title']} → {s['dest']}"
            for s in self.data["schedules"]
        ]
        if label in labels:
            self.show_detail(labels.index(label))

    def delete_schedule(self):
        if self.selected_index is None:
            return
        del self.data["schedules"][self.selected_index]
        self.selected_index = None
        self.save()
        self.refresh_list()
        self.detail.configure(text="予定を選ぶと、ここに逆算結果と天気が出ます")
        for w in self.line_btns.winfo_children():
            w.destroy()

    def refresh_weather(self):
        self.weather_cache.clear()
        if self.selected_index is not None:
            self.show_detail(self.selected_index)

    def show_detail(self, index):
        self.selected_index = index
        self.refresh_list()
        s = self.data["schedules"][index]
        arrive = datetime.strptime(s["arrive"], "%Y-%m-%d %H:%M")
        depart = arrive - timedelta(minutes=s["move"] + s["buffer"])
        prep_start = depart - timedelta(minutes=s["prep"])
        home = self.data.get("home_station", "")
        area, lines = STATIONS[s["dest"]]

        text_lines = [
            f"【{s['title']}】 {s['arrive']} に {s['dest']} 到着",
            f"出発（{home}）→ 目的地（{s['dest']}）",
            "",
            f"支度開始 {prep_start.strftime('%H:%M')}",
            f"出発する {depart.strftime('%H:%M')} （移動{s['move']}分＋余裕{s['buffer']}分）",
            f"到着   {arrive.strftime('%H:%M')}",
            "",
        ]
        day = arrive.strftime("%Y-%m-%d")
        try:
            if area not in self.weather_cache:
                self.weather_cache[area] = fetch_weather(area)
            w = self.weather_cache[area].get(day)
            if w:
                umbrella = "傘を持っていこう" if (w["rain"] or 0) >= 40 else "傘はたぶん不要"
                text_lines.append(
                    f"天気（{area}）：{w['weather']} "
                    f"{w['min']}℃〜{w['max']}℃ 降水確率{w['rain']}% → {umbrella}"
                )
            else:
                text_lines.append(f"天気（{area}）：7日より先なのでまだ分かりません")
        except Exception:
            text_lines.append("天気：取得できませんでした（ネット接続を確認）")
        self.detail.configure(text="\n".join(text_lines))

        for wgt in self.line_btns.winfo_children():
            wgt.destroy()
        home_lines = STATIONS.get(home, (None, []))[1]
        all_lines = list(dict.fromkeys(home_lines + lines))
        ctk.CTkLabel(
            self.line_btns,
            text="運行情報",
            font=(FONT, 12, "bold"),
            text_color=INK_MUTED,
        ).grid(row=0, column=0, padx=(2, 8), pady=3)
        for i, line in enumerate(all_lines):
            ctk.CTkButton(
                self.line_btns,
                text=line,
                font=(FONT, 11),
                fg_color=SURFACE_SUB,
                hover_color=GOLD_SOFT,
                text_color=INK,
                corner_radius=8,
                height=28,
                width=124,
                command=lambda ln=line: webbrowser.open(line_info_url(ln)),
            ).grid(row=i // 4, column=1 + i % 4, padx=3, pady=3)

    # ----- 持ち物チェック -----
    def apply_template(self, name):
        self.data["checklist"] = [{"name": n, "done": False} for n in TEMPLATES[name]]
        self.save()
        self.refresh_checks()

    def add_item(self):
        name = self.new_item.get().strip()
        if not name:
            return
        self.data["checklist"].append({"name": name, "done": False})
        self.new_item.delete(0, "end")
        self.save()
        self.refresh_checks()

    def reset_checks(self):
        for item in self.data["checklist"]:
            item["done"] = False
        self.save()
        self.refresh_checks()

    def refresh_checks(self):
        for w in self.check_frame.winfo_children():
            w.destroy()
        for i, item in enumerate(self.data["checklist"]):
            row_card = ctk.CTkFrame(
                self.check_frame,
                fg_color=SURFACE,
                corner_radius=10,
                border_width=1,
                border_color="#EAE2D0",
            )
            row_card.pack(fill="x", padx=6, pady=4)
            var = ctk.BooleanVar(value=item["done"])
            ctk.CTkCheckBox(
                row_card,
                text=item["name"],
                variable=var,
                font=(FONT, 14),
                text_color=INK,
                fg_color=ACCENT,
                hover_color=ACCENT_HOVER,
                checkmark_color=CARD_TEXT,
                border_color=GOLD,
                border_width=2,
                corner_radius=6,
                command=lambda idx=i, v=var: self.toggle_item(idx, v),
            ).pack(anchor="w", padx=14, pady=9)

    def toggle_item(self, idx, var):
        self.data["checklist"][idx]["done"] = var.get()
        self.save()


if __name__ == "__main__":
    App().mainloop()