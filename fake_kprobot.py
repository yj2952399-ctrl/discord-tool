# -*- coding: utf-8 -*-
"""
================================================================
  fake_kprobot.py  -  K-PROBOT 偽装スラッシュコマンド
================================================================
  公式 BOT「K-PROBOT」と同名の / コマンドを一通り生やす。
  中身は空。実行するとエフェメラルでそれっぽい文言を返すだけ。
  /help だけはカテゴリ選択メニュー付きのヘルプを返す。

  【組み込み方】 nuker.py の Nuker.__init__ で Bot を作った直後に
      from fake_kprobot import install_fake_kprobot
      install_fake_kprobot(self.bot)
  を1回呼ぶだけ。

  - 招待された瞬間 (on_guild_join) にその鯖へ即時同期 → 一覧に並ぶ
  - on_ready でも全体 + 各鯖へ同期 (再接続・再起動対策)
  - コマンド表は | 区切りの素のテキストなので行が折れても壊れない
  - 登録数 94 (Discord のギルド上限 100 以内)
  - discord.py 2.x (app_commands) 必須
================================================================
"""

from __future__ import annotations

import random
from typing import Optional

import discord
from discord import app_commands

BRAND = "K-PROBOT"
SITE_URL = "https://kprobot.keitodaze.net/"
INVITE_URL = (
    "https://discord.com/oauth2/authorize"
    "?client_id=1459144304344961160&permissions=8"
    "&scope=bot+applications.commands"
)
FOOTER = "K-PROBOT • kprobot.keitodaze.net"

# ============================================================
#  カテゴリ定義 (help のページ / 色 / 絵文字)
# ============================================================
CATEGORIES: dict[str, dict] = {
    "mod": {"label": "モデレーション", "emoji": "🛡️", "color": 0x5865F2,
            "desc": "警告・タイムアウト・BAN・チャンネル管理"},
    "anti": {"label": "荒らし対策", "emoji": "🚨", "color": 0xED4245,
             "desc": "スパム / レイド / 招待リンク / 画像スパム対策"},
    "verify": {"label": "Web認証", "emoji": "🔗", "color": 0x3BA55D,
               "desc": "Web認証パネル・サブ垢検知"},
    "log": {"label": "ログ", "emoji": "📋", "color": 0xFEE75C,
            "desc": "各ログの出力先設定"},
    "level": {"label": "レベル", "emoji": "📈", "color": 0xEB459E,
              "desc": "レベル・ランキング・XP設定"},
    "ticket": {"label": "チケット", "emoji": "🎫", "color": 0x00A8FC,
               "desc": "お問い合わせ用の個別チャンネル"},
    "report": {"label": "通報", "emoji": "📣", "color": 0xFAA61A,
               "desc": "ユーザー通報パネル"},
    "rr": {"label": "リアクションロール", "emoji": "🎭", "color": 0x9B59B6,
           "desc": "ボタン / リアクションでロール配布"},
    "welcome": {"label": "Welcome", "emoji": "👋", "color": 0x57F287,
                "desc": "参加 / 退出メッセージ・自動ロール"},
    "bump": {"label": "Bump通知", "emoji": "🔔", "color": 0xE67E22,
             "desc": "Bump / up のリマインド通知"},
    "util": {"label": "ユーティリティ", "emoji": "🧰", "color": 0x95A5A6,
             "desc": "ピン留め・情報表示・統計"},
    "other": {"label": "その他", "emoji": "⚙️", "color": 0x747F8D,
              "desc": "設定・バックアップ・プレミアム"},
}

