# SwiftBar セットアップガイド

## 1. SwiftBarのインストール

```bash
brew install --cask swiftbar
```

または [SwiftBar公式リリース](https://github.com/swiftbar/SwiftBar/releases) からダウンロード

---

## 2. 初回起動と設定

1. **SwiftBarを起動** - アプリケーションフォルダから起動
2. **プラグインフォルダを選択** - 初回起動時にフォルダ選択ダイアログが表示されます
   - 推奨: `~/Library/Application Support/SwiftBar/Plugins/`
   - または任意のフォルダを指定可能

---

## 3. プラグインの配置

```bash
# プラグインフォルダにコピー
cp nba_uv.1m.py ~/Library/Application\ Support/SwiftBar/Plugins/

# 実行権限を付与
chmod +x ~/Library/Application\ Support/SwiftBar/Plugins/nba_uv.1m.py
```

---

## 4. 動作確認

- メニューバーに 🏀 アイコンが表示されれば成功！
- 表示されない場合：メニューバーの SwiftBar アイコン → **Refresh All** をクリック

---

## ファイル名の意味

`nba_uv.1m.py` の `1m` は **更新間隔**を表します：

| サフィックス | 意味 |
|-------------|------|
| `1m` | 1分ごと |
| `5m` | 5分ごと |
| `1h` | 1時間ごと |
| `1d` | 1日ごと |

ファイル名を `nba_uv.30s.py` に変更すると30秒更新になります（ただしAPI負荷に注意）。
