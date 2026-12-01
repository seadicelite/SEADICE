# アプリ（金曜）

## 目的
アプリ紹介ページから App Store へ人が行き（ct=seadice）、アプリ自体も目的に沿って良くなっていく状態にする。11月中に Google Play で1本を公開する（11月の目標、2026-11-02）ための材料を出す。アプリは事業の柱なので、売上と課金した人の数（CLAUDE.md の見る数字4）に効くかも見る。

## この分野のルール
docs/flutter-app.md（アプリ本体）、docs/app-publish.md（アプリ紹介ページ・審査通過時の手順）

## ルールを良くする（毎回1つ問う）
ページを直すだけでなく、その下にあるルールもユーザーのために良くしていく。
- このルールは、ユーザーの悩みの解決に効いているか（効いていない・古い・足りないルールはないか）
- 今回の点検で見つかった問題は、ルールがなかった・あいまいだったせいではないか（同じ問題が二度出たら、ルールで防ぐ）
- 守る手間がかかるだけで、ユーザーのためになっていないルールはないか

### ルールの次にやること
2. 「良いアプリの基準」4つで、公開済みアプリを1本ずつ見る手順を /improve-app に足す（手元の作業で。/improve-app はこのリポジトリになく、クラウドからは変えられない。2026-10-30 確認）

### ルールの変更履歴
- 2026-11-15: 4.3(a) が10-14 から6本続いている（Extended Review の警告つき）。原因はアプリ1本ずつでなくアカウント全体（公開51本、手元119プロジェクトのうち73個が main.dart 1ファイル）と見た。新規を止める案も出したが、ユーザー決定で「既存アプリを改善しながら新規も出す」。flutter-app.md の「本数」の次に新規の4条件（小さいアプリで出さない・言い回しと並びを書き写さない・4.3の月は新規を出さない・別アカウントなし）を足し、appstore-review にアカウント全体の見方を足した
- 2026-11-13: 設定の「App Storeで評価する」の決まりが、flutter-app.md（write-review の URL を開く）と flutter-howto.md・flutter-app.md の設定の並び（requestReview() を呼んでよい）で食い違っていた。AIBOU のブランド役の点検で見つかった。Apple の規定に合う「URL を開く・ID が決まるまで隠す」にそろえた
- 2026-11-10: 起動画面をユーザーの希望で「地の色の無地＋下にサイコロのマーク＋SEADICE（全アプリ共通の青 #2F7BFF）」に変更。scripts/apply_app_splash.py を作り、新規と改修するアプリで必ず当てる（一斉の再申請はしない）。試しに yofukashi-quest（未公開）に当てた
- 2026-11-10: 起動画面が白いままのアプリが15本あった（flutter_native_splash 未設定）。14本の storyboard を地の色に直し、flutter-app.md「起動画面」に申請前の確認を足した。trade-english-word/appbuild は地の色が不明で未対応
- 2026-11-10: ユーザーの指示「ターゲットを決めて、脳科学マーケでデザイン・色・機能を決める」。全アプリ共通だったダーク固定・アクセント `#00FFD1` をやめ、flutter-app.md に「ターゲット票（TARGET.md）」、neuro.md に「ターゲットから決める」の表を足した。neuro・experience・design 役と /improve-app を票に合わせた
- 2026-11-10: 5.1.2(i)（App Privacy にトラッキングの古い申告が残る）が2回目（LUCK UNLUCK・本音診断）になったので、flutter-app.md の出力ルールに「提出前に App Privacy の取り残しを確かめる・トラッキングは常に空」を足した


古い記録は [log/apps.md](log/apps.md)。
## 良い状態
- 公開済みアプリ（p/released-apps.json）のページは「App Storeで見る」ボタンつき（`?ct=seadice`）、未公開は noindex
- 公開済みアプリのページに「もとになった研究」欄（EVIDENCEシリーズ）がある
- プライバシーポリシーがあり、アプリ一覧 p/apps/ と食い違いがない

## 点検
- released-apps.json にあるのに、ページが「近日公開」「準備中」のまま・App Store リンクがない（空の cta-box に注意）・ct がないもの
- 「もとになった研究」欄がないアプリ（欄は紐づく研究があるものだけに付ける。ないのが普通なので、件数は数字として記録するだけで、直すのは `/evidence {appId}` で候補に挙がったものだけ）
- p/privacy/{appId}/ がないアプリ、および p/privacy/index.html・アプリページのフッターが指す /privacy/…/ の実在
- 公開済みなのに released-apps.json・アプリページがないアプリ（手元の各アプリの Bundle ID を iTunes Lookup で引く。check_released_apps.py はページのあるアプリしか探さない）。手元でしか見られないのでクラウドの点検では対象外、手元で /improve-app したときに確かめる
- アプリが共有するURL（多くは seadice.win/apps/{appId}/）が200か301で着くか
- 設定画面から届いた要望・不具合（Firestore `feedback`、source が `{appId}` / `{appId}-bug`）を週1回読む。書き込み専用でルーティンからは読めないので、Firebase コンソールで人が見る（manual.md）。不具合はそのアプリの次にやることの先頭へ（2026-10-27）

