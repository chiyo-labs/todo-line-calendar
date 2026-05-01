# 🌿 calmflow｜毎日を整える
LINE連携タスク管理ツール

---

## 🧭 概要

calmflowは、日常のタスクを「どこでも・すぐに確認できる」ことを目的としたタスク管理ツールです。

Webアプリでタスクを登録し、LINEで「今日」と送信することで、その日のタスクを確認できます。

「効率」ではなく、**自分のペースで穏やかに日常を整えること**をコンセプトに設計しています。

---

## ✨ 主な機能

- タスク登録（Web画面）
- カレンダー形式での可視化
- Google Sheetsへのデータ保存
- LINEでのタスク確認（「今日」コマンド）
- Web ⇄ Sheets の双方向連携

---

## 💬 使い方

### Webアプリ
タスクを登録・編集します。

### LINE
今日

と送信すると、その日のタスクが返ってきます。

---

## 🏗 システム構成


Webアプリ（Flask）
↓
Google Sheets（データ管理）
↓
LINE Messaging API


---

## 🛠 使用技術

- Python（Flask）
- JavaScript / HTML / CSS
- Google Sheets API（gspread）
- LINE Messaging API
- Render（デプロイ）
- Git / GitHub

---

## 🚀 セットアップ方法

### ① クローン

```bash
git clone https://github.com/chiyo-labs/todo-line-calendar.git
cd todo-line-calendar
② ライブラリインストール
pip install -r requirements.txt
③ 環境変数設定

.env を作成

LINE_CHANNEL_SECRET=xxx
LINE_CHANNEL_ACCESS_TOKEN=xxx
SPREADSHEET_ID=xxx
④ Google認証（ローカル）
credentials.json を配置
スプレッドシートをサービスアカウントと共有
⑤ 起動
python app.py
🌐 デプロイ（Render）

環境変数を設定：

LINE_CHANNEL_SECRET
LINE_CHANNEL_ACCESS_TOKEN
SPREADSHEET_ID
GOOGLE_SERVICE_ACCOUNT_JSON

※ credentials.json は使用せず、JSON文字列で管理

⚠️ 注意事項

本ツールは単一のGoogle Sheetsを使用しているため、

ユーザーごとのデータ分離
ログイン機能
権限管理

には対応していません。

👉 個人利用を前提としたツールです。

🔮 今後の改善
ユーザー管理機能
LINE userIdとの紐付け
自動通知機能
UI改善
🌱 コンセプト

忙しい日常の中で、やるべきことに追われるのではなく
自分のペースで穏やかに過ごすためのツール

calmflowは「整えること」に寄り添うタスク管理ツールです。

👤 Author

chiyo-labs