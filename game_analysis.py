# %%
# KHỞI TẠO: NHẬP THƯ VIỆN
# -------------------------------------------------
import pandas as pd
import numpy as np
import os
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
from wordcloud import WordCloud

print("Đã nhập thư viện thành công.")

# %%
# BƯỚC 0: CẤU HÌNH ĐƯỜNG DẪN
# -------------------------------------------------
CHART_DIR = 'charts_games'
if not os.path.exists(CHART_DIR):
    os.makedirs(CHART_DIR)
    print(f"Đã tạo thư mục '{CHART_DIR}/' để chứa biểu đồ.")

REPORT_FILE = "game_report_premium.html"

# %%
# BƯỚC 1: TẢI VÀ LÀM SẠCH DỮ LIỆU
# -------------------------------------------------
FILE_PATH = "vgsales_classic.csv"
if not os.path.exists(FILE_PATH):
    FILE_PATH = "vgsales_2025.csv"
    if not os.path.exists(FILE_PATH):
         FILE_PATH = "vgchartz_sales.csv"

if not os.path.exists(FILE_PATH):
    print("LỖI: Không tìm thấy file dữ liệu CSV nào!")
    exit()

print(f"Đang tải dữ liệu từ {FILE_PATH}...")
df = pd.read_csv(FILE_PATH)
print("Đã tải thành công. Bắt đầu làm sạch...")

df.columns = df.columns.str.lower()
num_cols = ['na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales', 'year']
for col in num_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

df = df.dropna(subset=['name'])
if 'year' in df.columns:
    df = df.dropna(subset=['year'])
    df['year'] = df['year'].astype(int)

print(f"Dữ liệu sẵn sàng: {len(df)} dòng.")

# Tính toán các thống kê để hiển thị
total_sales = df['global_sales'].sum() if 'global_sales' in df.columns else 0
total_games = len(df)
top_game = df.nlargest(1, 'global_sales')['name'].values[0] if 'global_sales' in df.columns else "N/A"
top_genre = df['genre'].value_counts().index[0] if 'genre' in df.columns else "N/A"

# %%
# BƯỚC 2: TẠO 9 BIỂU ĐỒ VỚI THEME HIỆN ĐẠI
# -------------------------------------------------
config_plotly = {'full_html': True, 'include_plotlyjs': 'cdn'} 

# Custom color palette
colors = {
    'primary': '#8b5cf6',
    'secondary': '#ec4899',
    'accent': '#3b82f6',
    'success': '#10b981',
    'gradient': ['#8b5cf6', '#ec4899', '#f97316', '#eab308']
}

print("--- Đang tạo 9 biểu đồ với thiết kế cao cấp ---")

# 1. Histogram - Gradient Style
if 'global_sales' in df.columns:
    print("1. Tạo Histogram...")
    fig = px.histogram(df, x='global_sales', nbins=50,
                       title='<b>Phân bố Doanh số Toàn cầu</b>',
                       template='plotly_dark')
    fig.update_traces(marker=dict(color='#8b5cf6', line=dict(color='#a78bfa', width=1)))
    fig.update_layout(
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='#0f172a',
        plot_bgcolor='#1e293b',
        font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'),
        title_font=dict(size=20, color='#f1f5f9'),
        xaxis=dict(gridcolor='#334155', showgrid=True),
        yaxis=dict(gridcolor='#334155', showgrid=True),
        hovermode='x unified'
    )
    fig.write_html(f"{CHART_DIR}/1_histogram.html", **config_plotly)

# 2. Box Plot - Multi-color
if 'genre' in df.columns and 'global_sales' in df.columns:
    print("2. Tạo Box Plot...")
    order = df.groupby('genre')['global_sales'].median().sort_values(ascending=False).index
    fig = px.box(df, x='genre', y='global_sales', 
                 title='<b>Doanh số theo Thể loại Game</b>',
                 category_orders={'genre': order},
                 template='plotly_dark',
                 color='genre',
                 color_discrete_sequence=px.colors.qualitative.Vivid)
    fig.update_layout(
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='#0f172a',
        plot_bgcolor='#1e293b',
        font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'),
        title_font=dict(size=20, color='#f1f5f9'),
        showlegend=False,
        xaxis=dict(gridcolor='#334155'),
        yaxis=dict(gridcolor='#334155')
    )
    fig.write_html(f"{CHART_DIR}/2_box_plot.html", **config_plotly)

