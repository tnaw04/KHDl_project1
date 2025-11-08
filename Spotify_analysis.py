# %%
# KHỞI TẠO: NHẬP THƯ VIỆN
# -------------------------------------------------
import requests
import pandas as pd
import numpy as np
import base64
import os
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import folium
import networkx as nx 
import time

print("Đã nhập thư viện thành công.")

# %%
# BƯỚC 0: TẠO THƯ MỤC CHỨA BIỂU ĐỒ
# -------------------------------------------------
if not os.path.exists('charts'):
    os.makedirs('charts')
    print("Đã tạo thư mục 'charts/' để chứa biểu đồ.")

# %%
# BƯỚC 1: XÁC THỰC
# -------------------------------------------------
CLIENT_ID = "b1e81e7ed438469ab6d072b9695805f8"
CLIENT_SECRET = "1e5803c783564dce93526eec5cde033e"

def get_spotify_token(client_id, client_secret):
    auth_url = "https://accounts.spotify.com/api/token"
    auth_header = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    headers = {"Authorization": f"Basic {auth_header}"}
    form_data = {"grant_type": "client_credentials"}
    try:
        response = requests.post(auth_url, data=form_data, headers=headers)
        response.raise_for_status()
        token_data = response.json()
        print("Lấy Access Token thành công!")
        return token_data.get("access_token")
    except Exception as e:
        print(f"Lỗi khi lấy token: {e}")
        return None

token = get_spotify_token(CLIENT_ID, CLIENT_SECRET)
if not token:
    print("\nChương trình dừng lại vì không thể lấy token.")
    exit()

# %%
# BƯỚC 2: LẤY DỮ LIỆU (PHIÊN BẢN 11 - DÙNG ID "TOP 50" BẠN CUNG CẤP)
# -------------------------------------------------
base_url = "https://api.spotify.com/v1"
headers = {"Authorization": f"Bearer {token}"}

# *** ĐÃ CẬP NHẬT: SỬ DỤNG 3 ID "TOP 50" (CHART) BẠN CUNG CẤP ***
PLAYLISTS = {
    "Việt Nam": "37i9dQZEVXbKZyn1mKjmIl",  # (ID "Top 50 VN" bạn cung cấp)
    "Mỹ": "37i9dQZEVXbLp5XoPON0wI",    # (ID "Top 50 US" bạn cung cấp)
    "Nhật Bản": "37i9dQZEVXbKqiTGXuCOsB"  # (ID "Top 50 JP" bạn cung cấp)
}


# Các mã "Market" (Thị trường) tương ứng
MARKETS = {
    "Việt Nam": "VN",
    "Mỹ": "US",
    "Nhật Bản": "JP"
}

COUNTRIES_GEO = {
    "Việt Nam": {"lat": 14.0583, "lon": 108.2772},
    "Mỹ": {"lat": 38.9637, "lon": -95.7129},
    "Nhật Bản": {"lat": 36.2048, "lon": 138.2529}
}

