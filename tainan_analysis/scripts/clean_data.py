import pandas as pd
import re
import os

def clean_access_nodes(input_path, output_path):
    print(f"開始清洗資料: {input_path}")
    
    if not os.path.exists(input_path):
        print(f"錯誤：找不到原始檔案 {input_path}")
        return

    # 讀取檔案，因為是單欄且包含中文，使用 utf-8 或 big5 視情況，這裡先嘗試 utf-8
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(input_path, 'r', encoding='big5') as f:
            lines = f.readlines()

    data = []
    current_type = None
    node_counter = 1
    
    # 類別映射與規則
    type_map = {
        "斜坡": {"node_type": "ramp", "walk_ok": 1, "bike_ok": 1},
        "垂直動線": {"node_type": "vertical", "walk_ok": 1, "bike_ok": 0}
    }

    type_counts = {"斜坡": 0, "垂直動線": 0}

    for line_num, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
            
        # 檢查是否為分類標題
        if line in type_map:
            current_type = line
            continue
            
        # 檢查是否為 POINT 格式
        # 格式範例: POINT (120.2160112 22.9823682)
        match = re.match(r"POINT\s*\(\s*([\d\.]+)\s+([\d\.]+)\s*\)", line, re.IGNORECASE)
        
        if match:
            if current_type is None:
                print(f"警告：第 {line_num} 列有座標但尚未定義分類，已跳過。")
                continue
                
            lon = float(match.group(1))
            lat = float(match.group(2))
            
            type_counts[current_type] += 1
            node_id = f"A{node_counter}"
            node_name = f"{current_type}{type_counts[current_type]}"
            
            data.append({
                "id": node_id,
                "name": node_name,
                "lon": lon,
                "lat": lat,
                "node_type": type_map[current_type]["node_type"],
                "walk_ok": type_map[current_type]["walk_ok"],
                "bike_ok": type_map[current_type]["bike_ok"]
            })
            node_counter += 1
        else:
            print(f"提示：第 {line_num} 列格式不符，已跳過內容: {line}")

    # 轉換為 DataFrame 並輸出
    df = pd.DataFrame(data)
    if not df.empty:
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"成功輸出清洗後檔案：{os.path.abspath(output_path)}")
        print(df.head())
    else:
        print("警告：清洗後沒有任何有效資料。")

if __name__ == "__main__":
    input_file = "data/raw_access_nodes.csv"
    output_file = "data/access_nodes.csv"
    
    # 切換到專案根目錄執行 (假設在 tainan_analysis 內)
    # 但為了讓使用者方便，我們在程式內做路徑處理
    clean_access_nodes(input_file, output_file)
