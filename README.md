# NBA Live Stats Bar

macOSメニューバーにNBAのライブスコアを表示するSwiftBarプラグイン

![NBA Live Stats Bar](https://img.shields.io/badge/SwiftBar-Plugin-blue)
![Python](https://img.shields.io/badge/Python-3.11+-green)
![uv](https://img.shields.io/badge/uv-PEP%20723-orange)

## Features

- 🏀 **ライブスコア表示** - 進行中の試合スコアをメニューバーに表示
- 📊 **全試合一覧** - ドロップダウンで当日全試合を確認
- ⚡ **ゼロコンフィグ** - uvが依存関係を自動解決
- 💾 **キャッシュ対応** - ネットワークエラー時も直近データを表示

## Prerequisites

1. **SwiftBar** または **xbar** をインストール
   ```bash
   brew install --cask swiftbar
   ```

2. **uv** をインストール
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

## Installation

1. プラグインファイルをSwiftBarのプラグインディレクトリにコピー:
   ```bash
   cp nba_uv.1m.py ~/Library/Application\ Support/SwiftBar/Plugins/
   ```

2. 実行権限を付与:
   ```bash
   chmod +x ~/Library/Application\ Support/SwiftBar/Plugins/nba_uv.1m.py
   ```

3. SwiftBarを再起動（または手動リフレッシュ）

## Usage

- **メニューバー**: 進行中の試合のスコアが表示されます
- **クリック**: 当日の全試合一覧がドロップダウンで表示
- **自動更新**: 1分間隔で自動更新

### 表示例

```
🏀 LAL 110-108 GSW (Q4 2:00)
```

## Development

ローカルでテスト実行:
```bash
uv run nba_uv.1m.py
```

## License

MIT
