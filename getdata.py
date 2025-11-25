import requests
import time
import os
import json
import random

BASE_URL = "https://geo.datav.aliyun.com/areas_v2/bound/{}_full.json"
visited = set()

def fetch_geo(adcode, retries=3):
    url = BASE_URL.format(adcode)
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 429:
                print("Too Many Requests, sleeping 60s...")
                time.sleep(60)
                continue
            resp.raise_for_status()
            data = resp.json()
            return data
        except Exception as e:
            print(f"Error fetching {adcode} (attempt {attempt+1}): {e}")
            time.sleep(5 * (attempt + 1))
    return None

def safe_name(name):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)


def crawl(adcode, parent_path, level, folder_name=None):
    if adcode in visited:
        return
    visited.add(adcode)
    geojson = fetch_geo(adcode)
    if not geojson:
        return
    features = geojson.get("features", [])
    # 文件夹命名逻辑：优先用传入的 folder_name，否则用本级 name
    if folder_name:
        current_folder = safe_name(folder_name)
    elif features and "name" in features[0].get("properties", {}):
        props = features[0].get("properties", {})
        current_folder = safe_name(props.get("name", str(adcode)))
    else:
        current_folder = str(adcode)
    # 顶层特殊处理
    if level == "country":
        dir_path = os.path.join("中国")
    else:
        dir_path = os.path.join(parent_path, current_folder)
    os.makedirs(dir_path, exist_ok=True)
    # 保存本级数据
    file_path = os.path.join(dir_path, f"{adcode}_full.json")
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(geojson, f, ensure_ascii=False, indent=2)
    print(f"Saved: {file_path}")
    # 递归下一级
    for feature in features:
        props = feature.get("properties", {})
        sub_adcode = props.get("adcode")
        sub_level = props.get("level")
        sub_name = props.get("name", str(sub_adcode))
        if level == "country" and sub_level == "province":
            time.sleep(random.randint(0, 60))
            crawl(sub_adcode, dir_path, "province", sub_name)
        elif level == "province" and sub_level == "city":
            time.sleep(random.randint(0, 60))
            crawl(sub_adcode, dir_path, "city", sub_name)
        # 市级不再递归

if __name__ == "__main__":
    crawl(100000, "", "country", "中国")
    print("全部数据已按层级保存到中国文件夹。")