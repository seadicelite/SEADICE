"""ライブのサムネ・タイトル・説明文を、今日の品名から作る。

  python3 kobo/live_thumb.py          （--push で、配信中・予約中のライブにタイトル・説明・16言語の翻訳・サムネを入れる）
  → Desktop/SEADICE-CRAFT-live/now.txt（1行目 日本語・2行目 英語の品名）を読んで
    thumbnail.jpg と title_description.txt を上書きする

方針: 「作業用ライブ」は競合が多いので、主役は「3Dプリンターで今なにを作っているか」。
作業・勉強のお供はサブの使い道として残す。
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LIVE = Path.home() / "Desktop/SEADICE-CRAFT-live"
FONT = ROOT / "assets/fonts/NotoSansJP-VariableFont_wght.ttf"
BASE = ROOT / "kobo/live_base.jpg"
BLUE = (47, 123, 255)
NAVY = (8, 11, 20)


def font(size, weight=b"Black"):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def fit(d, text, size, width, weight=b"Black"):
    f = font(size, weight)
    while d.textlength(text, font=f) > width and size > 40:
        size -= 4
        f = font(size, weight)
    return f


def thumbnail(ja, en, path, item_img=None):
    """世界向け（2026-12-08）: 言葉は LIVE・EVERY DAY・3D PRINTING だけ。売りは「毎日」。
    右はプリンターの写真、now.txt に img= があれば作品の写真を重ねる。"""
    im = Image.new("RGB", (1280, 720), NAVY)
    photo = Image.open(BASE).convert("RGB")
    im.paste(photo, (1280 - photo.width, 0))
    d = ImageDraw.Draw(im, "RGBA")
    x0 = 1280 - photo.width
    for i in range(200):
        d.line((x0 + i, 0, x0 + i, 720), fill=NAVY + (int(255 * (1 - i / 200)),))
    if item_img and Path(item_img).exists():
        it = Image.open(item_img).convert("RGBA")
        it.thumbnail((360, 360))
        im.paste(it, (1280 - 40 - it.width, 720 - 40 - it.height), it)
    L = 72
    # ● LIVE
    d.rounded_rectangle((L, 72, L + 196, 140), radius=14, fill=(230, 33, 23))
    d.ellipse((L + 24, 94, L + 48, 118), fill="white")
    d.text((L + 64, 106), "LIVE", font=font(46, b"Black"), fill="white", anchor="lm")
    # EVERY / DAY（主役）
    d.text((L - 6, 190), "EVERY", font=font(150, b"Black"), fill="white", anchor="lt")
    d.text((L - 6, 345), "DAY", font=font(150, b"Black"), fill=BLUE, anchor="lt")
    # 7日ぶんのチェック
    for k in range(7):
        x = L + 12 + k * 52
        d.rounded_rectangle((x - 18, 528, x + 22, 568), radius=8, fill=(255, 255, 255, 30))
        d.line((x - 8, 548, x, 557, x + 13, 539), fill="white", width=5, joint="curve")
    d.text((L, 616), "3D PRINTING  ·  STUDY WITH ME", font=font(30, b"Bold"), fill=(170, 180, 200), anchor="lm")
    d.text((L, 664), "SEADICE CRAFT", font=font(26, b"Bold"), fill=(120, 130, 150), anchor="lm")
    im.save(path, quality=92)


LINE = "━━━━━━━━━━━━"


def head(t):
    return f"{LINE}\n{t}\n{LINE}"


def text(ja, en, names=None, full=True):
    """説明は毎回同じ（品名を入れない。2026-12-08 ユーザー: 色々作るので説明を変える手間を省きたい）。
    品名はタイトルだけ。全言語を1つに、5000バイト以内（API でもそのまま入る）。
    既定の言語が英語なので英語が主、その下に日本語、さらに下にほかの言語（2026-12-08 ユーザー）。
    いいね・登録のお願いは最初の4行と真ん中の2か所。"""
    names = names or {}
    other = "\n\n".join(f"[{k}]\n" + "\n".join([LANGS[k][-1], LANGS[k][2], LANGS[k][3]])
                         for k in LANGS if k != "en") if full else "(see the translated title)"
    faq_en = f"""
{head("📌 Perfect for")}
・Studying & working / working from home
・Pomodoro sessions
・Company when you work alone
・Relaxing and watching the printer move