## すぐ直してよいこと
- ct の付け忘れ、App Store リンクの追加（released-apps.json に ID があるもの）、プライバシーへのリンク切れ

## 判断が必要なこと（次にやることに書く）
- アプリ本体の改善（アプリは別フォルダ ~/Developer/{ジャンル}系/ にあり、クラウドからは変更できない。改善案を書き、手元で /improve-app する）
- アプリページの削除・統合

## 次にやること

1. **感情の天気予報（mood-forecast）1.1.0 が審査を通ったら**（2026-11-29）: ipa は 1.1.0+2 で書き出し済み（提出文は mood-forecast/APPSTORE_SUBMISSION.md、App Privacy の変更も）。SNS画像は design/sns/mood-forecast-x.png・-insta.png。点検役4つの指摘を取り入れた（悪い日はお願いを出さない・相談先・記録済み表示・言葉と色・文字12px以上・出典の言い過ぎ4件）。棄却1: 12日目の文でのレビュー案内（5.6.1の懸念）は docs/flutter-app.md の決まりどおり残した。AIの傾向分析（返事が途中で切れてJSONがそのまま出る不具合、11-17・11-20の報告）を、端末内で記録から出す「今日の予報」「崩れやすいパターン」「今日やってみること」に置き換えた。①p/privacy/mood-forecast/ は版ごとの書き方に直し済み（未デプロイ。1.1.0 提出と同時に出す）②p/tools/mood-forecast/ の「AI」7か所と released-apps.json・アプリ一覧の説明を、通信なしの予報に書き換える③2026-11-29 時点で App Store のページが404・lookup 0件。販売停止か配信地域の設定を App Store Connect で確かめる（共有リンクはサイトの /tools/mood-forecast/ にしてある）
1. **claude-proxy（~/Developer/hiragana-ai-worker）に App Check かアプリ名の照合を入れる**（2026-11-15 security 役、ブラック心理学の点検で）: 1日3回の上限は端末の SharedPreferences だけで、再インストールや中継サーバーへの直接 POST で越えられる。サーバー側は IP あたり1分30回だけで、CORS は `*`。AIを残す全アプリに効くので1本ずつでなく中継側で。あわせてエラー時に `e.message` をそのまま返している所を固定の文言にする
1. **ブラック心理学の初回起動を「最初の一歩」にする**（2026-11-15）: まだ「ようこそ」のダイアログ（`onboarding_shown`）のまま。最初の画面で仕草を1つ選んで結果まで行ける形に。相性診断の0〜100点をやめるかもユーザーに確かめる
1. **LIFE is RPG ドット調版（1.2.0予定）をリリースするとき**（2026-11-12 critic 役）: ①p/privacy/lifeisrpg/ の「Google Fonts を読み込む」を消す（書体は同梱にした）②Web版 p/lifeisrpg/ を作り直すか決める（作り直すと DotGothic16＋NotoSansJP で重い。作らないならアプリと見た目がずれる）③シミュで動かしたので ipa 前に flutter clean
1. **スーパーの野菜の目利き（写真で「どちらが新鮮？」）は新規アプリにしない**（2026-11-12 market・business・appstore-review・brand）: 野菜まるごと検定と同じ型で 4.3 の見込み高、払う人も見当たらない（同分野は評価0〜2件）。順番は ①サイトに10品目の read ページ（自分で買って0・3・7日目に同条件で撮った写真＋出典＋5問）②Search Console と ct=seadice の数字が出たら、1.2.3 提出後の野菜まるごと検定に「スーパーで選ぶ」モードと季節パック（買い切り160円／全部480円、サブスクにしない）。名前は「新鮮」に絞り「美味しい・甘い」は言い切らない。見分け方は 鮮度（出典あり）／美味しさ（品目ごとに確認）／経験則（未確認と書く）の3段で、既存の「新鮮な野菜の選び方」カテゴリにも出典を付け source-check に通す。（README は直した）。同日、ユーザーの方針で買う人（内部の票では主婦）向けに育てると決め、設計は yasai_kentei/TARGET.md・DESIGN.md。順番: 1.2.3 提出 → 1.3.0（売り場カード・選ぶ/覚える/設定・ライト固定・ウィジェット。名前は変えない）→ 数字を見て名前・課金
1. **いきみチェックの Apple Watch 版は、最初の100人の声を見てから**（2026-11-11 platform 役）: レビュー・要望に「画面を点けたままがつらい」「ウォッチで」が出たら着手。設計は ~/Developer/女性の健康系/pelvic_guide/DESIGN.md「端末・面」
1. **設定の「App Storeで評価する」が `requestReview()` を呼んでいるアプリを直す**（2026-11-11 neuro 役）: Apple の規定でボタンからは呼ばない（押しても何も起きないことがある）。`grep -rn "requestReview" ~/Developer --include=*.dart` で設定のボタンを探し、write-review の URL（`https://apps.apple.com/app/id{ID}?action=write-review`）に変える。改修のついでに、広める・評価してもらう仕組みの4つもそろえる
1. **docs/neuro.md に「レビューの頼み方」の行を足す**（2026-11-11 neuro 役）: Burtch ほか 2018（見返りで件数は増えるが短くなる）・Rains 2013（反発のメタ分析）・Hu ほか 2009（J字型の分布）を source-check に通してから
1. **提出文の見出し「【安心して使える】」を事実の見出しに直す**（2026-11-11 brand 役）: kiroku-nou-training・attachment_style・body_language_scan・yosegaki_maker・saiencer の APPSTORE_SUBMISSION.md。CLAUDE.md の「安心・安全は掲げない、行動で示す」に反する。次のアップデートのついでに「登録なし・端末の中だけ」などへ
1. **女性の健康の分野を広げるのは、いきみチェックの最初の100人の反応を見てから**（2026-11-11 brand 役）: レビューと要望（週1で読む）を見て、悩み→メディア→アプリの順でメディア（記事・印刷シート）を先に考える
1. **恋のしぐさノート 1.2.0 が審査を通ったら**（2026-11-11）: p/tools/body-language-scan/ の名前・説明を恋愛中心に、released-apps.json の名前。その後に「同じ練習10問を友だちに送るリンク」（seadice.win の静的ページ、作る前に security・critic）とウィジェット（小1種「次に見ること」、名前を出さない）、1.3 で課金（パック・記録の無制限）