# --- HÀM 1 (ĐÃ VIẾT LẠI): Lấy tất cả dữ liệu 1 lần ---
def get_playlist_data(playlist_id, country_name, market_code):
    """
    Hàm này gọi endpoint /playlists/{id} (thay vì /tracks)
    và dùng 'fields' để lấy tất cả dữ liệu chi tiết 1 lần.
    (Áp dụng logic từ file test_playlist.py của bạn)
    """
    url = f"{base_url}/playlists/{playlist_id}"
    
    # Chuỗi 'fields' này được thiết kế để lấy TẤT CẢ thông tin
    # chúng ta cần cho 11 biểu đồ
    fields_query = (
        "tracks.items("
        "track(id,name,popularity,artists(id,name),album(release_date))"
        ")"
    )
    
    params = {
        "market": market_code,
        "fields": fields_query,
        "limit": 50 # (Dù 'limit' nằm ngoài 'fields', nó vẫn áp dụng cho 'tracks.items')
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status() # Dừng lại nếu có lỗi
        
        # Lấy dữ liệu từ bên trong 'tracks'
        tracks_data = response.json().get("tracks", {}).get("items", [])
        
        track_info_list = []
        for item in tracks_data:
            track = item.get("track")
            # Kiểm tra dữ liệu có đầy đủ không
            if (track and track.get("id") 
                and track.get("album") and track['album'].get("release_date")
                and track.get("artists")):
                
                track_info_list.append({
                    "track_id": track["id"],
                    "track_name": track["name"],
                    "popularity": track["popularity"],
                    "release_date": track["album"]["release_date"],
                    "main_artist_id": track["artists"][0]["id"],
                    "main_artist_name": track["artists"][0]["name"],
                    "all_artists": ", ".join([artist["name"] for artist in track["artists"]]),
                    "country": country_name
                })
        return track_info_list
    except Exception as e:
        print(f"Lỗi khi lấy dữ liệu từ {country_name} (ID: {playlist_id}): {e}")
        return []

# --- HÀM 2: LẤY ĐẶC TRƯNG ÂM THANH (Giữ nguyên) ---
def get_audio_features(track_ids):
    all_features = []
    # API giới hạn 100 ID mỗi lần gọi
    for i in range(0, len(track_ids), 100):
        batch_ids = track_ids[i:i+100]
        url = f"{base_url}/audio-features"
        params = {"ids": ",".join(batch_ids)}
        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            all_features.extend(response.json().get("audio_features", []))
        except Exception as e:
            print(f"Lỗi khi lấy audio features: {e}")
    return [f for f in all_features if f] # Lọc các feature null

# --- QUY TRÌNH LẤY DATA (V11 - Cập nhật) ---
print("Đang tải dữ liệu từ 3 quốc gia (dùng logic API mới)...")
all_tracks_details_list = []
all_track_ids_list = []
artist_ids_by_country = {} # Dùng cho biểu đồ Network

for country, p_id in PLAYLISTS.items():
    print(f"\nĐang xử lý '{country}' (ID: {p_id})...")
    market_code = MARKETS[country] # Lấy market code
    
    # BƯỚC 2A (MỚI): LẤY TẤT CẢ DỮ LIỆU
    print(f"  Bước 2A: Lấy dữ liệu Playlist (Market: {market_code})...")
    tracks_details = get_playlist_data(p_id, country, market_code)
    
    if not tracks_details:
        print(f"  Không tìm thấy track nào cho {country}.")
        continue
    
    all_tracks_details_list.extend(tracks_details)
    
    # Lưu lại các ID đã lấy thành công
    all_track_ids_list.extend([t['track_id'] for t in tracks_details])
    
    if tracks_details:
        # Lấy 5 ID nghệ sĩ hàng đầu
        artist_ids = [t['main_artist_id'] for t in tracks_details[:5]]
        artist_ids_by_country[country] = artist_ids

# Kiểm tra xem có lấy được track nào không
if not all_tracks_details_list:
    print("\n!!! LỖI NGHIÊM TRỌNG: Không thể lấy được bất kỳ track nào. Dừng chương trình.")
    exit()

# BƯỚC 2B: LẤY AUDIO FEATURES
print(f"\nĐang xử lý Bước 2B: Lấy Audio Features cho {len(all_track_ids_list)} track...")
# Lọc ID độc nhất
unique_track_ids = list(set(all_track_ids_list))
audio_features = get_audio_features(unique_track_ids)
print(f"  Đã lấy được {len(audio_features)} audio features.")

# Gộp 2 bảng chính
df_details = pd.DataFrame(all_tracks_details_list).set_index("track_id")
df_features = pd.DataFrame(audio_features).set_index("id").rename_axis("track_id")

# Chỉ join các track có cả details và features
df_raw = df_details.join(df_features, how="inner") 

print(f"\nĐã tải thành công {len(df_raw)} bài hát và đặc trưng âm thanh.")

# %%
# BƯỚC 3: LÀM SẠCH (Như cũ)
# -------------------------------------------------
print("Đang làm sạch dữ liệu...")
df_clean = df_raw.reset_index().dropna(subset=['track_name', 'popularity', 'danceability', 'main_artist_name', 'release_date', 'main_artist_id'])
df_clean['duration_min'] = df_clean['duration_ms'] / 60000
# Sửa lỗi release_date có thể chỉ là năm (ví dụ: '1999')
df_clean['release_date'] = pd.to_datetime(df_clean['release_date'], errors='coerce', format='%Y-%m-%d')
# Xử lý các trường hợp chỉ có năm
df_clean_no_date = df_raw.reset_index().dropna(subset=['track_name', 'popularity', 'danceability', 'main_artist_name', 'release_date', 'main_artist_id'])
df_clean_no_date['release_date'] = pd.to_datetime(df_clean_no_date['release_date'].str.split('-').str[0], format='%Y', errors='coerce')
# Kết hợp lại
df_clean = df_clean.fillna(df_clean_no_date)
df_clean = df_clean.dropna(subset=['release_date'])

df_clean['release_year'] = df_clean['release_date'].dt.year
df_clean['release_year'] = df_clean['release_year'].astype(int)
print("Dữ liệu đã sẵn sàng để phân tích.")

# %%
# BƯỚC 4: TRỰC QUAN HÓA (10+ BIỂU ĐỒ) (Không thay đổi)
# -------------------------------------------------
config_plotly = {'full_html': False, 'include_plotlyjs': False}
audio_features_cols = ['danceability', 'energy', 'loudness', 'speechiness', 
                       'acousticness', 'instrumentalness', 'liveness', 'valence', 'tempo']

# --- 1. VIOLIN PLOT ---
print("Đang tạo Biểu đồ 1: Violin Plot...")
fig_violin = px.violin(df_clean, x='country', y='danceability', color='country', box=True, points='all', title='So sánh "Độ Sôi Động"', template='plotly_dark')
fig_violin.write_html("charts/1_violin_plot.html", **config_plotly)
# --- 2. BOX PLOT ---
print("Đang tạo Biểu đồ 2: Box Plot...")
fig_box = px.box(df_clean, x='country', y='energy', color='country', points='all', title='So sánh "Năng lượng"', template='plotly_dark')
fig_box.write_html("charts/2_box_plot.html", **config_plotly)
# --- 3. HISTOGRAM ---
print("Đang tạo Biểu đồ 3: Histogram...")
fig_hist = px.histogram(df_clean, x='popularity', color='country', title='Phân bố "Độ Phổ Biến"', barmode='overlay', marginal='box', template='plotly_dark')
fig_hist.update_traces(opacity=0.75)
fig_hist.write_html("charts/3_histogram.html", **config_plotly)
# --- 4. RADAR CHART (LINE) ---
print("Đang tạo Biểu đồ 4: Radar Chart...")
df_grouped = df_clean.groupby('country')[audio_features_cols].mean().reset_index()
df_radar = df_grouped.melt(id_vars='country', var_name='feature', value_name='value')
fig_radar = px.line_polar(df_radar, r='value', theta='feature', color='country', line_close=True, title='Hồ sơ Âm thanh Trung bình', template='plotly_dark')
fig_radar.write_html("charts/4_radar_chart.html", **config_plotly)
# --- 5. AREA CHART (TIME) ---
print("Đang tạo Biểu đồ 5: Area Chart...")
df_years = df_clean[df_clean['release_year'] >= 2020]
df_area_data = df_years.groupby(['country', 'release_year']).size().reset_index(name='count')
fig_area = px.area(df_area_data, x='release_year', y='count', color='country', title='Độ "mới" của Playlist (từ 2020)', labels={'release_year': 'Năm', 'count': 'Số lượng'}, template='plotly_dark', markers=True, facet_row='country')
fig_area.update_xaxes(dtick=1)
fig_area.write_html("charts/5_area_chart.html", **config_plotly)
# --- 6. SCATTER PLOT (REGRESSION) ---
print("Đang tạo Biểu đồ 6: Scatter Plot...")
fig_scatter_reg = px.scatter(df_clean, x='valence', y='energy', color='country', trendline='ols', title='Năng lượng vs. Cảm xúc', hover_name='track_name', template='plotly_dark', facet_col='country')
fig_scatter_reg.write_html("charts/6_scatter_plot.html", **config_plotly)
# --- 7. HEATMAP (CORRELATION) ---
print("Đang tạo Biểu đồ 7: Heatmap...")
fig, axes = plt.subplots(1, 3, figsize=(20, 7), sharey=True)
fig.suptitle('Ma trận Tương quan', fontsize=16)
for i, country in enumerate(PLAYLISTS.keys()):
    ax = axes[i]; df_country = df_clean.query(f"country == '{country}'")
    corr_matrix = df_country[audio_features_cols + ['popularity']].corr()
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt='.1f', ax=ax, annot_kws={"size": 8})
    ax.set_title(f'{country}')
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.savefig("charts/7_heatmap.png", dpi=150)
print("  Đã lưu 'charts/7_heatmap.png'")
# --- 8. TREEMAP ---
print("Đang tạo Biểu đồ 8: Treemap...")
fig_treemap = px.treemap(df_clean, path=[px.Constant('Tất cả'), 'country', 'main_artist_name'], values='popularity', color='popularity', color_continuous_scale='viridis', title='Độ Phổ biến của Nghệ sĩ', template='plotly_dark')
fig_treemap.write_html("charts/8_treemap.html", **config_plotly)
# --- 9. MAP (FOLIUM) ---
print("Đang tạo Biểu đồ 9: Bản đồ...")
df_map_data = df_clean.groupby('country')[['energy', 'valence', 'danceability']].mean().reset_index()
df_map_data = pd.merge(df_map_data, pd.DataFrame(COUNTRIES_GEO).T.reset_index().rename(columns={'index':'country'}), on='country')
m = folium.Map(location=[20, 100], zoom_start=3, tiles="CartoDB dark_matter")
for _, row in df_map_data.iterrows():
    popup_html = f"<h4>{row['country']}</h4><hr><b>Cảm xúc:</b> {row['valence']:.2f}<br><b>Năng lượng:</b> {row['energy']:.2f}"
    folium.CircleMarker(location=[row['lat'], row['lon']], radius=row['valence'] * 40, popup=folium.Popup(popup_html, max_width=200), color='#1DB954', fill=True, fill_color='#1DB954', fill_opacity=0.6).add_to(m)