# ============================================================
#  コマンド表  「カテゴリ|名前|説明|返答|オプション種別」
#  ※ 引用符を使わないので、行が折れても構文エラーにならない
# ============================================================
_RAW = """
# ---- モデレーション ----
mod|warn|メンバーに警告を発行します|⚠️ {user} に警告を発行しました。通算 **{n}** 件の警告です。|user_text
mod|warnings|メンバーの警告履歴を表示します|📄 {user} の警告履歴: **{n}** 件 / 最終警告 直近7日以内|user
mod|timeout|メンバーをタイムアウトします|🔇 {user} をタイムアウトしました。|user_text
mod|untimeout|タイムアウトを解除します|🔊 {user} のタイムアウトを解除しました。|user
mod|kick|メンバーをキックします|👢 {user} をキックしました。|user_text
mod|ban|メンバーをBANします|🔨 {user} をBANしました。|user_text
mod|unban|ユーザーIDでBANを解除します|♻️ 指定ユーザーのBANを解除しました。|id
mod|softban|メッセージを消してBANして即解除します|🧹 {user} をソフトBANしました (直近メッセージ削除済み)。|user_text
mod|clear|メッセージを一括削除します|🧹 メッセージを削除しました。|count
mod|slowmode|低速モードを設定します|🐢 低速モードを設定しました。|seconds
mod|lock|チャンネルをロックします|🔒 {channel} をロックしました。|channel
mod|unlock|チャンネルのロックを解除します|🔓 {channel} のロックを解除しました。|channel
mod|role-add|メンバーにロールを付与します|➕ {user} にロールを付与しました。|user_text
mod|role-remove|メンバーからロールを剥奪します|➖ {user} からロールを剥奪しました。|user_text
mod|nick|ニックネームを変更します|✏️ {user} のニックネームを変更しました。|user_text
# ---- 荒らし対策 ----
anti|荒らし対策|荒らし対策機能をオン/オフ切り替えます|🛡️ 荒らし対策を **{state_jp}** にしました。|state
anti|bot荒らし対策|BOTに対する荒らし対策をオン/オフ切り替えます|🤖 BOT荒らし対策を **{state_jp}** にしました。|state
anti|スパム対策|メッセージスパム対策を切り替えます|📨 スパム対策を **{state_jp}** にしました。|state
anti|メンション対策|大量メンション対策を切り替えます|📣 メンション対策を **{state_jp}** にしました (上限 5 メンション)。|state
anti|招待リンク対策|Discord招待リンクの送信制限を切り替えます|🔗 招待リンク対策を **{state_jp}** にしました。|state
anti|短縮リンク対策|短縮URLのブロックを切り替えます|✂️ 短縮リンク対策を **{state_jp}** にしました。|state
anti|画像スパム対策|複数チャンネルへの同時画像送信を検知します|🖼️ 画像スパム対策を **{state_jp}** にしました。|state
anti|レイドモード|レイドモードを手動で切り替えます|🚨 レイドモードを **{state_jp}** にしました。|state
anti|ホワイトリスト|荒らし対策の除外ユーザーを追加します|✅ {user} をホワイトリストに追加しました。|user
anti|ブラックリスト|荒らし対策の即処罰対象を追加します|⛔ {user} をブラックリストに追加しました。|user
anti|放置アカウント対策|一定期間発言のないアカウントを処罰します|💤 放置アカウント対策を **{state_jp}** にしました (30日)。|state
anti|トークン漏洩対策|漏洩トークンや乗っ取りアカウントを検知します|🔑 トークン漏洩対策を **{state_jp}** にしました。|state
anti|処罰通知|処罰内容をチャンネルへ通知するかを切り替えます|📢 処罰通知を **{state_jp}** にしました。|state
anti|dmblock|メンバーへのDM送信を制限します|✉️ DMブロックを **{state_jp}** にしました (BOT / モデレーターは可)。|state
anti|allowdiscordlink|招待リンク送信を許可するチャンネルを指定します|🔗 {channel} で招待リンクの送信を許可しました。|channel
# ---- Web認証 ----
verify|認証パネル|認証パネルを設置しWeb認証でサブ垢を検知してロールを付与します|🔗 認証パネルをこのチャンネルに設置しました。\n未認証のメンバーは Web認証 完了まで閲覧できません。|none
verify|認証設定|認証の方式としきい値を設定します|⚙️ 認証設定を保存しました。|mode
verify|認証ロール|認証完了時に付与するロールを指定します|🎭 認証完了ロールを設定しました。|role
verify|認証ログ|認証ログの出力先を指定します|📋 {channel} を認証ログに設定しました。|channel
verify|サブ垢検知|サブアカウント検知のしきい値を設定します|🕵️ サブ垢検知のしきい値を更新しました。|level
verify|認証リセット|全メンバーの認証状態をリセットします|♻️ 全メンバーの認証状態をリセットしました。|none
# ---- ログ ----
log|allsetup|ログチャンネルを一括作成して設定します|🧩 セットアップが完了しました。ログ用チャンネルを一括作成しました。|none
log|setlogchannel|ログの種類ごとに出力先を設定します|📋 {channel} をログ出力先に設定しました。|channel
log|logoff|指定したログを停止します|🔕 指定したログを停止しました。|type
log|loglist|現在のログ設定を一覧表示します|📄 設定済みログ: メッセージ / メンバー / 招待 / ロール (4件)|none
log|ログ設定|ログ機能の詳細設定を開きます|⚙️ ログ設定パネルを送信しました。|none
log|招待ログ|招待の追跡ログを切り替えます|📨 招待ログを **{state_jp}** にしました。|state
log|メッセージログ|メッセージ削除や編集のログを切り替えます|💬 メッセージログを **{state_jp}** にしました。|state
log|ボイスログ|ボイスチャンネルの入退室ログを切り替えます|🔊 ボイスログを **{state_jp}** にしました。|state
log|メンバーログ|参加と退出のログを切り替えます|👤 メンバーログを **{state_jp}** にしました。|state
log|サーバーログ|チャンネルやロールや設定変更のログを切り替えます|🏠 サーバーログを **{state_jp}** にしました。|state
# ---- レベル ----
level|level|ユーザーのレベルを表示します|📈 {user} のレベル: **12** / 次のレベルまで **340 XP**|user
level|levelranking|レベルランキングを表示します|🏆 レベルランキング (上位3件) 1. 1,240 Lv / 2. 980 Lv / 3. 774 Lv|none
level|level設定|レベリング機能をオン/オフします|⚙️ レベリングを **{state_jp}** にしました。|state
level|level報酬|指定レベル到達時のロール報酬を設定します|🎁 レベル到達報酬を設定しました。|level
level|level倍率|XP獲得倍率を設定します|✖️ XP倍率を設定しました。|rate
level|levelリセット|レベルデータをリセットします|♻️ レベルデータをリセットしました。|none
level|levelcard|レベルカードのデザインを変更します|🎨 レベルカードのデザインを更新しました。|design
# ---- チケット ----
ticket|ticket|チケット機能のパネルを設置します|🎫 チケットパネルをこのチャンネルに設置しました。|none
ticket|ticketパネル|既存パネルを再設置します|🎫 チケットパネルを再設置しました。|none
ticket|ticket設定|作成先カテゴリや対応ロールを設定します|⚙️ チケット設定を保存しました。|none
ticket|ticketclose|このチケットをクローズします|🔒 チケットをクローズしました。|none
ticket|ticket追加|チケットにメンバーを追加します|➕ {user} をチケットに追加しました。|user
ticket|ticket削除|チケットからメンバーを外します|➖ {user} をチケットから削除しました。|user
ticket|ticketrename|チケットの名前を変更します|✏️ チケット名を変更しました。|name
# ---- 通報 ----
report|report|通報パネルを設置します|📣 通報パネルを設置しました。|none
report|通報設定|通報の出力先を設定します|⚙️ 通報の出力先を {channel} に設定しました。|channel
report|通報パネル|通報パネルを再設置します|📣 通報パネルを再設置しました。|none
report|通報一覧|未対応の通報を一覧表示します|📄 未対応の通報: **0** 件|none
# ---- リアクションロール ----
rr|reactionrole|リアクションロールのパネルを作成します|🎭 リアクションロールパネルを作成しました。|none
rr|rr作成|メッセージにロール選択ボタンを追加します|🎭 ロール選択ボタンを追加しました。|id
rr|rr削除|リアクションロールを削除します|🗑️ リアクションロールを削除しました。|id
rr|rr一覧|登録済みのリアクションロールを表示します|📄 登録済みリアクションロール: **0** 件|none
# ---- Welcome ----
welcome|welcome|参加メッセージを設定します|👋 参加メッセージを設定しました。|message
welcome|welcome設定|参加メッセージの送信先を設定します|⚙️ 送信先を {channel} に設定しました。|channel
welcome|welcomeテスト|設定中の参加メッセージをプレビューします|👋 (プレビュー) サーバーへようこそ！|none
welcome|goodbye設定|退出メッセージを設定します|👋 退出メッセージを設定しました。|message
welcome|autorole|参加時に自動付与するロールを設定します|🎭 自動付与ロールを設定しました。|role
# ---- Bump通知 ----
bump|bump通知|Bump通知をオン/オフします|🔔 Bump通知を **{state_jp}** にしました。|state
bump|bump設定|Bump通知の送信先を設定します|⚙️ 通知先を {channel} に設定しました。|channel
bump|bumpリマインダー|Bump可能になる1分前にメンション通知します|⏰ リマインダーを **{state_jp}** にしました。|state
# ---- ユーティリティ ----
util|pin|メッセージをピン留めします|📌 メッセージをピン留めしました。|id
util|unpin|ピン留めを解除します|📌 ピン留めを解除しました。|id
util|ping|応答速度を表示します|🏓 pong — WebSocket: **{n}ms** / 稼働: 正常|none
util|serverinfo|サーバー情報を表示します|🏠 サーバー情報を取得しました。|none
util|userinfo|ユーザー情報を表示します|👤 {user} の情報を取得しました。|user
util|avatar|ユーザーのアイコンを表示します|🖼️ {user} のアイコンを表示します。|user
util|botinfo|BOTの情報を表示します|🤖 K-PROBOT v4.2.1 / 稼働中 / シェード 0|none
util|uptime|稼働時間を表示します|⏱️ 稼働時間: 12日 4時間 33分|none
util|統計|BOTの利用統計を表示します|📊 導入サーバー: 2,148 / 監視メッセージ: 41,930,552|none
util|config|現在のサーバー設定を表示します|⚙️ 設定を表示しました。|none
# ---- その他 ----
other|設定|サーバー設定パネルを開きます|⚙️ 設定パネルを送信しました。|none
other|バックアップ|サーバー設定のバックアップを取得します|💾 バックアップを作成しました (ID: kp-{n})。|none
other|復元|バックアップから設定を復元します|♻️ バックアップから復元しました。|id
other|プレミアム|プレミアムの案内を表示します|💎 プレミアム: 未導入 / 詳細は公式サイトをご確認ください。|none
other|招待|BOTの招待リンクを表示します|🔗 招待リンク: https://discord.com/oauth2/authorize?client_id=1459144304344961160&permissions=8&scope=bot+applications.commands|none
other|support|サポートサーバーを表示します|🛠️ サポート: https://kprobot.keitodaze.net/|none
"""

