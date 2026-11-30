# articles の履歴（2026-10-31まで）

[../articles.md](../articles.md) から移した古い記録。普段は読まない。

## ルールの変更履歴

- 2026-10-28: 「ルールの次にやること」から外部リンク切れの確認を外した（blog の外部リンクが6本だけで、実行環境から届かず確かめる手間に見合わないため）
- 2026-10-21: scripts/check_blog.py を新設し docs/writing.md の配線欄に載せた（点検のたびに手書きの検査を書き直していたため。重複は題名の2文字の重なり0.5以上で数える。meta robots の noindex だけを見る、firebase.json の301は切れと数えない、で偽陽性をなくした）。配線欄の古い `firebase deploy` も Actions の記述に直した
- 2026-10-14: docs/writing.md の商品比較記事の節を「商品比較記事はつくらない」に置き換え、「既存の記事を作り直す型」も削除（p/reviews/ を消したため。家電の悩みは一次資料の数字と道具のツールページで答える）
- 2026-10-14: docs/writing.md の「Amazonアソシエイト」を「商品へのリンク」（アフィリエイトなし・通販ボタンなし・一次資料にだけリンク）に置き換え、CLAUDE.md の共通の約束を「広告・アフィリエイトは載せない」に（ユーザーがアフィリエイトをやらないと決めたため）
- 2026-10-14: docs/writing.md に「既存の記事を作り直す型」を追加（道具が欲しい検索語・記事内の道具・一次資料の数字。23件がAIの答えで済む比較だったため、作り直しの手順を毎回同じにする）
- 2026-10-14: docs/writing.md から「h2直下の結論」の良い例のコード例を削除（直前の規則文で足りる）
- 2026-10-14: docs/writing.md「書く前に決めること」の2に、重複の確かめ方を grep の手順として具体化（「確かめる」だけでは手順がなく、再現できないため）
- 2026-10-12: docs/writing.md に「リンク先は実在するページだけ（/apps/ 個別ページは大半削除済み）」を追加（記事から削除済みアプリページへのリンク切れが33件あったため）
- 2026-10-12: docs/writing.md に日誌の位置づけを追加、「悪い例」を削除（良い例だけで足りるため）

## やったこと