m.save("charts/9_map.html")
print("  Đã lưu 'charts/9_map.html'")
# --- 10. WORDCLOUD ---
print("Đang tạo Biểu đồ 10: WordCloud...")
fig, axes = plt.subplots(1, 3, figsize=(20, 6))
fig.suptitle('Nghệ sĩ Nổi bật', fontsize=20)
for i, country in enumerate(PLAYLISTS.keys()):
    ax = axes[i]; df_country = df_clean.query(f"country == '{country}'")
    text = " ".join(df_country['all_artists'])
    wordcloud = WordCloud(width=400, height=300, background_color='white', colormap='plasma', max_words=50).generate(text)
    ax.imshow(wordcloud, interpolation='bilinear'); ax.set_title(f'{country}'); ax.axis('off')
plt.tight_layout(rect=[0, 0.03, 1, 0.93])
plt.savefig("charts/10_wordcloud.png")
print("  Đã lưu 'charts/10_wordcloud.png'")

# --- 11. (MỚI) NETWORK GRAPH ---
print("Đang tạo Biểu đồ 11: Network Graph...")

def get_related_artists(artist_id):
    """Hàm mới: Lấy các nghệ sĩ liên quan."""
    url = f"{base_url}/artists/{artist_id}/related-artists"
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        artists_data = response.json().get("artists", [])
        return [(rel_artist['id'], rel_artist['name']) for rel_artist in artists_data[:5]]
    except Exception as e:
        return []