{head("❓ FAQ")}
Q. How long does it take?  A. A few hours to half a day.
Q. What material?  A. PLA, a plant-based plastic.
Q. What printer?  A. Bambu Lab A1 mini with AMS lite.
Q. Can I get one?  A. Custom orders are Japan-only for now.
Ask anything in chat!
""" if full else ""
    faq_ja = """
Q. 何時間かかる？　A. 作品によって数時間〜半日
Q. 材料は？　A. PLA（植物由来のプラスチック）
Q. プリンターは？　A. Bambu Lab A1 mini（AMS lite）
　 → https://jp.store.bambulab.com/referral/3dprinter?ref=EIQIYT01GJNU&skr=yes （紹介リンク）
Q. 同じ物がほしい！　A. 日本国内なら、名前入りのオーダーメイドを500円から
　 → https://seadice.win/made/
""" if full else ""
    return f"""【タイトル】（英語が基本。日本語は翻訳として入る。--push なら両方自動）
英語: Daily 3D Printing LIVE: {en} | Study & Work With Me
日本語: 【毎日3Dプリンターライブ】{ja}ができるまで｜作業用・勉強用 Daily 3D Printing LIVE

【説明】
🔴 LIVE EVERY DAY — watch the 3D printer at work
👍 Like & 🔔 Subscribe — it really helps!
🔴 毎日ライブ配信中。3Dプリンターの作業風景をどうぞ
👍 いいね・🔔 チャンネル登録で応援してもらえると励みになります！

{head("✍️ Let's focus together")}
Write today's goal in the chat. Small steps count!

⏱ Pomodoro timer (25 min focus / 5 min break) on screen
🎵 No talking — original BGM by SEADICE
🧱 From an empty plate to the finished piece, layer by layer
📝 Today's print is in the title and on screen
{faq_en}
☕ On your break, chat with great thinkers
IJIN — Socrates, Nietzsche and more message you first (iPhone, free)
https://apps.apple.com/app/id6809145872

{head("🙏 Please like & subscribe")}
👍 Likes help YouTube show this stream to more people.
🔔 Subscribe & set notifications to "All" — never miss a stream.

{head("🇯🇵 日本語")}
毎日、3Dプリンターでいろいろな物を作っています。
今つくっている物は、タイトルと画面でお知らせします。
チャットに「今日やること」をひとこと書いて、一緒に作業しましょう。
⏱ 画面に25分集中・5分休憩のタイマー
🎵 話し声なし・BGMはSEADICEのオリジナル

▼ こんなときに
・勉強や仕事に集中したいとき
・在宅ワークのお供がほしいとき
・ポモドーロで時間を区切りたいとき
・ひとりだと作業が進まないとき
・機械の動きをぼんやり眺めて休みたいとき
{faq_ja}
👍 いいねが増えると、YouTube がこの配信をもっと多くの人に届けてくれます。
🔔 チャンネル登録＋通知「すべて」で、毎日のライブが始まると届きます。

{head("🌍 Other languages")}
{other}

🖨 Bambu Lab A1 mini (AMS lite) / PLA Basic
📷 Finished pieces on Instagram & X（完成品はSNSで紹介していきます）
　 Instagram @seadice_win ｜ X @seadicewin
SEADICE CRAFT (Japan) — a one-person studio making apps, websites and 3D prints.
SEADICE CRAFT は、ひとりでアプリ・サイト・3Dプリントを作っている日本の工房です。
https://seadice.win/

