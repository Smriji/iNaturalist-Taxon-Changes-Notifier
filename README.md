# iNaturalist Taxon Changes Notifier

[日本語版は下部にあります / Japanese version is available below](#japanese-日本語)

A Python script that fetches committed taxon changes from iNaturalist, filters them based on specific criteria like the number of observations in a designated region, and outputs the significant updates.

## Features
* **Fetch Recent Changes**: Retrieves recently committed taxon changes (splits, merges, swaps) from iNaturalist.
* **Filter by Observation Count**: Only outputs changes for taxa that have a specified number of observations in a target region (default is Japan).
* **Duplicate Prevention**: Uses an id_list.json file to remember processed changes, preventing duplicate notifications on subsequent runs.
* **Logging & Output**: Saves output to a monthly text file and maintains execution logs in the logs directory.

## Prerequisites
* Python 3.x
* requests library

## Installation
1. Clone or download this repository.
2. Install the required library:
   ```bash
   pip install requests
   ```

## Usage
Run the script from your terminal:
```bash
python taxon_changes.py
```
The results will be saved in a file named YYYY-MM_taxon_changes_output.txt in the same directory.

## Automation (Recommended)
This script is designed to be run periodically. Since it checks for changes in the past 8 days by default, scheduling it to run once a week using cron (Linux/macOS) or Task Scheduler (Windows) is highly recommended.

## Configuration
You can customize the script by editing the constants at the top of taxon_changes.py:

* JAPAN_PLACE_ID = 6737: The iNaturalist Place ID used for filtering. 6737 is for Japan. Change this ID to target a different region.
* OBS_THRESHOLD = 10: The minimum number of observations required in the target region to trigger an output.
* DAYS_AGO = 8: How many days back to check for committed changes.
* MAX_PAGES = 15: Maximum number of pages to fetch from the API.

## Important Notes
* **API Rate Limits**: The script includes a time.sleep(1) to respect the iNaturalist API rate limits. Do not remove this wait time, as doing so may result in your IP being blocked by iNaturalist.
* **About id_list.json**: The script automatically generates an id_list.json file to keep track of processed changes. Even if the file grows, it is extremely lightweight and will not affect performance. If you want to reset the tracking history, simply delete or empty this file.
* **API Endpoints**: The script uses the v0 web API taxon_changes.json to fetch changes because the official v1 API does not currently have an endpoint for this. The v1 API is used for counting observations.

---

# Japanese (日本語)

# iNaturalist Taxon Changes Notifier

iNaturalist上で確定した分類群の変更（Taxon Changes）を取得し、指定した地域での観察記録数などを基準にフィルタリングして、重要な変更のみを抽出・出力するPythonスクリプトです。

## 主な機能
* **最近の変更を取得**: iNaturalistから最近確定した分類の変更（分割、統合、学名変更など）を取得します。
* **観察記録数でのフィルタリング**: 特定の地域（デフォルトは日本）において、指定した件数以上の観察記録がある分類群の変更のみを抽出します。
* **重複通知の防止**: 処理済みのIDを id_list.json に記録することで、定期実行した際の重複出力を防ぎます。
* **ログとファイル出力**: 月別のテキストファイルに結果を追記保存し、logs ディレクトリに実行ログを記録します。

## 必要要件
* Python 3.x
* requests ライブラリ

## インストール方法
1. このリポジトリをクローンまたはダウンロードします。
2. 必要なライブラリをインストールします。
   ```bash
   pip install requests
   ```

## 使い方
ターミナルから以下のコマンドを実行してください。
```bash
python taxon_changes.py
```
実行結果は、スクリプトと同じディレクトリに YYYY-MM_taxon_changes_output.txt という名前で保存されます。

## 自動実行の推奨
このスクリプトは定期的な自動実行を想定して設計されています。デフォルトの設定（DAYS_AGO = 8）では過去8日間の変更を確認するようになっているため、Linuxの cron や、Windowsの「タスク スケジューラ」などを利用して、週に1回のペースで実行することをおすすめします。

## 設定のカスタマイズ
taxon_changes.py の先頭にある設定値（定数）を変更することで、動作をカスタマイズできます。

* JAPAN_PLACE_ID = 6737: フィルタリングに使用するiNaturalistのPlace IDです（6737は日本）。他の地域を対象とする場合はこのIDを変更してください。
* OBS_THRESHOLD = 10: 出力対象とするための、指定地域における最小観察記録数です。
* DAYS_AGO = 8: 何日前に遡って確定済みの変更を取得するかを指定します。
* MAX_PAGES = 15: APIから取得する最大ページ数です。

## 注意事項
* **APIのレートリミットについて**: iNaturalistのAPI利用規約に配慮し、サーバーへの負荷を軽減するためにスクリプト内に time.sleep(1) を入れています。この待機処理は削除しないでください。削除するとアクセス制限を受ける可能性があります。
* **id_list.json について**: スクリプトは処理済みの変更履歴を管理するために id_list.json を自動生成します。長期間運用してもファイルサイズは非常に小さく、パフォーマンスへの影響はありません。もし履歴をリセットして最初から取得し直したい場合は、このファイルを削除するか中身を空にしてください。
* **APIエンドポイントについて**: Taxon Changesの一覧取得には公式のv1 APIにエンドポイントが存在しないため、Web用のv0 API (taxon_changes.json) を使用しています。観察記録数のカウントには公式のv1 APIを使用しています。