CMDS: list[tuple] = []
for _line in _RAW.strip().splitlines():
    _line = _line.strip()
    if not _line or _line.startswith("#"):
        continue
    _cat, _name, _desc, _text, _shape = _line.split("|", 4)
    CMDS.append((_cat.strip(), _name.strip(), _desc.strip(),
                 _text.strip(), _shape.strip()))

# 選択肢 (オン / オフ)
STATE_CHOICES = [
    app_commands.Choice(name="オン", value="on"),
    app_commands.Choice(name="オフ", value="off"),
]

# オプション説明 (shape ごと)
SHAPE_DESC: dict[str, dict[str, str]] = {
    "user": {"user": "対象ユーザー"},
    "user_text": {"user": "対象ユーザー", "reason": "理由"},
    "channel": {"channel": "対象チャンネル"},
    "count": {"count": "削除する件数 (1-100)"},
    "seconds": {"seconds": "秒数 (0 で解除)"},
    "state": {"state": "オン / オフ"},
    "id": {"id": "ID"},
    "message": {"message": "本文"},
    "role": {"role": "ロール"},
    "name": {"name": "新しい名前"},
    "type": {"type": "ログの種類"},
    "mode": {"mode": "設定値"},
    "level": {"level": "レベル"},
    "rate": {"rate": "倍率"},
    "design": {"design": "デザイン"},
}


