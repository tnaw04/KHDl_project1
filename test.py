import requests
import base64
import json # Để in kết quả cho đẹp

# 1. THÔNG SỐ CỦA BẠN (Đã có sẵn)
CLIENT_ID = "b1e81e7ed438469ab6d072b9695805f8"
CLIENT_SECRET = "1e5803c783564dce93526eec5cde033e"

# 2. HÀM LẤY TOKEN (Giữ nguyên)
def get_spotify_token(client_id, client_secret):
    auth_url = "https://accounts.spotify.com/api/token"
    auth_header = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    headers = {"Authorization": f"Basic {auth_header}"}
    form_data = {"grant_type": "client_credentials"}
    try:
        response = requests.post(auth_url, data=form_data, headers=headers)
        response.raise_for_status()
        return response.json().get("access_token")
    except Exception as e:
        print(f"Lỗi khi lấy token: {e}")
        return None

# 3. HÀM TEST (Dùng chính xác các tham số của bạn)
def test_specific_playlist():
    print("Đang lấy token...")
    token = get_spotify_token(CLIENT_ID, CLIENT_SECRET)
    if not token:
        print("Không thể lấy token.")
        return

    print("Token OK. Đang chuẩn bị gọi API...")

    # CÁC THAM SỐ TEST BẠN YÊU CẦU
    base_url = "https://api.spotify.com/v1"
    playlist_id = "26Q6QyjfkpFlq4iWtAE1Zw"
    
    # Chúng ta dùng ENDPOINT và PARAMS chính xác như tài liệu bạn gửi
    url = f"{base_url}/playlists/{playlist_id}"
    
    params = {
        "market": "ES",
        # Dùng chính xác chuỗi 'fields' bạn cung cấp từ tài liệu
        "fields": "items(added_by.id,track(name,href,album(name,href)))", 
        "additional_types": "track,episode"
    }
    
    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status() # Dừng lại nếu có lỗi (như 404)
        
        # Nếu thành công (HTTP 200)
        print("\n--- THÀNH CÔNG! (HTTP 200) ---")
        print(f"Đã lấy được dữ liệu cho ID: {playlist_id}")
        
        # In ra dữ liệu JSON đã được lọc
        pretty_data = json.dumps(response.json(), indent=2, ensure_ascii=False)
        print(pretty_data)

    except requests.exceptions.HTTPError as e:
        print(f"\n--- THẤT BẠI ---")
        print(f"Lỗi HTTP: {e}")
        if e.response.status_code == 404:
            print("Lỗi 404: Không tìm thấy tài nguyên. (Điều này không nên xảy ra với ID này)")
        elif e.response.status_code == 400:
             print("Lỗi 400: Yêu cầu không hợp lệ. Có thể chuỗi 'fields' bị sai cú pháp.")
        else:
            print(f"Chi tiết lỗi: {e.response.text}")
    except Exception as e:
        print(f"Lỗi không xác định: {e}")

# Chạy hàm test
if __name__ == "__main__":
    test_specific_playlist()