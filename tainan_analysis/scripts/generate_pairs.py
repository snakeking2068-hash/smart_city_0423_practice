import pandas as pd
import math
from itertools import combinations
import os

def haversine(lon1, lat1, lon2, lat2):
    """
    計算兩個經緯度點之間的球面距離 (公尺)
    """
    R = 6371000  # 地球半徑 (m)
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    
    a = math.sin(dphi / 2)**2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(dlambda / 2)**2
        
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def generate_all_pairs(input_path, output_path):
    print(f"開始進行節點兩兩配對分析...")
    
    if not os.path.exists(input_path):
        print(f"錯誤：找不到清洗後的節點檔案 {input_path}，請先執行 clean_data.py")
        return

    # 讀取節點資料
    df_nodes = pd.read_csv(input_path)
    nodes = df_nodes.to_dict('records')
    
    pairs_data = []
    
    # 使用 itertools.combinations 進行不重複配對 (A-B 與 B-A 只取其一)
    for node_a, node_b in combinations(nodes, 2):
        dist = haversine(node_a['lon'], node_a['lat'], node_b['lon'], node_b['lat'])
        
        pairs_data.append({
            "from_id": node_a['id'],
            "to_id": node_b['id'],
            "from_name": node_a['name'],
            "to_name": node_b['name'],
            "from_type": node_a['node_type'],
            "to_type": node_b['node_type'],
            "from_lon": node_a['lon'],
            "from_lat": node_a['lat'],
            "to_lon": node_b['lon'],
            "to_lat": node_b['lat'],
            "distance_m": round(dist, 2)
        })

    # 輸出結果
    df_pairs = pd.DataFrame(pairs_data)
    if not df_pairs.empty:
        df_pairs.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"成功輸出連線配對檔案：{os.path.abspath(output_path)}")
        print(f"總配對數：{len(df_pairs)}")
        print(df_pairs.head())
    else:
        print("警告：沒有產生任何配對。")

if __name__ == "__main__":
    input_file = "data/access_nodes.csv"
    output_file = "output/all_pairs.csv"
    
    generate_all_pairs(input_file, output_file)