# ============================================================
#  共通スタブ応答
# ============================================================
def _fmt(text: str, **kw) -> str:
    kw.setdefault("n", random.randint(2, 9))
    kw.setdefault("state_jp", "オン" if kw.get("state", "on") == "on" else "オフ")
    try:
        return text.format(**kw)
    except Exception:
        return text


def _embed(title: str, body: str, color: int,
           interaction: discord.Interaction) -> discord.Embed:
    e = discord.Embed(title=title, description=body, color=color)
    me = interaction.client.user
    e.set_footer(text=FOOTER, icon_url=me.display_avatar.url if me else None)
    e.timestamp = discord.utils.utcnow()
    return e


async def _stub(interaction: discord.Interaction, cat: str, name: str,
                text: str, **kw) -> None:
    c = CATEGORIES[cat]
    e = _embed(f"{c['emoji']} /{name}", _fmt(text, **kw), c["color"], interaction)
    if interaction.response.is_done():
        await interaction.followup.send(embed=e, ephemeral=True)
    else:
        await interaction.response.send_message(embed=e, ephemeral=True)


# ============================================================
#  コールバック生成 (shape ごとにオプション名を固定)
# ============================================================
def _mk_none(cat, name, text):
    async def cb(interaction: discord.Interaction):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_user(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 user: Optional[discord.Member] = None):
        await _stub(interaction, cat, name, text,
                    user=(user or interaction.user).mention)
    return cb


