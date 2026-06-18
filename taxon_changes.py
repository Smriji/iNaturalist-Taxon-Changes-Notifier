import os
import sys
import requests
import time
import logging
import json
from datetime import datetime, timedelta, timezone

"""
iNaturalist Taxon Changes Notifier

iNaturalist上で確定した分類群の変更（Taxon Changes）を取得し、
指定した地域・一定の観察記録数以上の重要な変更のみを抽出するスクリプトです。

Requirements:
    pip install requests
"""

# 設定値
JAPAN_PLACE_ID = 6737 # 日本のplace_id
OBS_THRESHOLD = 10 # 変更に関連する種の日本での観察記録数がこの値以上の場合に更新とみなす
DAYS_AGO = 8 # 変更確定日がこの日数より古いものはスキップする 8日分をカバーするために8を指定
MAX_PAGES = 15  # 1日1〜2ページと想定し、8日分+αをカバーする上限
# Taxon Changesの一覧取得には、v1 APIにエンドポイントがないためWeb用のv0 APIを使用する
V0_WEB_API_URL = "https://www.inaturalist.org/taxon_changes.json"
# 観察データの取得にはv1 APIを使用する
V1_API_BASE_URL = "https://api.inaturalist.org/v1"

# スクリプトのディレクトリを取得
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# ログ設定
LOG_DIR = os.path.join(SCRIPT_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, datetime.now().strftime('%Y-%m.log'))
logging.basicConfig(
    filename=LOG_FILE,
    encoding='utf-8',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 出力ファイル
OUTPUT_FILE_NAME = datetime.now().strftime('%Y-%m-%d') + "_taxon_changes_output.txt"
OUTPUT_FILE = os.path.join(SCRIPT_DIR, OUTPUT_FILE_NAME)

# id_listファイル
ID_LIST_FILE = os.path.join(SCRIPT_DIR, "id_list.json")

def get_id_list():
    """id_list.json から処理済みの変更IDをセットとして読み込む ファイルが存在しない場合は空のセットを返す"""
    if os.path.exists(ID_LIST_FILE):
        try:
            with open(ID_LIST_FILE, "r", encoding="utf-8") as f:
                if os.path.getsize(ID_LIST_FILE) == 0:
                    return set()  # 空のファイルは空のセットとして扱う  
                return set(json.load(f))
        except json.JSONDecodeError:
            logging.error("id_list.json の形式が正しくありません")
            sys.exit(1)
        except Exception as e:
            logging.error(f"id_list.json の読み込み中にエラーが発生しました: {e}")
            sys.exit(1)
    return set()

def save_id_list(id_set):
    """処理済みの変更IDをセットからリストに変換して id_list.json に保存する"""
    try:
        with open(ID_LIST_FILE, "w", encoding="utf-8") as f:
            json.dump(list(id_set), f, ensure_ascii=False, indent=2)
    except Exception as e:
        logging.error(f"id_list.json の保存中にエラーが発生しました: {e}")

def main():
    logging.info("スクリプト開始")

    # 日本時間での現在日付と、指定日数前の日付を計算
    jst = timezone(timedelta(hours=9))
    today = datetime.now(jst).date()
    target_date = today - timedelta(days=DAYS_AGO)
    
    page = 1
    
    id_set = get_id_list()

    output_txt = datetime.now(jst).strftime('%Y-%m-%d %H:%M:%S') + " 更新分\n"

    update = False

    while page <= MAX_PAGES:
        logging.info(f"ページ {page} を処理中...")
        params = {"page": page}
        res = requests.get(V0_WEB_API_URL, params=params)
        
        if res.status_code != 200:
            logging.error(f"エラーが発生しました: HTTP {res.status_code}")
            break
            
        changes = res.json()
        if not changes:
            break  # データが空になれば終了
            
        for change in changes:
            committed_on_str = change.get("committed_on")
            if not committed_on_str:
                continue
                
            try:
                committed_on = datetime.strptime(committed_on_str, "%Y-%m-%d").date()
            except ValueError:
                continue
                
            # 指定日数より古い確定日のものはスキップ
            if committed_on < target_date:
                continue
                
            new_id = str(change.get("id"))
            if new_id in id_set:
                continue  # 既に処理済みの変更はスキップ
            id_set.add(new_id)

            # 変更前と変更後の種の両方から名前とIDを収集
            # 観察記録が新旧のどちらに関連しているかを区別せず、両方のIDをまとめて観察数をチェックする
            involved_names = []
            taxon_ids = set()
            
            for t in change.get("input_taxa", []):
                involved_names.append(t.get("name", "Unknown"))
                taxon_ids.add(str(t.get("id")))
                
            for t in change.get("output_taxa", []):
                involved_names.append(t.get("name", "Unknown"))
                taxon_ids.add(str(t.get("id")))
                
            if not taxon_ids:
                continue
                
            obs_params = {
                "taxon_id": ",".join(taxon_ids),
                "place_id": JAPAN_PLACE_ID,
                "per_page": 0
            }
            obs_res = requests.get(f"{V1_API_BASE_URL}/observations", params=obs_params)
            time.sleep(1)  # APIへの負荷を避けるために少し待機
            
            if obs_res.status_code != 200:
                logging.error(f"観察データの取得に失敗しました: {obs_res.status_code}")
                continue
                
            total_results = obs_res.json().get("total_results", 0)
            
            if total_results >= OBS_THRESHOLD:
                update = True
                logging.info(f"更新を検出: {change.get('id')}")
                unique_names = list(dict.fromkeys(involved_names))
                output_txt += f"変更確定日: {committed_on_str}\n"
                output_txt += f"タイプ: {change.get('type')}\n"
                output_txt += f"関連する種: {', '.join(unique_names)}\n"
                output_txt += f"日本での記録数: {total_results}件\n"
                output_txt += f"URL: https://www.inaturalist.org/taxon_changes/{change.get('id')}\n"
                output_txt += f"{'-' * 50}\n"
        
        page += 1
        time.sleep(1) # APIへの負荷を避けるために少し待機

    if update is False:
        output_txt += "更新はありませんでした。\n"
        logging.info("更新はありませんでした。")
    else:
        logging.info("更新がありました。")

    try:
        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(output_txt)
    except Exception as e:
        logging.error(f"output.txt の保存中にエラーが発生しました: {e}")

    save_id_list(id_set)
    logging.info("スクリプト終了")
    sys.exit(0)

if __name__ == "__main__":
    main()