1. **テス活ログ 1.1.0 が審査を通ったら、サイトの紹介ページを直す**（2026-11-10）: p/tools/tesukatsu-log/ の description・本文の「AIが次の一歩を提案」「増やす」を、ふりかえり・次の一歩・端末の中だけ・研究でわかっていること、に。released-apps.json の名前「テス活」も App Store の名前と合わせるか確かめる
- LUCK UNLUCK のウィジェットは 2026-11-06 に widget 役が 1.0(2) に実装済み（ホーム中・小、ロック画面の円形、Control）。残り: 実機での配置確認、課金を入れるときに大（棚）。拡張機能の版は pbxproj に固定なので、版を上げるたびに LuckWidget の MARKETING_VERSION・CURRENT_PROJECT_VERSION も合わせる
- 公開中なのにサイトに載っていないアプリを見つける点検を作る: 各アプリのフォルダの Bundle ID（ios/Runner.xcodeproj の PRODUCT_BUNDLE_IDENTIFIER）を集めて iTunes Lookup に当て、released-apps.json にないものを出す。`check_released_apps.py` は nlp-lab を拾えなかった（11-05 のニートクエスト100・11-06 のNLPラボで同じ問題が2回）
1. **check_all_apps.py の結果を直す**（2026-11-11 初回）: サイトに載っていない公開中アプリ3本（IJIN の紹介ページ /tools/tetsujin-friends/、hiragana-japanese と ピラミッド型タスク管理 が released-apps.json にない）、released-apps.json にあるが App Store にない4本（danshari-app3・mood-forecast・procrastination-type・yumetoki）。登録を外す・ページを足すのは公開範囲なのでユーザーに確かめてから
1. **独学スケジュールメーカー 1.1.0 が審査を通ったら、サイトとメディアからAIの表記を外す**（2026-11-05）: p/tools/dokugaku-schedule/（description・og・JSON-LD・ラベル「AI Planning」・リード・特徴「AIが計画を組む」）を、目次の撮影は端末内で読み取り・章の数や貼り付けでも作れる・休む曜日と調整日・残りを組み直す、に。サポートURL（/apps/dokugaku-schedule/ はこのページへ飛ぶ）なので審査員も見る。p/apps/index.html（build_apps_page.py）と dokugaku.seadice.win/apps/dokugaku-schedule/ と記事6本の紹介文も。プライバシーポリシーは版ごとの書き方にしたので触らなくてよい
1. **心配の答え合わせ（worry-check）が審査を通ったら**（2026-10-20）: check_released_apps.py → build_apps_page.py（noindex が外れる）、p/sitemap.xml に /tools/worry-check/ と /privacy/worry-check/、p/llms.txt に1行、p/tools/worry-check/ の「近日公開」を「App Storeで見る」（?ct=seadice）に。悩みの科学（seadice-media の media/research.json の apps）に1件足し、research.seadice.win/apps/worry-check/ を作る（アプリの設定画面はこのページが200を返すときだけリンクを出す作り）。記事は stop-ruminating-after-bad-day-research に付ける。EVIDENCE に LaFreniere & Newman 2020・Schwob & Newman 2026 を /evidence-topics で足してから `/evidence worry-check`
- （保留中: 2026-10-20 に 4.3(a) で却下され放置。再開するときだけ）無事ボタン（buji-button）が審査を通ったら、メディア側の相互送客を設定する: `seadice-media/media/oya.json` の `apps` に1件（id buji-button / name 無事ボタン / appStoreId / icon /img/apps/buji-button.webp（128px）/ articles: parent-living-alone-found-late, parent-living-apart-call-visit-frequency, parent-living-alone-isolation-health / theme: 離れて暮らす親の見守り・孤立の記事だけ。認知症・運転・介護費用には付けない）→ `python3 media/build.py oya`。BOHAN にも同じく `media/bohan.json` の `apps` に1件（articles: disaster-evacuation-crime-myth-research / theme: 災害の後・避難の記事だけ）→ `python3 media/build.py bohan`。アプリは oya・bohan の /apps/buji-button/ がそれぞれ200を返したときだけリンクを出す作りなので、ページができれば再申請なしでリンクが出る（2026-10-17。審査前に作らなかったのは、oya に別作業の未コミット変更があったため）
1. **通知de人生改善の保留テーマ**（2026-10-14）: 笑う・40秒の休憩・朝の光・つながる・思い出す・ふれる。研究が1本だけか、届くと嬉しいが弱い。EVIDENCE にメタ分析か複数の比較試験を足せたら（/evidence-topics）、テーマに入れる。「思い出す」「お風呂」の時間を決めた通知はもう作れる
1. **通知de人生改善 1.1.0 が審査を通ったら、サイトを新しい名前と中身に合わせる**（2026-10-14）: p/tools/notify-mindfulness/ の見出し・説明・FAQ・JSON-LD を「7テーマ（呼吸・姿勢・目標・感謝と親切・好きな曲・未来の自分・1分の筋トレ）、どれも届いたらすぐできる、テーマごとに届く時刻、通知から始めるまでの時間の記録」に、p/privacy/notify-mindfulness/ に記録（気分・目標と1歩・ありがとう帳・未来ノート、端末内のみ）を、released-apps.json・アプリ一覧・llms.txt の名前を「通知de人生改善」に。EVIDENCE の practice.json で「姿勢と自信」をアプリにも向けるか（今は /tools/shisei-reset/）を決める。「もとになった研究」欄は `/evidence notify-mindfulness`（アプリの研究タブと同じ assets/research.json の研究から）。アイコンは1.1.0で「ベルから芽・上向きの矢印」（元絵 ~/Developer/Images/jinsei.png）に変えたので、サイトのアイコン（p/icons/apps/ の notify-mindfulness）も build_apps_page で取り直すか、元絵から作り直す。/tools/shisei-reset/ からこのアプリへ案内する
1. **HSPナビ 1.1.0 が審査を通ったら、サイトとメディアからAIの表記を外す**（2026-10-14）: p/tools/hsp-relationship-check/ の title・description・og・JSON-LD・ラベル「Relationship AI」・説明文・特徴02（AIがHSP視点で分析→気持ちの整理）・特徴05（AI相談は1日3回→通信なし）、p/apps/index.html の説明（build_apps_page.py で作り直し）、seadice-media の media/research.json の HSPナビの catch（「人間関係の悩みのAI相談」→「タップで気持ちの整理」）。プライバシーポリシーは版ごとの書き方にしてあるので触らなくてよい
1. **AIに文章を送る公開済みアプリ66本は、改修のついでに1本ずつAIを外す**（2026-10-14、ユーザー判断。一括ではやらない）: 方針は「まずAPIなしで利用者を増やす」。AIの機能は通信なしの道具に置き換える（見本: HSPナビ 1.1.0 の「気持ちの整理」）。外したら同じ作業でプライバシーポリシー（版ごとの書き方）・提出文書・審査通過後にサイトとメディアの紹介文も直す。残り: `grep -rl claude-proxy ~/Developer --include=main.dart | grep -v /build/`
1. **IJIN（旧 哲人フレンド）1.2.0 が審査を通ったら、名前をサイトとメディアでそろえる**（2026-10-17）: p/released-apps.json（check_released_apps.py が拾う）→ build_apps_page.py、p/privacy/tetsujin-friends/ と p/privacy/index.html、seadice-media の media/tetsugaku.json の apps[].name と .claude/commands/tetsugaku.md → build.py tetsugaku（seadice-media は他の作業の未コミット変更があるので自分のファイルだけコミット）。URL・Bundle ID は tetsujin-friends のまま。アイコンも新しくなる（~/Developer/Images/ijin.png）ので、メディアの sites/tetsugaku/img/apps/tetsujin-friends.webp（128px）とアプリ一覧のアイコンも差し替える
1. **夢とき（yumetoki）の日付キーを2桁にそろえる**（2026-10-14）: `${now.year}${now.month}${now.day}` のままで、1月11日と11月1日が同じキーになる。次の改修のついでに（古いキーの掃除も一緒に）。MBTIコンパスは 1.1.0 で回数制限ごと消えた
1. **推理ノート（holmes-deduction）1.1.0 が審査を通ったら、サイトのアプリページからAIの表記を外す**（2026-11-08）: 1.1.0 で Claude API を撤去し、通信なしの「今日の事件」30件（手がかり→4択→自信3段→決め手当て、1日1件解放、neuro 役の設計）と「推理ノート」（見たこと→説明2つ以上→確かめ方→あとで答え合わせ）に置き換えた。p/tools/holmes-deduction/ の description・og・JSON-LD・リード・特徴01/02・注記（「AI採点」）を新しい中身に、build_apps_page.py で一覧の説明も。プライバシーポリシーは版ごとの書き方にしたので触らなくてよい。事件は30件なので、遊ばれていれば足す（lib/cases.dart）。英語の掲載（名前・説明に「AI」が残る）と英語の画面は後回し（2026-11-08 ユーザー判断）。書き直し案は holmes-deduction/APPSTORE_SUBMISSION_EN.md
1. **MBTIコンパス 1.1.0 が審査を通ったら、サイトのアプリページからAIの表記を外す**（2026-11-06）: 1.1.0 で Claude API を撤去し、相性の解説を4軸から端末内で組み立てる形に（課金は入れない、ユーザー判断）。p/tools/mbti-compass/ の description・リード・特徴「AIによる解説」を「どの軸が近いか・場面ごとの解説・通信なしで何度でも・相性を送れる」に、JSON-LD と FAQ（なければ足す）も。EVIDENCE の MBTI 記事（/evidence/personality/personality-mbti-types/）へのリンクを置き、「測定」の言い方をやめる。build_apps_page.py で一覧の説明も。プライバシーポリシーは版ごとの書き方にしたので触らなくてよい。残り: アプリ名の「性格診断」を変えるか（ユーザー判断）
1. **HSPナビ 1.1.0 が審査を通ったら、EVIDENCEシリーズに入れるか決める**（2026-10-14）: 悩みの科学のHSPの記事ができたので `/evidence hsp-relationship-check` で「もとになった研究」欄を作れる。ただしセルフチェックは自作の質問なので、欄に書けるのは「3つの面の分け方は髙橋（2016）にならった」までで、尺度そのものを研究にもとづくとは書かない。HSP-J10 の許諾が取れて差し替えた後のほうが筋がよい
1. **HSPナビ: 作者の許諾が届いたら、セルフチェックを HSP-J10 に差し替える**（2026-10-14）: 10問・7件法・平均点、日本の成人1,626人の平均 4.24（SD 0.96）とくらべる位置と3つの面の点を出す。3群の区切り（HSP-J10）は論文で未確認なので使わない。依頼文は ~/Developer/心理学系/hsp-relationship-check/PERMISSION_REQUEST.md。許諾がとれたらサイトの /diagnosis/ にも同じチェックを置く（「HSP 診断」は悩みの検索語として大きい）
1. **愛着スタイル診断 1.1.0 が審査を通ったら、サイトのアプリページを中身に合わせる**（2026-10-13）: p/tools/attachment-style/ の「16問・5段階」「AIが結果を解説」「AI相談」「AI解説・AI相談を使うと…送られます」を、ECR-RS 日本語版9問・相手を選ぶ・日本の成人の平均とくらべる・端末内で完結（AIなし）に書き換え、JSON-LD の説明も直す。「もとになった研究」欄は `/evidence attachment-style`（古村2016・Fraley2011/2015・Bretaña2022。アプリの「学ぶ」タブと同じ）で EVIDENCE シリーズへ。p/llms.txt に1行あれば同じく直す
1. **コードが見つからないアプリのプライバシーポリシー171件を整理する**（2026-10-13、判断が必要）: AdMob や Claude API の記載があるのに、~/Developer にそのアプリのコード（_appId が一致するもの）がない。多くは未公開・削除済みのアプリと思われる。p/released-apps.json と App Store の公開状況を照らし、公開していないものは削除（410）か noindex か決める。公開中なのにコードがないものは、ストアの App Privacy と食い違っていないか確かめる
1. **プライバシーポリシーに任意のフィードバック送信（Firebase）が書かれていないアプリが多い**（2026-10-13）: ほぼ全アプリが設定画面から Firestore に文章を送るが、多くのポリシーは「端末内にのみ保存」としか書いていない。愛着スタイル診断・好奇心診断などで使った「2. 送信する情報」の段落を、コードに _feedbackUrl があるアプリへ足す
1. **Life's RPG 2.0（保留・優先度低。ユーザーの関心が薄い、2026-10-13）**: 11月の ct=seadice の数字で、作り直すか公開をやめるかを決めるまで手を付けない。検討した案: ユーザー本人も「使いにくい」。まずシンプルなタスクアプリとして使いやすいことが先。案＝自分で決める「大ボス」（大きな目標。HP＝何日ぶん勝てば倒せるか）＋毎日のピラミッド（大1・中3・小5の9枠まで、てっぺん＝今日のボス。倒すと大ボスに1ダメージ、全部済ませなくてもボスを倒せば勝ち）＋「毎日」くり返し（小の枠）。下メニューは「きょう」「きろく」。外すもの＝目標・クエスト・デイリー・NOT TO DO・体調管理・コイン・ショップ・能力・フロア・BGM（レベル・XPは引き継ぐ）。さわれる試作: https://claude.ai/artifact/Ft9ySMGuq7vtvctkHZELem 。1.1.2（寄付リンク削除）は先に申請してよい
1. **やめラボ 1.1.0 が審査を通ったら、サイトのページを作り替えに合わせる**: 1.1.0 で「10の対象から選ぶ」から「やめたいことを自分の言葉で書く」アプリに変わった。p/tools/yame-lab/ の見出し・説明・stat（「10の対象」→「何でも書ける」）・FAQ・JSON-LD、p/llms.txt の1行を「やめたいことを書く → やめる／まず減らすを選ぶ → 対処法を1つ試す → 記録 → 1週間ごとのふりかえりでやり方を変える」に書き換え、1.1.0 で増えた機能（「衝動が来た」タイマー、代わりにすること・「もし〜なら」・効いた置き換え、量のグラフと減らせた量、自分のパターン、昨日以前の記録、やめたい理由、CSVの書き出し、参考にした論文10本の画面）を足す。「もとになった研究」の1件目の機能名を「対処法『衝動サーフィン』」から「衝動が来たのタイマー」に、置き換えの研究（Moritz 2022 など、アプリの論文画面と同じ文）を1件足す（2026-10-13）
1. **ビッグファイブ診断 1.1.0 が審査を通ったら、サイトのアプリページを中身に合わせる**: p/tools/honshitsu-type/ の「20問」「情緒安定性」「誠実性」「AIが本質タイプを生成」を、TIPI-J 10問・年代別の平均とくらべる・AIは任意、に書き換え、「もとになった研究」欄（小塩2012・川本2015・Roberts2006/2017・Soto2019、アプリの「研究」タブと同じ5件）を足して EVIDENCE シリーズへ。/diagnosis/bigfive-tipi/ と相互リンク。App Store Connect のサポートURLが寄付ページ（/support/）なので /about/ に変える（2026-10-13）
1. **エニアグラム 1.1.0 が審査を通ったら、サイトのAI表記を外す**: p/tools/enneagram/（タイトル「〜AI」・説明・FAQ「Claude API に送信」・特徴の「AIが解説」）と p/privacy/enneagram/（Claude API への送信）を、通信なし・要望フォームだけ送信、に書き換える。p/released-apps.json の名前も。公開中の 1.0.2 はまだ API を使うので、それまでは触らない（2026-10-13）
1. **EVIDENCE のデータを neuro 役の案に合わせる（ユーザー判断待ち、2026-11-06）**: ①1枚目の段階名「結論」なのに疑問文の516枚のラベルを直す（段階名は問い・調べたこと・わかったこと・まだわからないことの4つへ寄せる）②1枚目が断定文の説（例「雨の日はみんな気分が沈む」）約27件を「？」付きの問いに（ウィジェット・通知で説だけがくり返し目に入ると本当らしく感じる錯覚を避ける）③クイズのない575件に q・correct・wrong を足す（思い出す練習に出せるのは今555件だけ）。どれも p/apps/evidence/data/topics.json の書き換えで、evidence.md の「既存トピックの結論の書き換え」に当たるので先に確認する
1. **EVIDENCE の稼ぎ方を、中身でなく機能で考える**（2026-11-06）: 1.5.0 のパック課金はやめて全トピック無料に戻した。課金を入れるなら、続けて使う人向けの機能（着せ替えの追加・ウィジェットの種類・復習クイズの記録など）にするかを、次の版の前に `business` で見る。撤去したコードの控えは evidence/drafts/billing-1.5.0/（購入・復元の部分は流用できる）。p/apps/evidence/data/access.json は公開中のアプリが読まないので、方針が決まったら消してよい
1. **ほかの公開済みアプリにも寄付ページ（seadice.win/support/）へのリンクが残っている**（2026-10-13 に判明、~/Developer 配下の72本の lib/main.dart。`grep -rl "seadice.win/support" --include='*.dart' ~/Developer | grep -v /build/`）。審査 3.1.1 の却下例があるので、各アプリを次に改修するときに必ず外す（docs/flutter-app.md の決まり）。Life's RPG は 1.1.2 で済み。改修のついでに share_plus 11 の新APIと Deployment Target 15.0（Podfile の post_install も）も確かめる
2. **カスタマイズを他のアプリにも**: ユーザーは「デザイン・カラー・機能のオン/オフを自分で変えられるアプリ」を強く好む（2026-10-13）。EVIDENCE の lib/customize.dart を型にして、次に改修する公開済みアプリから入れる
3. **Google Play 候補の判断材料**: 公開済みアプリごとに、App Store アナリティクスの ct=seadice の数字を記録する表を作る（数字はユーザーから受け取る）
4. **p/tools/tetsujin-chat/ を削除して 301 にする（判断が必要、manual.md に記載）**（2026-10-16 点検）: 同じアプリ（哲人フレンド、released-apps.json の tetsujin-friends）の旧ページで、noindex・「準備中」のまま・App Store リンクなし・sitemap と他ページからのリンクなし。公開側の /tools/tetsujin-friends/ と /apps/tetsujin-friends/ はすでに tetsugaku.seadice.win へ rewrite 済み
5. **公開済みアプリで「もとになった研究」欄がないもの（40件）を一覧にし、/evidence で足せるものから足す**