# Bắt đầu xây dựng đồ thị
G = nx.Graph()
node_colors = {}
country_colors = {"Việt Nam": "#FF5733", "Mỹ": "#335BFF", "Nhật Bản": "#FFC300"}

print("  Đang tải dữ liệu Mạng lưới (có thể mất vài giây)...")
all_artist_nodes = {} # {id: (name, country)}

# Thêm các nút (node) "hạt nhân"
for country, artist_ids in artist_ids_by_country.items():
    # Thêm 1 giây nghỉ để tránh bị API rate limit
    time.sleep(1) 
    for artist_id in artist_ids:
        if artist_id not in df_clean['main_artist_id'].values:
            continue
        artist_name = df_clean[df_clean['main_artist_id'] == artist_id]['main_artist_name'].values[0]
        G.add_node(artist_id, name=artist_name, country=country)
        node_colors[artist_id] = country_colors[country]
        all_artist_nodes[artist_id] = (artist_name, country)

# Thêm các cạnh (edge) liên quan
for artist_id, (artist_name, country) in all_artist_nodes.items():
    # Thêm 1 giây nghỉ để tránh bị API rate limit
    time.sleep(1) 
    related_artists = get_related_artists(artist_id)
    for rel_id, rel_name in related_artists:
        if not G.has_node(rel_id):
            G.add_node(rel_id, name=rel_name, country="Liên quan")
            node_colors[rel_id] = "#AAAAAA"
        if not G.has_edge(artist_id, rel_id):
            G.add_edge(artist_id, rel_id)