# 3. Violin Plot - Neon Style
if 'platform' in df.columns and 'global_sales' in df.columns:
    print("3. Tạo Violin Plot...")
    top_plat = df['platform'].value_counts().nlargest(10).index
    df_violin = df[df['platform'].isin(top_plat)]
    fig = px.violin(df_violin, x='platform', y='global_sales', 
                    color='platform',
                    title='<b>Phân bố Doanh số Top 10 Nền tảng</b>',
                    template='plotly_dark',
                    box=True,
                    color_discrete_sequence=px.colors.sequential.Plasma)
    fig.update_layout(
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='#0f172a',
        plot_bgcolor='#1e293b',
        font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'),
        title_font=dict(size=20, color='#f1f5f9'),
        showlegend=False,
        xaxis=dict(gridcolor='#334155'),
        yaxis=dict(gridcolor='#334155')
    )
    fig.write_html(f"{CHART_DIR}/3_violin_plot.html", **config_plotly)

# 4. Scatter Plot - Glass morphism
if 'na_sales' in df.columns and 'eu_sales' in df.columns:
    print("4. Tạo Scatter Plot...")
    fig = px.scatter(df, x='na_sales', y='eu_sales', 
                     trendline='ols',
                     color='genre' if 'genre' in df.columns else None,
                     hover_name='name',
                     title='<b>Tương quan Thị trường NA vs EU</b>',
                     template='plotly_dark',
                     size='global_sales' if 'global_sales' in df.columns else None,
                     color_discrete_sequence=px.colors.qualitative.Bold)
    fig.update_traces(marker=dict(line=dict(width=0.5, color='white')))
    fig.update_layout(
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='#0f172a',
        plot_bgcolor='#1e293b',
        font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'),
        title_font=dict(size=20, color='#f1f5f9'),
        xaxis=dict(gridcolor='#334155'),
        yaxis=dict(gridcolor='#334155')
    )
    fig.write_html(f"{CHART_DIR}/4_scatter_plot.html", **config_plotly)

# 5. Heatmap - Vibrant
print("5. Tạo Heatmap...")
sales_cols = [c for c in ['na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales'] if c in df.columns]
if len(sales_cols) > 1:
    plt.figure(figsize=(10, 8), facecolor='#1e293b')
    ax = plt.gca()
    ax.set_facecolor('#1e293b')
    sns.heatmap(df[sales_cols].corr(), annot=True, cmap='rocket', fmt='.2f',
                cbar_kws={'label': 'Correlation'}, linewidths=2, linecolor='#0f172a')
    plt.title('Ma trận Tương quan Doanh số', fontsize=16, color='#f1f5f9', pad=20, fontweight='bold')
    plt.xticks(color='#e2e8f0')
    plt.yticks(color='#e2e8f0')
    plt.savefig(f"{CHART_DIR}/5_heatmap.png", dpi=120, bbox_inches='tight', facecolor='#1e293b')
    plt.close()

# 6. Treemap - Gradient
if 'publisher' in df.columns and 'global_sales' in df.columns:
    print("6. Tạo Treemap...")
    fig = px.treemap(df, path=[px.Constant('All'), 'publisher', 'name'], 
                     values='global_sales',
                     title='<b>Thị phần Nhà phát hành Game</b>',
                     template='plotly_dark',
                     color='global_sales',
                     color_continuous_scale='Turbo')
    fig.update_layout(
        margin=dict(l=10, r=10, t=60, b=10),
        paper_bgcolor='#0f172a',
        font=dict(family='Inter, sans-serif', size=11, color='#f1f5f9'),
        title_font=dict(size=20, color='#f1f5f9')
    )
    fig.write_html(f"{CHART_DIR}/6_treemap.html", **config_plotly)

# 7. WordCloud - Neon
print("7. Tạo WordCloud...")
text = " ".join(df['name'].astype(str))
wc = WordCloud(width=1200, height=600, background_color='#0f172a', 
               colormap='plasma', prefer_horizontal=0.7).generate(text)
plt.figure(figsize=(12, 6), facecolor='#0f172a')
plt.imshow(wc, interpolation='bilinear')
plt.axis('off')
plt.tight_layout(pad=0)
plt.savefig(f"{CHART_DIR}/7_wordcloud.png", dpi=120, bbox_inches='tight', facecolor='#0f172a')
plt.close()

# 8. Line Chart - Animated
if 'year' in df.columns and 'global_sales' in df.columns:
    print("8. Tạo Line Chart...")
    df_year = df.groupby('year')['global_sales'].sum().reset_index()
    df_year = df_year[(df_year['year'] >= 1980) & (df_year['year'] <= 2026)]
    fig = px.line(df_year, x='year', y='global_sales', 
                  markers=True,
                  title='<b>Xu hướng Doanh số theo Năm</b>',
                  template='plotly_dark')
    fig.update_traces(line=dict(color='#8b5cf6', width=3), 
                      marker=dict(size=8, color='#ec4899', line=dict(width=2, color='white')))
    fig.update_layout(
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor='#0f172a',
        plot_bgcolor='#1e293b',
        font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'),
        title_font=dict(size=20, color='#f1f5f9'),
        xaxis=dict(gridcolor='#334155'),
        yaxis=dict(gridcolor='#334155'),
        hovermode='x unified'
    )
    fig.write_html(f"{CHART_DIR}/8_line_chart.html", **config_plotly)