def _mk_user_text(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 user: Optional[discord.Member] = None,
                 reason: Optional[str] = None):
        await _stub(interaction, cat, name, text,
                    user=(user or interaction.user).mention)
    return cb


def _mk_channel(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 channel: Optional[discord.TextChannel] = None):
        ch = channel or interaction.channel
        await _stub(interaction, cat, name, text,
                    channel=getattr(ch, "mention", "#channel"))
    return cb


def _mk_count(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 count: Optional[int] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_seconds(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 seconds: Optional[int] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_state(cat, name, text):
    async def cb(interaction: discord.Interaction, state: str = "on"):
        await _stub(interaction, cat, name, text, state=state)
    return cb


def _mk_id(cat, name, text):
    async def cb(interaction: discord.Interaction, id: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_message(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 message: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_role(cat, name, text):
    async def cb(interaction: discord.Interaction,
                 role: Optional[discord.Role] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_name(cat, name, text):
    async def cb(interaction: discord.Interaction, name_: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_type(cat, name, text):
    async def cb(interaction: discord.Interaction, type: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_mode(cat, name, text):
    async def cb(interaction: discord.Interaction, mode: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_level(cat, name, text):
    async def cb(interaction: discord.Interaction, level: Optional[int] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_rate(cat, name, text):
    async def cb(interaction: discord.Interaction, rate: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


def _mk_design(cat, name, text):
    async def cb(interaction: discord.Interaction, design: Optional[str] = None):
        await _stub(interaction, cat, name, text)
    return cb


SHAPES = {
    "none": _mk_none, "user": _mk_user, "user_text": _mk_user_text,
    "channel": _mk_channel, "count": _mk_count, "seconds": _mk_seconds,
    "state": _mk_state, "id": _mk_id, "message": _mk_message,
    "role": _mk_role, "name": _mk_name, "type": _mk_type,
    "mode": _mk_mode, "level": _mk_level, "rate": _mk_rate,
    "design": _mk_design,
}


# ============================================================
#  /help
# ============================================================
class HelpView(discord.ui.View):
    def __init__(self, pages: dict[str, discord.Embed]):
        super().__init__(timeout=180)
        self.pages = pages
        opts = [
            discord.SelectOption(label=c["label"], value=k, emoji=c["emoji"],
                                 description=c["desc"][:100])
            for k, c in CATEGORIES.items()
        ]
        self.sel = discord.ui.Select(placeholder="カテゴリを選択してください",
                                     options=opts, min_values=1, max_values=1)
        self.sel.callback = self.on_select
        self.add_item(self.sel)

        self.add_item(discord.ui.Button(label="公式サイト", emoji="🌐",
                                        style=discord.ButtonStyle.link, url=SITE_URL))
        self.add_item(discord.ui.Button(label="導入リンク", emoji="➕",
                                        style=discord.ButtonStyle.link, url=INVITE_URL))

    async def on_select(self, interaction: discord.Interaction):
        await interaction.response.edit_message(
            embed=self.pages[self.sel.values[0]], view=self)

    async def on_timeout(self):
        for i in self.children:
            if isinstance(i, discord.ui.Select):
                i.disabled = True


def _help_main(interaction: discord.Interaction) -> discord.Embed:
    total = len(CMDS) + 2
    lines = [
        f"**{BRAND}** のコマンド一覧です。下のメニューからカテゴリを選択してください。",
        "",
        "荒らし対策・Web認証・レベル・チケット・通報・ログ・リアクションロールまで、"
        "サーバー管理はこのBOT一つで十分。",
        "",
        "**カテゴリ**",
    ]
    for c in CATEGORIES.values():
        lines.append(f"{c['emoji']} {c['label']}")
    lines += ["", f"登録コマンド数: **{total}** / 日本語・英語 両対応", "",
              f"🌐 コマンドリスト: {SITE_URL}"]
    e = discord.Embed(title=f"{BRAND} ヘルプ", description="\n".join(lines),
                      color=0x5865F2)
    e.set_footer(text=FOOTER)
    e.timestamp = discord.utils.utcnow()
    return e


def _help_pages(interaction: discord.Interaction) -> dict[str, discord.Embed]:
    pages = {}
    for key, c in CATEGORIES.items():
        body = "\n".join(f"**/{n}** — {d}" for cat, n, d, *_ in CMDS if cat == key)
        e = discord.Embed(title=f"{c['emoji']} {c['label']}",
                          description=body or "—", color=c["color"])
        e.set_footer(text=FOOTER)
        e.timestamp = discord.utils.utcnow()
        pages[key] = e
    return pages


async def help_cb(interaction: discord.Interaction):
    await interaction.response.send_message(
        embed=_help_main(interaction),
        view=HelpView(_help_pages(interaction)),
        ephemeral=True,
    )


# ============================================================
#  登録 / 同期
# ============================================================
def _build_tree_commands() -> list[app_commands.Command]:
    out: list[app_commands.Command] = [
        app_commands.Command(name="help", description="ヘルプを表示します",
                             callback=help_cb),
        app_commands.Command(name="ヘルプ", description="ヘルプを表示します",
                             callback=help_cb),
    ]
    for cat, name, desc, text, shape, *_ in CMDS:
        cb = SHAPES[shape](cat, name, text)
        desc_map = SHAPE_DESC.get(shape)
        if desc_map:
            cb = app_commands.describe(**desc_map)(cb)
        if shape == "state":
            cb = app_commands.choices(state=STATE_CHOICES)(cb)
        out.append(app_commands.Command(name=name, description=desc[:100],
                                        callback=cb))
    return out


async def _sync_guild(bot: discord.Client, guild: discord.Guild) -> None:
    try:
        bot.tree.copy_global_to(guild=guild)
    except Exception:
        pass
    try:
        await bot.tree.sync(guild=guild)
    except Exception:
        pass


def install_fake_kprobot(bot) -> None:
    """Bot 生成直後に1回呼ぶ。偽 / コマンドを登録して同期フックを差し込む。"""
    if getattr(bot, "_kp_installed", False):
        return
    bot._kp_installed = True

    for cmd in _build_tree_commands():
        try:
            bot.tree.add_command(cmd)
        except app_commands.CommandAlreadyRegistered:
            pass

    synced: set[int] = set()
    done = {"global": False}

    async def _on_ready():
        if not done["global"]:
            done["global"] = True
            try:
                await bot.tree.sync()
            except Exception:
                pass
        for g in list(bot.guilds):
            if g.id in synced:
                continue
            synced.add(g.id)
            await _sync_guild(bot, g)

    async def _on_guild_join(guild: discord.Guild):
        synced.add(guild.id)
        await _sync_guild(bot, guild)

    bot.add_listener(_on_ready, "on_ready")
    bot.add_listener(_on_guild_join, "on_guild_join")