## やったこと

- 2026-11-26: EVIDENCE 1.6.1+9（未提出、公開中は1.6.0・評価2件平均4.0）。improve-app の点検で外れていた4点を直した: 設定の「App Storeで評価する」が requestReview() を呼んでいた→write-review のURLに。設定の共有文が seadice.win→App Store直リンク（盛らない一言に）。「身近な人にも教える」（読み切った日が3日目）と「レビューで感想を」（5日目以降かつ評価の窓から5日以上）を終わりのカードに生涯1回ずつ。起動画面を apply_app_splash.py で標準に。ほかの項目（広告・AI・寄付リンクなし、share_plus 11、Deployment Target 15.0、mailto、更新通知、ダーク固定、URL 200）は済み。TARGET.md は未作成（見た目を変えるときに書く）。同じ版に「分野だけで読む」を追加（ユーザー要望 11-27）: 探すで分野名を打つと分野が先頭に出る・分野を選ぶと「〇〇だけ読む（N本）」・フィードは左上の「〇〇だけ ×」で全部に戻る。並びはいつものフィードのまま、カスタマイズで外した分野も読める。test/explore_category_test.dart。同梱データ（assets/topics.json）を1,130本→1,788本に（新しく入れた人の最初の起動だけ同梱分を使うため。ほかは毎回サイトから最新を取る）。並びのテストは日付で変わるので、固定の本数でなく全体の割合と比べる形に。点検役3つ（appstore-review・user・design）の指摘で直した: 絞り込み中に別分野へ飛ぶと絞り込みを外す、全部に戻すと読んでいた話題から続く、同じ言葉を含む分野をまとめて読める、本数はフィードで実際に読める数、いま読んでいる分野の「だけ読む」は出さない、印は下の中央・不透明・44pt（左上だと狭い画面で終わりのカードの見出しに重なる）、探す画面は幅600まで、1回だけの案内は反応ボタンから離していちばん下・14pt・白の文字ボタン・共有は文を見せてから、1.6.0で窓を見た人は起動日から5日あける。提出資料の新機能を1.6.1に。11-28: 1.6.2+11 で同梱データを2,006本にしてアップロード（1.6.1 は ビルド10 までアップロードしたが、1.6.2 で出す）

