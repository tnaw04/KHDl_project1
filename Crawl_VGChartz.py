import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

print("Đã nhập thư viện.")

def clean_sales(sales_text):
    if not sales_text or 'n/a' in str(sales_text).lower(): return 0.0
    match = re.search(r"([\d\.]+)([mk]?)", str(sales_text).lower())
    if match:
        val = float(match.group(1))
        unit = match.group(2)
        if unit == 'k': val /= 1000 
        return val
    return 0.0

def crawl_vgchartz():
    URL = "https://www.vgchartz.com/gamedb/?page=1&results=200&name=&platform=&minSales=0.01&publisher=&genre=&sort=Global_Sales"
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Referer': 'https://www.vgchartz.com/'
    }

    print(f"Đang kết nối đến VGChartz...")
    try:
        response = requests.get(URL, headers=HEADERS, timeout=30)
        response.raise_for_status()
    except Exception as e:
        print(f"LỖI KẾT NỐI: {e}")
        return

    soup = BeautifulSoup(response.content, "html.parser")
    
    all_tables = soup.find_all('table')
    if not all_tables:
        print("LỖI: Website chặn không trả về bảng nào.")
        return

    main_table = max(all_tables, key=lambda t: len(t.find_all('tr')))
    rows = main_table.find_all('tr')
    print(f"Đã tìm thấy bảng chính với {len(rows)} hàng.")

    all_games = []
    for i, row in enumerate(rows):
        cols = row.find_all('td')
        if not cols: continue

        rank_text = cols[0].get_text(strip=True)
        if not rank_text.isdigit(): continue

        try:
            rank = int(rank_text)
            
            # --- CẤU TRÚC MỚI (Dựa trên log debug của bạn) ---
            # Cột 2: Tên Game
            game_name = cols[2].get_text(strip=True)
            
            # Cột 3: Platform (Ảnh)
            platform = "N/A"
            if len(cols) > 3:
                for img in cols[3].find_all('img'):
                     platform = img.get('alt', 'N/A')
                     break # Lấy ảnh đầu tiên
            
            # Cột 4: Publisher
            publisher = cols[4].get_text(strip=True) if len(cols) > 4 else "N/A"
            
            # Cột 8: Global Sales / Total Shipped
            global_sales = clean_sales(cols[8].get_text(strip=True)) if len(cols) > 8 else 0.0
            
            # Cột 9: Release Date (ví dụ: 01st Jan 88)
            # Chúng ta chỉ cần lấy năm (4 chữ số cuối)
            release_date_text = cols[9].get_text(strip=True) if len(cols) > 9 else "N/A"
            release_year_match = re.search(r"(\d{2})$", release_date_text) # Tìm 2 số cuối của năm (88, 20)
            if release_year_match:
                year_short = int(release_year_match.group(1))
                release_year = 1900 + year_short if year_short > 50 else 2000 + year_short
            else:
                release_year = "N/A"

            # Các cột NA, EU, JP, Genre có vẻ bị thiếu trong view này
            # Chúng ta tạm để 0.0 và N/A để code chạy được
            na_sales = 0.0
            eu_sales = 0.0
            jp_sales = 0.0
            other_sales = 0.0
            genre = "N/A"

            all_games.append([rank, game_name, platform, publisher, genre, global_sales, na_sales, eu_sales, jp_sales, other_sales, release_year])

        except Exception as e:
            # print(f"Lỗi dòng {rank}: {e}")
            continue

    if not all_games:
        print("\nLỖI: Vẫn không trích xuất được. Cấu trúc quá khác biệt.")
        return

    # Lưu file
    df = pd.DataFrame(all_games, columns=['rank','game_name','platform','publisher','genre','global_sales','na_sales','eu_sales','jp_sales','other_sales','release_date'])
    df.to_csv('vgchartz_sales.csv', index=False, encoding='utf-8-sig')
    print(f"\n--- HOÀN THÀNH ---")
    print(f"Đã cào được {len(df)} game và lưu vào 'vgchartz_sales.csv'.")
    print("LƯU Ý: Do trang web thay đổi, các cột NA/EU/JP/Genre có thể đang trống.")

if __name__ == "__main__":
    crawl_vgchartz()