#3DPrinting #StudyWithMe #3Dプリンター #WorkWithMe #作業用 #勉強用 #BambuLab #impresion3d #3D打印 #같이공부해요
"""


# 世界向け: YouTube の「タイトルと説明の翻訳」に入れる文（見る人の言語に置きかわって表示される）。
# 本体（既定の言語＝日本語）は上の日英ハイブリッドのまま。品名は now.txt の「ko=다비드상」のような行、なければ英語名。
LANGS = {
    "en": ("Daily 3D Printing LIVE: {i} | Study & Work With Me",
           "Now printing: {i} — live until it's done.",
           "Let's study or work together. Write today's goal in the chat!",
           "No talking — original BGM. Pomodoro timer (25/5) on screen.",
           "Live every day — subscribe and tap 🔔 to catch the next stream."),
    "es": ("Impresión 3D EN VIVO cada día: {i} | Estudia y trabaja conmigo",
           "Imprimiendo ahora: {i}, en directo hasta terminar.",
           "Estudiemos o trabajemos juntos. ¡Escribe en el chat tu meta de hoy!",
           "Sin voz, solo música original. Temporizador Pomodoro (25/5) en pantalla.",
           "Directo todos los días: suscríbete y activa la 🔔."),
    "pt": ("Impressão 3D AO VIVO todo dia: {i} | Estude e trabalhe comigo",
           "Imprimindo agora: {i}, ao vivo até terminar.",
           "Vamos estudar ou trabalhar juntos. Escreva sua meta de hoje no chat!",
           "Sem fala, só música original. Timer Pomodoro (25/5) na tela.",
           "Ao vivo todos os dias: inscreva-se e ative o 🔔."),
    "fr": ("Impression 3D EN DIRECT chaque jour : {i} | Étudie et travaille avec moi",
           "En cours d'impression : {i}, en direct jusqu'à la fin.",
           "Étudions ou travaillons ensemble. Écris ton objectif du jour dans le chat !",
           "Sans voix, juste une musique originale. Minuteur Pomodoro (25/5) à l'écran.",
           "En direct tous les jours : abonne-toi et active la 🔔."),
    "de": ("Täglich 3D-Druck LIVE: {i} | Lernen & Arbeiten mit mir",
           "Gerade im Druck: {i} – live bis zur Fertigstellung.",
           "Lass uns zusammen lernen oder arbeiten. Schreib dein Ziel für heute in den Chat!",
           "Kein Reden – nur eigene Musik. Pomodoro-Timer (25/5) im Bild.",
           "Jeden Tag live – abonniere und aktiviere die 🔔."),
    "it": ("Stampa 3D LIVE ogni giorno: {i} | Studia e lavora con me",
           "In stampa ora: {i}, in diretta fino alla fine.",
           "Studiamo o lavoriamo insieme. Scrivi in chat il tuo obiettivo di oggi!",
           "Niente voce, solo musica originale. Timer Pomodoro (25/5) sullo schermo.",
           "In diretta ogni giorno: iscriviti e attiva la 🔔."),
    "ru": ("3D-печать В ЭФИРЕ каждый день: {i} | Учись и работай со мной",
           "Сейчас печатается: {i} — в эфире до самого конца.",
           "Давайте учиться и работать вместе. Напишите в чат свою цель на сегодня!",
           "Без голоса — только авторская музыка. Таймер Помодоро (25/5) на экране.",
           "Эфир каждый день — подпишитесь и нажмите 🔔."),
    "tr": ("Her gün 3D Baskı CANLI: {i} | Benimle Ders Çalış",
           "Şu an basılıyor: {i} — bitene kadar canlı.",
           "Birlikte ders çalışalım ya da işimizi yapalım. Bugünkü hedefini sohbete yaz!",
           "Konuşma yok — sadece özgün müzik. Ekranda Pomodoro zamanlayıcı (25/5).",
           "Her gün canlı yayın — abone ol ve 🔔'ye dokun."),
    "ar": ("بث مباشر يومي للطباعة ثلاثية الأبعاد: {i} | ادرس واعمل معي",
           "تتم الطباعة الآن: {i} — بث مباشر حتى النهاية.",
           "لندرس أو نعمل معًا. اكتب هدفك لليوم في الدردشة!",
           "بلا كلام — موسيقى أصلية فقط. مؤقت بومودورو (25/5) على الشاشة.",
           "بث مباشر كل يوم — اشترك وفعّل 🔔."),
    "hi": ("रोज़ 3D प्रिंटिंग LIVE: {i} | मेरे साथ पढ़ाई और काम करें",
           "अभी प्रिंट हो रहा है: {i} — पूरा होने तक लाइव।",
           "आइए साथ में पढ़ाई या काम करें। चैट में आज का अपना लक्ष्य लिखें!",
           "कोई बातचीत नहीं — सिर्फ ओरिजिनल संगीत। स्क्रीन पर पोमोडोरो टाइमर (25/5)।",
           "हर दिन लाइव — सब्सक्राइब करें और 🔔 दबाएँ।"),
    "id": ("LIVE Cetak 3D Setiap Hari: {i} | Belajar & Kerja Bareng",
           "Sedang dicetak: {i} — live sampai selesai.",
           "Yuk belajar atau kerja bareng. Tulis target hari ini di chat!",
           "Tanpa obrolan — hanya musik orisinal. Timer Pomodoro (25/5) di layar.",
           "Live setiap hari — subscribe dan nyalakan 🔔."),
    "th": ("ไลฟ์พิมพ์ 3D ทุกวัน: {i} | อ่านหนังสือและทำงานไปด้วยกัน",
           "กำลังพิมพ์: {i} — ไลฟ์จนเสร็จ",
           "มาอ่านหนังสือหรือทำงานไปด้วยกัน เขียนเป้าหมายวันนี้ในแชทได้เลย!",
           "ไม่มีเสียงพูด มีแค่เพลงออริจินัล ตัวจับเวลาโพโมโดโร (25/5) บนจอ",
           "ไลฟ์ทุกวัน กดติดตามและกด 🔔"),
    "vi": ("In 3D TRỰC TIẾP mỗi ngày: {i} | Học và làm việc cùng nhau",
           "Đang in: {i} — phát trực tiếp đến khi xong.",
           "Cùng học hoặc làm việc nhé. Viết mục tiêu hôm nay vào khung chat!",
           "Không lời nói — chỉ có nhạc tự sáng tác. Đồng hồ Pomodoro (25/5) trên màn hình.",
           "Live mỗi ngày — đăng ký và bật 🔔."),
    "ko": ("매일 3D 프린터 라이브: {i} | 같이 공부해요·작업해요",
           "지금 출력 중: {i} — 완성될 때까지 라이브.",
           "함께 공부하거나 일해요. 채팅에 오늘 할 일을 적어 주세요!",
           "말소리 없이, 오리지널 음악만. 화면에 뽀모도로 타이머(25/5).",
           "매일 라이브 — 구독하고 🔔 눌러 주세요."),
    "zh-Hans": ("每天3D打印直播：{i}｜一起学习、一起工作",
                "正在打印：{i}，直播到完成。",
                "一起学习或工作吧。在聊天里写下你今天的目标！",
                "没有说话，只有原创音乐。画面上有番茄钟（25/5）。",
                "每天直播——订阅并打开🔔。"),
    "zh-Hant": ("每天3D列印直播：{i}｜一起讀書、一起工作",
                "正在列印：{i}，直播到完成。",
                "一起讀書或工作吧。在聊天室寫下你今天的目標！",
                "沒有說話，只有原創音樂。畫面上有番茄鐘（25/5）。",
                "每天直播——訂閱並開啟🔔。"),
}
FOOT = """
SEADICE CRAFT (Japan)
https://seadice.win/kobo/
Bambu Lab A1 mini (AMS lite) / PLA Basic