# 9. Sunburst - Rainbow
if 'genre' in df.columns and 'platform' in df.columns:
    print("9. Tạo Sunburst...")
    fig = px.sunburst(df, path=['genre', 'platform'], 
                      values='global_sales',
                      title='<b>Phân cấp Genre → Platform</b>',
                      template='plotly_dark',
                      color='global_sales',
                      color_continuous_scale='Rainbow')
    fig.update_layout(
        margin=dict(l=10, r=10, t=60, b=10),
        paper_bgcolor='#0f172a',
        font=dict(family='Inter, sans-serif', size=11, color='#f1f5f9'),
        title_font=dict(size=20, color='#f1f5f9')
    )
    fig.write_html(f"{CHART_DIR}/9_sunburst.html", **config_plotly)

# %%
# BƯỚC 3: TẠO BÁO CÁO HTML SIÊU SANG TRỌNG
# -------------------------------------------------
print(f"\n--- Đang tạo báo cáo Premium UI '{REPORT_FILE}' ---")

html_content = f"""
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Game Sales Analytics - Premium Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;900&display=swap" rel="stylesheet">
    <style>
        * {{ font-family: 'Inter', sans-serif; }}
        body {{ 
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            min-height: 100vh;
        }}
        
        /* Animated gradient background */
        .hero-gradient {{
            background: linear-gradient(-45deg, #8b5cf6, #ec4899, #3b82f6, #10b981);
            background-size: 400% 400%;
            animation: gradient 15s ease infinite;
        }}
        
        @keyframes gradient {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
        }}
        
        /* Glass morphism cards */
        .glass-card {{
            background: rgba(30, 41, 59, 0.7);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 1rem;
            overflow: hidden;
            transition: all 0.3s ease;
        }}
        
        .glass-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(139, 92, 246, 0.3);
            border-color: rgba(139, 92, 246, 0.5);
        }}
        
        /* Chart containers */
        .chart-box {{
            height: 600px;
            border-radius: 1rem;
            overflow: hidden;
            position: relative;
        }}
        
        .chart-box::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, #8b5cf6, #ec4899, #3b82f6);
        }}
        
        iframe {{ width: 100%; height: 100%; border: none; }}
        img {{ width: 100%; height: 100%; object-fit: contain; }}
        
        /* Stat cards animation */
        .stat-card {{
            animation: fadeInUp 0.6s ease;
        }}
        
        @keyframes fadeInUp {{
            from {{
                opacity: 0;
                transform: translateY(20px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}
        
        /* Section titles */
        .section-title {{
            position: relative;
            padding-left: 1.5rem;
        }}
        
        .section-title::before {{
            content: '';
            position: absolute;
            left: 0;
            top: 50%;
            transform: translateY(-50%);
            width: 5px;
            height: 70%;
            background: linear-gradient(180deg, #8b5cf6, #ec4899);
            border-radius: 10px;
        }}
        
        /* Pulse effect */
        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.5; }}
        }}
        
        .pulse {{
            animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
        }}
        
        /* Scrollbar */
        ::-webkit-scrollbar {{
            width: 10px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: #0f172a;
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: linear-gradient(180deg, #8b5cf6, #ec4899);
            border-radius: 10px;
        }}
    </style>
</head>
<body>
    <div class="min-h-screen">
        <!-- Hero Section -->
        <div class="hero-gradient">
            <div class="max-w-7xl mx-auto px-4 py-20 text-center">
                <div class="inline-block px-6 py-2 bg-black/30 backdrop-blur-sm rounded-full mb-6 border border-white/20">
                    <span class="text-sm text-white/90 font-semibold">📊 DATA ANALYTICS REPORT</span>
                </div>
                <h1 class="text-6xl md:text-7xl font-black text-white mb-6 tracking-tight">
                    Gaming Industry
                    <span class="block text-transparent bg-clip-text bg-gradient-to-r from-yellow-300 via-pink-300 to-purple-300">
                        Sales Analytics
                    </span>
                </h1>
                <p class="text-xl text-white/80 max-w-2xl mx-auto mb-8">
                    Khám phá insights sâu sắc từ dữ liệu bán hàng Top 100 video games qua các thập kỷ
                </p>
                <div class="flex justify-center gap-4">
                    <div class="px-3 py-1 bg-white/10 backdrop-blur-sm rounded-lg border border-white/20">
                        <span class="text-white/60 text-sm">Generated:</span>
                        <span class="text-white font-semibold ml-2">{pd.Timestamp.now().strftime('%d/%m/%Y')}</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Stats Overview -->
        <div class="max-w-7xl mx-auto px-4 -mt-12 mb-16">
            <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
                <div class="glass-card p-6 stat-card" style="animation-delay: 0.1s">
                    <div class="text-purple-400 text-3xl mb-2">💰</div>
                    <div class="text-white/60 text-sm mb-1">Total Sales</div>
                    <div class="text-3xl font-bold text-white">{total_sales:.1f}M</div>
                </div>
                <div class="glass-card p-6 stat-card" style="animation-delay: 0.2s">
                    <div class="text-pink-400 text-3xl mb-2">🎮</div>
                    <div class="text-white/60 text-sm mb-1">Total Games</div>
                    <div class="text-3xl font-bold text-white">{total_games:,}</div>
                </div>
                <div class="glass-card p-6 stat-card" style="animation-delay: 0.3s">
                    <div class="text-blue-400 text-3xl mb-2">🏆</div>
                    <div class="text-white/60 text-sm mb-1">Top Game</div>
                    <div class="text-lg font-bold text-white truncate">{top_game}</div>
                </div>
                <div class="glass-card p-6 stat-card" style="animation-delay: 0.4s">
                    <div class="text-green-400 text-3xl mb-2">🎯</div>
                    <div class="text-white/60 text-sm mb-1">Top Genre</div>
                    <div class="text-lg font-bold text-white">{top_genre}</div>
                </div>
            </div>
        </div>

        <!-- Main Content -->
        <div class="max-w-7xl mx-auto px-4 pb-20 space-y-20">
            
            <!-- Section 1: Market Overview -->
            <section>
                <h2 class="section-title text-4xl font-black text-white mb-8">
                    Market Overview
                    <span class="block text-lg font-normal text-white/60 mt-2">Phân tích tổng quan thị trường game</span>
                </h2>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                    <div class="glass-card chart-box">
                        <iframe src="{CHART_DIR}/1_histogram.html"></iframe>
                    </div>
                    <div class="glass-card chart-box">
                        <iframe src="{CHART_DIR}/2_box_plot.html"></iframe>
                    </div>
                </div>
                <div class="glass-card chart-box">
                    <iframe src="{CHART_DIR}/3_violin_plot.html"></iframe>
                </div>
            </section>

            <!-- Section 2: Market Correlation -->
            <section>
                <h2 class="section-title text-4xl font-black text-white mb-8">
                    Market Correlation
                    <span class="block text-lg font-normal text-white/60 mt-2">Mối tương quan giữa các thị trường</span>
                </h2>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                    <div class="glass-card chart-box">
                        <iframe src="{CHART_DIR}/4_scatter_plot.html"></iframe>
                    </div>
                    <div class="glass-card chart-box flex items-center justify-center p-8 bg-gradient-to-br from-slate-800 to-slate-900">
                        <img src="{CHART_DIR}/5_heatmap.png" alt="Correlation Heatmap">
                    </div>
                </div>
                <div class="glass-card chart-box">
                    <iframe src="{CHART_DIR}/8_line_chart.html"></iframe>
                </div>
            </section>

            <!-- Section 3: Brand & Platform -->
            <section>
                <h2 class="section-title text-4xl font-black text-white mb-8">
                    Brand & Platform
                    <span class="block text-lg font-normal text-white/60 mt-2">Thương hiệu và nền tảng gaming</span>
                </h2>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                    <div class="glass-card chart-box">
                        <iframe src="{CHART_DIR}/6_treemap.html"></iframe>
                    </div>
                    <div class="glass-card chart-box">
                        <iframe src="{CHART_DIR}/9_sunburst.html"></iframe>
                    </div>
                </div>
                <div class="glass-card chart-box flex items-center justify-center p-8 bg-gradient-to-br from-purple-900/20 to-pink-900/20">
                    <img src="{CHART_DIR}/7_wordcloud.png" alt="Game Names WordCloud">
                </div>
            </section>

        </div>

        <!-- Footer -->
        <footer class="border-t border-white/10 bg-black/30 backdrop-blur-sm">
            <div class="max-w-7xl mx-auto px-4 py-8 text-center">
                <div class="text-white/40 text-sm">
                    <p class="mb-2">🎮 Gaming Industry Analytics Dashboard</p>
                    <p>Powered by Python • Plotly • Pandas • Seaborn</p>
                </div>
            </div>
        </footer>
    </div>
</body>
</html>
"""

with open(REPORT_FILE, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"\n✨ === HOÀN THÀNH PREMIUM UI === ✨")
print(f"📄 File báo cáo: {REPORT_FILE}")
print(f"🎨 Thiết kế: Modern Glassmorphism + Gradient Animations")
print(f"🚀 Mở file để xem giao diện tuyệt đẹp!")