- 2026-10-28: 点検（blog 117。publisher/tool-cta/BreadcrumbList 漏れ0、過去年題名0、sitemapのずれ0、内部リンク切れ0）。外部リンクは6本のみ（appsfinboard・techcrunch・apptweak・businessofapps 2・hottolink）で、環境から届かず HEAD は確かめられなかった。次にやることの一番上（日誌の扱い）は Search Console の数字待ちのため据え置き
- 2026-10-21: 点検（blog 107。publisher/tool-cta/BreadcrumbList 漏れ0、過去年題名0、sitemapのずれ0、題名の重複候補0、内部リンク切れ0。/tools/link-matta/ は firebase.json の301で bohan へ行くので切れではない）。検査を scripts/check_blog.py にした。次にやることの一番上（日誌の扱い）は Search Console の数字待ちのため据え置き
- 2026-10-18: /about/ を短く書き直し（ユーザー「SEADICEについてのところを改善したい」「すっきり短く」）。冒頭をブランド（AI時代の問題・知る→解決する）に合わせ、表の重複（姿勢と運営の約束）をまとめ、訂正の節を編集方針に統合、メディア12件の説明を1行にそろえて AI時代のテーマから並べる。アプリ数47→48（本数は表の1か所だけに書く）。FAQ は重複の1問を外して5問、JSON-LD・meta・llms.txt 冒頭も同じ言葉に。トップの「4つの特徴」は誠実を先頭にし、古い「1テーマ1アプリ」を「AI時代の問題に」に替える
- 2026-10-14: 商品比較（p/reviews/ 23件と一覧）を削除（ユーザー「比較記事サイトごと消してもいい」）。作り直した電気毛布の1本は、商品比較を外して道具ページ /tools/denki-moufu-denkidai/（電気代の計算）に移し、旧URLは301。ほかの22件と /reviews/ は404。sitemap から24件を外す
- 2026-10-14: アフィリエイトをやめる（ユーザー「アフィリエイトやるつもりない」「価値あるものを作りたい」）。レビュー23件の「Amazonで見る」92個と .buy-link のCSS、/support/ の「Amazon経由のお買い物」とアソシエイトの開示文を削除。/support/ の「アプリの多くはAI（Claude API）を使う」という古い説明も実態に合わせる
- 2026-10-14: レビュー記事の作り直しの1本目。denki-moufu-hikaku を「電気毛布の電気代は1か月いくら？」に変え、電気代の計算（強・適温・弱のプリセットは山善 YMK-F43P 取扱説明書の値）、設定ごとの電気代と表面温度の表、NITE の低温やけどの注意（PSマガジン VOL.493 原文）、出典4件、FAQPage を追加。古い価格に時点を付け、開示文を「AIが仕様を比べた・SEADICEは使っていない」に。中身のない「電気代インパクト」の節は削除
- 2026-10-14: 点検（blog+reviews 121。publisher/tool-cta/BreadcrumbList 漏れ0、noindexなのにsitemap掲載0、sitemap漏れ0、内部リンク切れ1）。jitaku-dumbbell-hikaku の削除済み /apps/fitness-app1/ へのリンク2か所を、実在する /tools/karada-meyasu/（タンパク質の目安）に張り替え、存在しないアプリの機能説明も削除。レビュー23件を一覧化して次にやることに書いた
- 2026-10-14: kosodate の全ページのタイトルを「〜 | AI時代の子育て（SEADICE）」に。名前がよくある言葉のメディアは、設定に titleName を書くと build.py が <title>・og:title の末尾を差し替える（他のメディアでも使える）
- 2026-10-13: 「AI時代の子育て」でGoogle AIモードに聞いてもSEADICEが出ない（同名のYouTubeチャンネルが出る）とユーザーから。広い問いに1ページで答える柱ページ kosodate /ai-era-parenting/ を新設（AIの要約に出る7つの説を記事の出典で判定・わかっている度・FAQPage・道具4つへ。ナビとトップに追加）。足りなかった記事 /child-ai-critical-thinking-fact-check/（AIを疑う力は育てられるか。研究8本）も追加。型: AIの要約で出なかった問い → 要約の説を1つずつ確かめる柱ページ＋足りない記事
- 2026-10-13: AI時代の困りごと（ai.seadice.win）をA案「取扱説明書」のデザインに（白×黒罫線×青、分類に01〜10の番号）。症状と対処の表を新設（/symptoms/ に全件、トップに「よくある症状と対処」6件。番号は分類-分類内の古い順で固定。設定 symptomTable で他メディアにも使える）。3本追加（AI面接の準備・AIが自分について誤情報・AIチャット依存）で69本。注意: mastheadHtml を差し替えるときは末尾に `<!--mastend-->` を入れる（無いと extraNav の入口が消える）
- 2026-10-12: 点検（blog+reviews 116。publisher/tool-cta/BreadcrumbList 漏れ0、過去年タイトル0、sitemap漏れ1）。privacy-pages-noindex-audit を sitemap に追加。削除済み /apps/kateisaien-app*・pet-health-app1,2・koreisha-mimamori-kiki-hikaku へのリンク（記事33本、サイト全体で33ファイル）を /tools/ のハブへ張り替え。残: /apps/fitness-app1/（jitaku-dumbbell-hikaku）は行き先のハブなし
- 2026-10-12: 点検（blog 93・reviews 23。publisher の @id なし 2件、sitemap 漏れ 1件、tool-cta/BreadcrumbList 漏れ 0）。monetization-admob-iap・mobile-ad-networks-2026 に publisher @id を追加、shallow-clone-yesterday-check を sitemap に追加。日誌は 6件（daily-*）、すべて sitemap 掲載・noindex なし
- 2026-10-12: docs/writing.md を目標基準で書き直し（書く前に「AIが補えない部分」と検索語を決める。AIで比べただけのレビューは新規に作らない）

## ルールの変更履歴（2026-12-01 より前）

- 2026-11-25: docs/writing.md の h2→h3 の行から「11本あった」を削った（11→2本に減り数字が古くなる。点検で数えるので書かなくてよい）
- 2026-11-12: seadice-media docs/quality/article.md に「書く前に、狙う検索語の上位を1回見る」を追加（上位にあって自分にないもの・上位にない一次情報を1つ決める）。順位を取りに行く手順がどこにもなかったため
- 2026-11-11: 点検から「外部リンク切れ（HEAD）」を削った（実行環境から外部サイトに届かず確かめられない。外部リンクは6本のみ）
- 2026-11-11: docs/writing.md のチェックリスト tool-cta に「リンク先は今 p/ にあるページだけ（未公開アプリは張らない）」を追記（canvaskit-13-apps-400mb が未公開の toite の紹介ページ /apps/toite/ に張っていてリンク切れだったため）
- 2026-11-18: docs/writing.md に「h2 直下に h3 を直接置かない」を追記（直続きが11本あり、基準が未記載だったため）
- 2026-11-12: 伸ばす4メディアにSEO記事8本（上位が弱い具体的な問いを検索で選び、確かめた表を1つずつ）。kosodate: sns-age-limit-by-service・game-cero-age-rating-follow、oya: parent-hospital-admission-guarantor・parent-care-disability-deduction、ai: gemini-share-link-delete-search・chatgpt-fake-app-how-to-tell、dokugaku: english-2200-hours-fsi-myth・working-adults-study-time-average-statistics。source-check で誤り1（豪州SNS法が施行済み）・ずれ5・未確認6を直してから公開（seadice-media e6934bd2b5）。何を書くかの土台として docs/world/（悩み・欲しいもの・これからの動き・最新の動き）を新設
- 2026-11-12: kosodate が「AI時代の子育て」で上位に出ない件。原因は公開6週・広い言葉で大手と競合・自動執筆が上位を見ずに書いていたこと。日本語の上位が宣伝・会社員向け記事だけの3問を選び、既存記事に確かめた表を足した（ai-age-for-kids: サービス別の利用年齢5社、child-told-ai-name-school-privacy: 入力後の削除・学習オフ・保存期間3社、ai-chatbot-worry-consultation-safety: Common Sense Media の年齢別の勧め＋日本の相談窓口3つ）。source-check で誤り0・ずれ1（Gemini の地域差）を直して公開（seadice-media 48630cfd1b）