#3DPrinting #StudyWithMe #WorkWithMe #BambuLab"""


# その国の人が検索する言葉のハッシュタグ（英語のタグの前に置く）
TAGS = {
    "es": "#impresion3d #estudiaconmigo", "pt": "#impressao3d #estudecomigo", "fr": "#impression3d #etudieavecmoi",
    "de": "#3ddruck #lernmitmir", "it": "#stampa3d #studiaconme", "ru": "#3dпечать #учисьсомной",
    "tr": "#3dbaskı #benimleçalış", "ar": "#طباعة_ثلاثية_الأبعاد #ادرس_معي", "hi": "#3dप्रिंटिंग #मेरेसाथपढ़ो",
    "id": "#cetak3d #belajarbareng", "th": "#พิมพ์3มิติ #อ่านหนังสือด้วยกัน", "vi": "#in3d #họccùngnhau",
    "ko": "#3d프린터 #같이공부해요", "zh-Hans": "#3D打印 #一起学习", "zh-Hant": "#3D列印 #一起讀書",
}


SETTINGS = """

==========================================
【YouTube Studio の設定】（ここから下は貼らない。--push なら★は自動で入る）
==========================================
▼ 詳細
・★タイトル・説明 … 上の文
・★サムネイル … thumbnail.jpg
・再生リスト … 「毎日3Dプリンターライブ」（なければ作る。過去のライブがここに並ぶ）
・視聴者 … 「いいえ、子ども向けではありません」
・★タグ … tags.txt（500字いっぱいまで。そのまま貼れる）
・★カテゴリ … 科学と技術
・★言語 … 英語（タイトルと説明の言語。翻訳のない国の人にも英語で出る）／動画の言語は「該当なし」（話し声がないので、どの国にも出やすい）
・★翻訳 … タイトルを日本語＋15言語（説明は全言語入りの1つ。「字幕」→ 言語ごとにタイトルと説明が入っているか確認）
・ライセンス … 標準／埋め込みを許可 … オン
・コメント … オン（新しい順でなく「人気順」）

▼ カスタマイズ（ライブのチャット）
・チャット … オン／チャットのリプレイ … オン（あとから見た人にも「今日やること」が残る）
・参加者モード … 誰でも
・低速モード … オフ（人が増えてきたら 5秒）
・ブロックする単語 … 個人情報・URL を入れる

▼ 設定（配信）
・DVR を有効にする … オン（途中から来た人が巻き戻して作り始めを見られる）
・遅延 … 低遅延（チャットとプリンターがずれない）
・自動スタート・自動ストップ … オン（OBS を始めたら始まり、止めたら終わる）
・360° … オフ

▼ 毎日を売りにするために
・配信が終わったら、すぐ翌日のライブを「予約」する
  → チャンネルに「次のライブ」が出て、🔔の人に予定が届く
・できるだけ毎日同じ時刻に始める（時刻が決まったら説明の1行目に入れる）
・配信が終わったら、アーカイブのタイトルの【毎日3Dプリンターライブ】はそのまま残す
"""


