import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

print("Đã nhập thư viện (requests, bs4, pandas).")

def clean_sales(sales_text):
    """Chuyển đổi '10.50m' thành số 10.5, hoặc 'N/A' thành 0."""
    sales_text = str(sales_text).lower()
    if 'n/a' in sales_text:
        return 0.0
    
    # Tìm số (kể cả số thập phân) và loại bỏ chữ 'm'
    match = re.search(r"([\d\.]+)", sales_text)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return 0.0
    return 0.0

def crawl_vgchartz():
    """
    Crawl 100 game bán chạy nhất mọi thời đại từ VGChartz.
    *** ĐÃ CẬP NHẬT (v3) ĐỂ SỬA LỖI TÌM BẢNG ***
    """
    
    # --- BƯỚC 1: URL VÀ HEADER (Giữ nguyên) ---
    URL = "https://www.vgchartz.com/gamedb/?page=1&results=100&name=&platform=&minSales=0.01&publisher=&genre=&sort=Global_Sales"
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    print(f"Đang gửi yêu cầu đến URL mới: {URL}...")
    try:
        response = requests.get(URL, headers=HEADERS)
        response.raise_for_status() # Dừng lại nếu có lỗi
    except requests.exceptions.RequestException as e:
        print(f"LỖI: Không thể kết nối đến VGChartz. Lỗi: {e}")
        return None

    print("Đã nhận phản hồi. Đang bóc tách HTML...")
    soup = BeautifulSoup(response.text, 'lxml')
    
    # --- BƯỚC 2: THAY ĐỔI LOGIC TÌM KIẾM BẢNG (v3 - Robust) ---
    # Bỏ qua ID của <div>, tìm trực tiếp <tbody> có nhiều <tr>
    print("Đang tìm bảng dữ liệu (cấu trúc v3)...")
    try:
        all_tbodys = soup.find_all('tbody')
        data_tbody = None
        
        if not all_tbodys:
            raise AttributeError("Không tìm thấy bất kỳ thẻ <tbody> nào trên trang.")

        # Lặp qua tất cả các <tbody> để tìm bảng dữ liệu chính
        for tbody in all_tbodys:
            rows = tbody.find_all('tr')
            # Bảng dữ liệu chính sẽ có nhiều hàng (hơn 50, vì ta lấy top 100)
            if len(rows) > 50:
                data_tbody = tbody
                break # Đã tìm thấy!
        
        if data_tbody is None:
            # Nếu không tìm thấy, có thể trang chỉ tải 1 phần
            # Thử tìm bảng có nhiều cột (> 10)
            print("  Không tìm thấy tbody > 50 hàng. Thử chiến lược 2...")
            all_tables = soup.find_all('table')
            for table in all_tables:
                header = table.find('th')
                if header and 'Global_Sales' in header.get_text():
                     data_tbody = table.find('tbody')
                     if data_tbody:
                         break
            # Nếu vẫn không thấy, ném lỗi
            if data_tbody is None:
                 raise AttributeError("Không tìm thấy <tbody> nào có > 50 hàng hoặc có tiêu đề 'Global_Sales'.")


        rows = data_tbody.find_all('tr')
        print(f"Đã tìm thấy bảng dữ liệu với {len(rows)} hàng.")

    except AttributeError as e:
        print(f"LỖI: Không tìm thấy bảng dữ liệu. Cấu trúc trang có thể đã thay đổi. {e}")
        return None

    all_games = []
    
    print(f"Đang xử lý {len(rows)} hàng (games)...")
    for row in rows:
        cols = row.find_all('td')
        
        # --- BƯỚC 3: CHỈ SỐ CỘT (Giữ nguyên v2) ---
        if len(cols) < 11:
            continue
            
        try:
            # Tách dữ liệu theo chỉ số cột mới
            rank = int(cols[0].get_text(strip=True))
            
            # Cột Game Name (cols[2])
            game_cell = cols[2]
            game_name = game_cell.find('a').get_text(strip=True)
            platform = game_cell.find('img')['alt'] if game_cell.find('img') else 'N/A'
            
            publisher = cols[3].get_text(strip=True)
            genre = cols[4].get_text(strip=True)
            release_date = cols[5].get_text(strip=True)
            global_sales = clean_sales(cols[6].get_text(strip=True))
            na_sales = clean_sales(cols[7].get_text(strip=True))
            eu_sales = clean_sales(cols[8].get_text(strip=True))
            jp_sales = clean_sales(cols[9].get_text(strip=True))
            other_sales = clean_sales(cols[10].get_text(strip=True))
            
            all_games.append({
                'rank': rank,
                'game_name': game_name,
                'platform': platform,
                'publisher': publisher,
                'genre': genre,
                'global_sales': global_sales,
                'na_sales': na_sales,
                'eu_sales': eu_sales,
                'jp_sales': jp_sales,
                'other_sales': other_sales,
                'release_date': release_date
            })
        except Exception as e:
            # Bỏ qua các hàng bị lỗi (ví dụ: hàng tiêu đề lặp lại)
            # print(f"  Bỏ qua 1 hàng lỗi: {e}")
            pass

    if not all_games:
        print("LỖI: Không thể trích xuất bất kỳ game nào.")
        return None
        
    # Chuyển thành DataFrame và lưu
    df = pd.DataFrame(all_games)
    # Loại bỏ các hàng trùng lặp (nếu có)
    df = df.drop_duplicates(subset=['rank', 'game_name'])
    
    df.to_csv('vgchartz_sales.csv', index=False, encoding='utf-8-sig')
    
    print("\n--- HOÀN THÀNH CRAWL (v3) ---")
    print(f"Đã lưu thành công {len(df)} game vào file 'vgchartz_sales.csv'.")
    return df

if __name__ == "__main__":
    # Chạy hàm crawl khi file được thực thi
    crawl_vgchartz()