- 2026-11-15: ブラック心理学 1.1.0（~/Developer/心理学系/black_psychology、未提出）。ユーザー判断でAIは残し、相手の写真をAIに送らない・血液型・好きな色・誕生日・体型・人相の入力欄を外す・1.0.9の要約文は作り直すまで送らない・初回の送信前に同意（断っても登録は使える、設定から取り消せる）・言い切らない約束を全プロンプトに・目的の「浮気」「嘘」「隠し事」を言い換え・要約づくりも1日3回に数える・共有コードの上限と旧項目の除外・スクショの写しを残さない・評価ボタンを write-review・起動画面・関連アプリ・バージョン表示。appstore-review と security の指摘を取り入れ、p/privacy/black-psychology/ も直した
- 2026-11-12: LIFE is RPG をドット調のタスクアプリに作り替え（1.2.0予定）。緊急×重要の MATRIX タブ・期限・繰り返し・リマインダー・記録・無限の塔・iPad/Mac の幅に合わせた並び・ウィジェット3種＋ロック画面・Siri/ショートカット・コントロールセンター。通知が UTC で9時間ずれていた不具合も直した。予定は アプリの ROADMAP.md
- 2026-11-11: 女性向け新規「骨盤底筋の締め方 いきみチェック」（~/Developer/女性の健康系/pelvic_guide）を企画から実装まで。market 3本で候補を比べ、business・appstore-review（4.3 中→中〜低）・source-check（自己確認の精度の研究はない→「目安」）・neuro・experience・device-check・design・user 2人・widget・appstore-review を通した。全部無料＋応援（消耗型）。署名（App Group）は手作業待ち