## やったこと（2026-12-01 より前）

- 2026-11-25: 点検（blog 150。publisher/tool-cta/BreadcrumbList 漏れ0、内部リンク切れ0、sitemap 571件・ファイルなし0・noindex meta 0、check_blog.py 出力なし）。h2→h3直続き6本のうち4本（shuukaku-sign-yasai・tanemaki-jiki-ichiran・kateisaien-munouyaku-konzoku・kateisaien-6gatsu-nani）に、ページ内の内容だけで結論文を1つ足した。残り2本は日誌・開発記録。ルールの答え: 結論文ルールは効いている（11→2本）。守る手間だけのルールは見つからず
- 2026-11-22: 日誌 11月21日を直した。SEADICE 5件だけで書かれていたのを、両リポジトリ29件（本体10・メディア19）に。EVIDENCE は 1573→1593 でなく 1560→1593（7バッチ+33）。メディアの新記事9・事実確認5・見送り2を「やったこと」に足し、トップの #blog に11月21日のカードを足した
- 2026-11-18: 点検（blog 142。publisher/tool-cta/BreadcrumbList 漏れ0、過去年題名0、noindex meta の sitemap 載り0、内部リンク切れ0、check_blog.py 出力なし）。h2直後（410箇所）のうち11箇所が h3 直続き。次にやること3件は日付待ち・Search Console 待ちで進められず。ルールの答え: h2→h3直続きの扱いが未記載だったので writing.md に追記。削ぎ: 実行できない「ルールの次にやること」1（必要が出たら決める）を点検由来の項目に置き換え
- 2026-11-22: 写真の404を直した（seadice-media 5b5bfaf13e）。全メディアで記事の /img/ 参照と git 上のファイルを照合し、欠けは research 4本・kogei 1本の -sm.webp（PILの無いクラウド実行で jpg のまま保存され、記録だけ webp になっていた）。localize_images.py に欠けたファイルを手元の jpg か remote から作り直す処理を足し、CI（deploy.yml）に Pillow を入れて公開のたびに直るようにした。research の jpg 96本も webp に変換。photo.py は ai-badge の無いテンプレート（neuro）で p.meta の直後に差し込み、差し込めないときは何も変えずに止まるようにした。ルールの答え: 同じ漏れはCIで自動的に直るので手順の追加は不要
- 2026-11-17・22: 心理学系（umbra・hanzai・neuro）に「よく聞く説を確かめたら違った」型で2回×3本ずつ、計18本を公開（ユーザーが楽しんで読む目的）。umbra の見送り済みトピック4件は topicDropped に記録して外し、確かめた候補10件を補充
- 2026-11-16〜17: 記事の少ないメディア3つに3本ずつ追加（tantei 13→16・shinka 31→35〔別の実行の1本を含む〕・kogei 54→57）。どれも公開前に出典を開き直して照合。益子焼の記事の写真が信楽焼と紛らわしい狸だったため、益子焼の鉄釉の皿に差し替えた
- 2026-11-11: 点検（blog 135。publisher/tool-cta/BreadcrumbList 漏れ0、過去年題名0、sitemap OK 556件）。内部リンク切れ1件: canvaskit-13-apps-400mb の tool-cta が未公開アプリの /apps/toite/ に張っていたため、同記事で触れる公開中の /rakuraku/ に差し替え。ルールの答え: 同じ問題（未公開先へのCTA）を防ぐためチェックリストに追記。次にやることの1・2番は Search Console／AIへの質問待ちのため据え置き
- 2026-11-04: 点検（blog 125。publisher/tool-cta/BreadcrumbList 漏れ0、過去年題名0、sitemapのずれ0、内部リンク切れ0、check_blog.py 出力なし）。削ぎ: 古い著作権表示「© 2025 SEADICE」が残る11ファイル（blog 10・apps/chozubora）を 2026 に直した（ほかの580ファイルは2026で、年が混在していたため）。次にやることの1・2番は Search Console／AIへの質問の数字待ちのため据え置き
- 2026-11-03: ai.seadice.win に分野「Web・検索の変化」を追加（AIでWeb自体に起きる変化を、読む人・サイトを持つ人の悩みとして書く）。3本公開（search-results-ai-written-articles・web-article-human-or-ai-how-to-trust・ai-overview-site-traffic-drop）、既存の ai-generated-web-content-share・ai-search-summary-accuracy を移した。目的は悩みの検索語での1位とAI検索の出典