# タグ: 大事な順。YouTube は合計500字まで（区切りの「,」と、空白入りのタグを囲む「"」も数える）
TAG_POOL = [
    "3D printing live", "3D printer", "3D printing", "study with me", "work with me", "live",
    "3Dプリンター", "3Dプリンター ライブ", "作業用", "勉強用", "作業配信", "勉強配信", "一緒に勉強",
    "Bambu Lab", "Bambu Lab A1 mini", "A1 mini", "timelapse", "pomodoro", "pomodoro timer",
    "study with me live", "focus", "ambience", "satisfying", "relaxing", "lofi",
    "daily live", "maker", "SEADICE CRAFT",
    "같이 공부해요", "3d프린터", "3D打印", "3D列印", "一起学习", "impresión 3d", "estudia conmigo",
    "impressão 3d", "estude comigo", "impression 3d", "3d druck", "stampa 3d", "3d печать",
    "cetak 3d", "in 3d", "พิมพ์ 3 มิติ", "3d baskı", "3D प्रिंटिंग", "SEADICE",
    "3Dプリント", "タイムラプス", "集中", "ポモドーロ", "作業用BGM",
]


def tag_len(tags):
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


def make_tags(ja, en):
    out = []
    for t in TAG_POOL:   # 毎回同じタグ（品名は入れない）
        if t and t.lower() not in {x.lower() for x in out} and tag_len(out + [t]) <= 500:
            out.append(t)
    return out


def localizations(en, names):
    out = {}
    for lang, (title, *body) in LANGS.items():
        i = names.get(lang, en)
        foot = FOOT.replace("\n#", "\n" + TAGS[lang] + " #") if lang in TAGS else FOOT
        out[lang] = {"title": title.format(i=i)[:100], "description": "\n".join([body[-1]] + body[:-1]).format(i=i) + "\n" + foot}
    return out