- 2026-11-11: scripts/check_all_apps.py を作った。開発者IDで公開中のアプリを全部引き、released-apps.json・紹介ページ・プライバシーポリシーの抜けと、公開が終わった登録を出す（手元のフォルダも添える）。初回で抜け3本・公開終了4本
- 2026-11-11: ボディランゲージ診断を 1.2.0+5「恋のしぐさノート」（女性向け・恋愛中心、ユーザー判断）に作り替え（ipa 未作成）。関門（market・business・appstore-review）は最初 FBI式辞典と取り違えて回し、ユーザーの訂正で判断し直した（4.3 中。名前を変えるのはユーザー判断、定番語「脈あり」は使わない）。TARGET.md（neuro・experience のデザイン仕様: ダークのまま・アクセント オーキッド #D88AD0・しぐさの向きは色＋形＋言葉）。最初の一歩（ダイアログ廃止、恋愛で迷う6つのしぐさ→下に固定ボタン）、結果は「傾向＋次に会ったとき確かめる3つ」で%なし、呼び名は結果の後、2回目からしぐさの増減で比較、相手ページは会うたびの変化、タブ 読み解く／相手／練習／設定、練習に恋愛の場面と間違いの出し直し、通知に名前を出さない、相談画像に名前・日付なし（しぐさ名は入れる）、本音診断へ1行。内容の誤りを直した（パワーポーズ・瞬きで嘘・目尻の笑顔＝本物の好意・微表情・非言語のほうが本音）。豆知識25件とパーツ別は FBI辞典と重なるので削除。点検 design・user 2人・appstore-review の指摘から、前回の続きの相手は前回の場面を引き継ぐ（職場の相手にデートの助言を出さない）、結果の並び替え、相談画像にしぐさ名ほかを取り入れた。棄却: 不具合カードのオレンジ（設定の標準構成）、アプリ名の気まずさ（ユーザー判断）。ios/Pods に残っていた旧 Google-Mobile-Ads を消した。テスト SE・iPhone・iPad。apply_app_splash.py は pubspec の古い color より lib の地の色を先に使うように直した
- 2026-11-10: テス活ログを 1.1.0+2 に作り替え（ターゲット票の2本目）。ターゲットはユーザー判断で40歳以上の男性。neuro のデザイン仕様でライト固定（#FAF8F3・アクセント #8A5A12 の1色）・本文17・押す所56〜72・タブに文字、タブは 今日／ふりかえり／チェック／設定 の4つ。AI（claude-proxy）をやめ「ふりかえり」（習慣をした日・しなかった日の調子の平均、週ごとの推移、次の一歩を3択で決める実行意図、受診の目安、健診の値）に。最初の一歩は調子を1つ押すだけで保存（保存ボタン・ウェルカムダイアログ削除）。連続日数（朝は毎日0と出る不具合あり）をやめ戻らない「28日中○日」に。source-check で、AMS は利用条件が確かめられず判定も1段重く出ていた、4つの習慣で40歳以上のテストステロンが増えると言える研究はない（筋トレは60歳以上のメタ分析で上がらない）と分かり、AMS を自作の9問（性の3問はとばせる、研究の尺度・診断ではないと明記）に、「増やす」をやめ研究でわかっていること・わかっていないことを出典（DOI）つきで。1.0.0 の記録（習慣・AI提案・AMSの点数）は消さずに読むだけで残し、AMS の点数には正しい区分の目安を添え、更新した人には場所を1回だけ知らせる。ほかに起動画面、アップデート通知（Bundle ID 誤り・ID空で一度も動いていなかった）、関連アプリ（学習系→健康・習慣系）、NotoSansJP 9MB を削除。点検は design・user 2人・appstore-review の23件のうち18件を取り入れた（棄却5件は習慣タップ時のお知らせ・旧AMSと新チェックの比較・棒の色だけ・答えの文字の縮小・受診の具体的な期間）。テストは画面幅3つと旧データの読み込みの4本（1ファイルにまとめると共有の appData で止まるので分けた）。apply_app_splash.py に、flutter_native_splash が置く不透明な黒 1x1 の LaunchImage を透明にする処理を足した（明るい地で中央に点が出る、appstore-review の指摘）
- 2026-11-10: 独学スケジュールメーカーを 1.1.1+3 に改修（新しい流れの試し、ipa 未作成）。TARGET.md（ターゲット票＋neuro のデザイン仕様。地・琥珀のアクセントはなじみと読みやすさで据え置き）を書き、仕様とのずれ6件を全部直した: 振動は完了にしたときだけ、「入れ直す」ボタンを教材1冊目と同じ青から灰色の枠＋白文字に、前の日の残りを「前の日の残り n件」に短く、期限切れを「期限を延ばせます」に、全部終えたら「全体の p% まで進みました」、iPad・Mac で文字1.15倍。起動画面を新しい形（apply_app_splash.py）に。テスト15件通過、iPhone 17 Pro Max と iPad mini のシミュレーターで起動画面と今日の画面を確認。シミュレーター向けは `flutter build ios --simulator` が x86_64 で落ちるので xcodebuild ARCHS=arm64 で作った

古い記録は [log/apps.md](log/apps.md)。