# --- Trực quan hóa Network Graph bằng Plotly ---
print("  Đang vẽ Network Graph...")
# Xử lý trường hợp không có nút nào (nếu tất cả API đều lỗi)
if len(G.nodes()) == 0:
    print("  Không có dữ liệu để vẽ Network Graph.")
else:
    pos = nx.spring_layout(G, k=0.5, iterations=50)

    edge_x, edge_y = [], []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines')

    node_x, node_y = [], []
    node_text = []
    node_color_list = []
    node_sizes = []

    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        
        node_info = G.nodes[node]
        node_text.append(f"{node_info['name']} ({node_info['country']})")
        node_color_list.append(node_colors.get(node, "#AAAAAA")) # Dùng .get() để an toàn hơn
        node_sizes.append(20 if node_info['country'] != 'Liên quan' else 10)

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers',
        hoverinfo='text',
        text=node_text,
        marker=dict(
            color=node_color_list,
            size=node_sizes,
            line_width=2))

    fig_network = go.Figure(data=[edge_trace, node_trace],
                 layout=go.Layout(
                    title='Biểu đồ Mạng lưới Nghệ sĩ (Network Graph)',
                    titlefont_size=16,
                    showlegend=False,
                    hovermode='closest',
                    margin=dict(b=20,l=5,r=5,t=40),
                    annotations=[ dict(
                        text="Network Graph: Mối liên hệ giữa các nghệ sĩ hạt nhân (Màu) và các nghệ sĩ liên quan (Xám)",
                        showarrow=False,
                        xref="paper", yref="paper",
                        x=0.005, y=-0.002 ) ],
                    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    template='plotly_dark'
                    ))

    fig_network.write_html("charts/11_network_graph.html", **config_plotly)
    print("  Đã lưu 'charts/11_network_graph.html'")


print("\n--- HOÀN THÀNH ---")
# Đếm số file an toàn hơn
chart_files = [f for f in os.listdir('charts') if os.path.isfile(os.path.join('charts', f))]
print(f"Đã tạo {len(chart_files)} file biểu đồ trong thư mục 'charts/'.")