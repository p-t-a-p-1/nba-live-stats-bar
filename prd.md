# Product Requirements Document: NBA Live Stats Bar


1. 概要 (Executive Summary)
macOSのメニューバー（SwiftBar利用）において、NBAのリアルタイムスコア、試合状況、対戦カードを表示する軽量ツール。
Pythonのパッケージマネージャー uv のスクリプト実行機能（PEP 723）を活用し、「たった1つのPythonファイルをプラグインフォルダに置くだけ」 で依存ライブラリの解決から実行までを完結させる、Developer Experience (DX) の高い設計を採用する。
2. 背景と課題 (Background & Problem Statement)
- 課題: 仕事中や作業中にNBAの経過が気になるが、ブラウザを開いて確認するのはコンテキストスイッチのコストが高い。また、既存のスポーツアプリは通知が過剰であったり、PC向けのUIが洗練されていない。
- 解決策: 常に視界の隅（メニューバー）にスコアを表示し、必要な時だけ詳細を確認できるツールを提供する。
3. ターゲットユーザー (Target Audience)
- NBAファンのソフトウェアエンジニア。
- macOSユーザーかつ、SwiftBarなどのカスタマイズツール利用者。
- Python環境の管理（venv等）を面倒に感じている開発者。
4. プロダクトのゴール (Goals)
- Minimal: 視覚的なノイズを最小限に抑え、必要な情報（点数・時間）だけを表示する。
- Zero-Config: uv を活用し、ユーザーが pip install や venv 作成を手動で行う必要をなくす。
- Real-time: 無料の nba_api を利用し、ニアリアルタイム（1分更新）でデータを提供する。
5. 機能要件 (Functional Requirements)
5.1 メニューバー表示 (Always Visible)
- 優先度: 高
- 要件:
  - 進行中の試合がある場合: 最も注目度の高い（あるいはリスト先頭の）試合の「Awayチーム名 vs Homeチーム名」「スコア」「クォーター/残り時間」を表示する。
    - 例: 🏀 LAL 110-108 GSW (Q4 2:00)
  - 進行中の試合がない場合: 本日の総試合数を表示する。
    - 例: 🏀 NBA Games: 5
  - 試合がない日: その旨を表示する。
    - 例: 🏀 No Games
5.2 ドロップダウンメニュー (On Click)
- 優先度: 高
- 要件:
  - 当日の全試合リストを表示する。
  - 試合ステータスに応じて視覚的な区別を行う。
    - Live: 赤字などで強調表示。アイコン（🔴）を付与。
    - Final: 終了した試合。アイコン（⚫️）を付与。
    - Future: 開始前の試合。開始時刻（ET/JST）を表示し、文字色はグレーアウト。
  - エラー発生時はエラー内容を表示し、デバッグを容易にする。
5.3 更新と操作
- 自動更新: SwiftBarの仕様に基づき、1分間隔（1m）でデータを再取得する。
- 手動更新: ドロップダウン内に「Refresh」ボタンを設置し、即時更新を可能にする。
6. 技術仕様 (Technical Specifications)
6.1 アーキテクチャ
- Platform: macOS (SwiftBar または xbar)
- Language: Python 3.11+
- Dependency Manager: uv (Astral社製)
  - PEP 723 (Inline Script Metadata) を使用し、スクリプトヘッダーに依存関係を記述する。
- Data Source: nba_api (live endpoints)
6.2 コード構造 (nba_uv.1m.py)
Python
#!/path/to/uv run# /// script# requires-python = ">=3.11"# dependencies = [#     "nba-api",# ]# ///import ...
# Business Logic
- Shebang: ユーザーの環境の uv パスを指定（インストール時に書き換え、または env 利用を検討）。
- Error Handling: ネットワークエラーやAPI制限時にもスクリプトがクラッシュせず、エラーメッセージをメニューバーに出すように try-except で包括する。
7. UI/UX デザイン
表示イメージ
状態 A: 試合進行中
Plaintext
[Menu Bar] 🏀 LAL 105-102 BOS (Q4 2:00)
---------------------------------------
[Dropdown]
Click to Refresh
---
🔴 LAL 105 - 102 BOS (Q4 2:00)
⚫️ MIA  98 - 110 NYK (Final)
⚪️ GSW  vs  DAL (10:00 pm ET)
状態 B: 試合前
Plaintext
[Menu Bar] 🏀 NBA Games: 3
---------------------------------------
[Dropdown]
Click to Refresh
---
⚪️ LAL vs BOS (7:30 pm ET)
⚪️ MIA vs NYK (8:00 pm ET)
⚪️ GSW vs DAL (10:00 pm ET)
8. ロードマップ (Future Roadmap)
Lark Docs 以外ではこのコンテンツを表示できません。

---
9. 開発・デプロイ手順 (Getting Started)
1. Prerequisite: uv のインストール (curl -LsSf https://astral.sh/uv/install.sh | sh)
2. Install: nba_uv.1m.py を SwiftBar Plugin ディレクトリに配置。
3. Config: Shebang (#!...) のパスを自身の uv パスに変更。
4. Permission: chmod +x nba_uv.1m.py を実行。

---
このドキュメントは、機能追加や仕様変更に伴い随時更新されるものとします。