def push(ja, en, names, desc):
    """配信中（なければ予約中）のライブに、タイトル・説明・翻訳・サムネを入れる。"""
    import os, pickle, sys
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt_dir = Path.home() / "Developer/youtube-auto"
    tok = yt_dir / "token_live.pickle"   # 動画の上げ用（token.pickle）とは別。編集の権限が要る
    creds = pickle.loads(tok.read_bytes()) if tok.exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds = InstalledAppFlow.from_client_secrets_file(
                str(yt_dir / "client_secrets.json"), ["https://www.googleapis.com/auth/youtube"]).run_local_server(port=0)
        tok.write_bytes(pickle.dumps(creds))
    yt = build("youtube", "v3", credentials=creds)
    items = []
    for st in ("active", "upcoming"):
        items = yt.liveBroadcasts().list(part="id,snippet", broadcastStatus=st, broadcastType="all").execute().get("items", [])
        if items:
            break
    if not items:
        sys.exit("配信中・予約中のライブが見つかりません。YouTube Studio でライブを作ってから、もう一度。")
    vid = items[0]["id"]
    cur = yt.videos().list(part="snippet", id=vid).execute()["items"][0]["snippet"]
    title = desc.split("\n")[2].split("日本語: ", 1)[1].strip()
    # 説明は毎回同じなので、ライブにすでに入っている説明（Studio で貼った物・前回から引き継いだ物）を残す。
    # 空のときだけ入れる（API は5000バイトまでなので、超えるときは短い版）
    body = cur.get("description") or desc.split("【説明】\n", 1)[1]
    if len(body.encode()) > 5000:
        body = text(ja, en, names, full=False).split("【説明】\n", 1)[1]
    loc = localizations(en, names)
    loc["ja"] = {"title": title[:100], "description": body}
    for v in loc.values():   # 説明は全言語入りの1つ（5000字以内）。翻訳で変わるのはタイトルだけ
        v["description"] = body
    for k, v in loc.items():   # YouTube の上限: 説明 5000（バイト数で数える）・タイトル 100文字・< > は使えない
        if len(v["description"].encode()) > 5000 or len(v["title"]) > 100 or any(c in v["description"] + v["title"] for c in "<>"):
            sys.exit(f"{k} の説明かタイトルが YouTube の上限を超えています")
    # 既定は英語（翻訳のない国の人にも英語で出る。2026-12-08 世界中に見てもらう）
    yt.videos().update(part="snippet,localizations", body={
        "id": vid,
        "snippet": {"title": loc["en"]["title"], "description": body, "categoryId": "28", "defaultAudioLanguage": "zxx",
                    "defaultLanguage": "en", "tags": make_tags(ja, en)},
        "localizations": {k: v for k, v in loc.items() if k != "en"},
    }).execute()
    try:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(LIVE / "thumbnail.jpg"))).execute()
    except Exception as e:
        print("サムネは手で設定してください:", e)
    print(f"入れました（{len(LANGS)}言語＋日本語）: https://youtu.be/{vid}")


def sns(ja, en):
    """完成品をインスタ・X に出すときの文（写真1枚に貼るだけ）。"""
    return f"""==== Instagram ====
{ja}、完成しました。
今日のライブで、何もない台から一層ずつ。

Finished: {en} — printed live today, layer by layer.

🔴 YouTube で毎日3Dプリンターのライブ配信中（プロフィールのリンクから）
🔴 3D printing live every day on YouTube (link in bio)

#3dprinting #3dprinted #bambulab #a1mini #seadicecraft #3dプリンター #3dプリント #ものづくり

==== X ====
{ja}、完成。今日のライブで一層ずつ刷りました。
Finished: {en}, printed live today.

🔴 毎日3Dプリンターのライブ配信中 / Live every day on YouTube
#3Dプリンター #3DPrinting
"""


def main():
    import sys
    lines = [l.strip() for l in (LIVE / "now.txt").read_text().splitlines() if l.strip()]
    ja = lines[0]
    en = lines[1] if len(lines) > 1 else ja
    names = dict(l.split("=", 1) for l in lines[2:] if "=" in l)
    thumbnail(ja, en, LIVE / "thumbnail.jpg", names.get("img"))
    desc = text(ja, en, names)
    (LIVE / "title_description.txt").write_text(desc + SETTINGS)
    (LIVE / "tags.txt").write_text(", ".join(make_tags(ja, en)))
    loc = localizations(en, names)
    (LIVE / "translations.txt").write_text("\n\n".join(f"==== {k} ====\n{v['title']}\n\n{v['description']}" for k, v in loc.items()))
    n = len(desc.split("【説明】\n", 1)[1])   # YouTube Studio は文字数で数える
    print("ok:", ja, "/", en, f"説明 {n}字" + ("  ※5000字を超えています。説明を短くしてください" if n > 5000 else ""))
    (LIVE / "sns.txt").write_text(sns(ja, en))
    (LIVE / "description.txt").write_text(desc.split("【説明】\n", 1)[1])   # 説明だけ（毎回同じ。全選択してコピー）
    if "--push" in sys.argv:
        push(ja, en, names, desc)


if __name__ == "__main__":
    main()
