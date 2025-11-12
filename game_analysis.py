import pandas as pd
import numpy as np
import os
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
from wordcloud import WordCloud

print("Đã nhập thư viện thành công.")

CHART_DIR = 'charts_games'
if not os.path.exists(CHART_DIR):
    os.makedirs(CHART_DIR)
    print(f"Đã tạo thư mục '{CHART_DIR}/' để chứa biểu đồ.")

REPORT_FILE = "dashboard_game_sales_tabs.html"

FILE_PATH = "vgsales_classic.csv"
if not os.path.exists(FILE_PATH):
    FILE_PATH = "vgsales.csv" # Sử dụng file bạn đã tải lên
    if not os.path.exists(FILE_PATH):
         FILE_PATH = "vgchartz_sales.csv"

if not os.path.exists(FILE_PATH):
    print(f"LỖI: Không tìm thấy file dữ liệu CSV ('{FILE_PATH}')!")
    df = pd.DataFrame()
else:
    print(f"Đang tải dữ liệu từ {FILE_PATH}...")
    df = pd.read_csv(FILE_PATH)
    print("Đã tải thành công. Bắt đầu làm sạch...")

    df.columns = df.columns.str.lower().str.replace(' ', '_')

    num_cols = ['na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales', 'year']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    df = df.dropna(subset=['name'])
    if 'year' in df.columns:
        df = df.dropna(subset=['year'])
        df['year'] = df['year'].astype(int)

    print(f"Dữ liệu sẵn sàng: {len(df)} dòng.")

if not df.empty:
    total_sales = df['global_sales'].sum()
    total_games = len(df)
    top_game = df.nlargest(1, 'global_sales')['name'].values[0]
    top_genre = df['genre'].value_counts().index[0]

    total_sales_str = f"${total_sales:,.0f}M"
    total_games_str = f"{total_games:,}"
    top_game_str = top_game
    top_genre_str = top_genre
else:
    total_sales_str, total_games_str, top_game_str, top_genre_str = "N/A", "0", "N/A", "N/A"

print(f"Đã tính toán Thống kê: {total_sales_str} | {total_games_str} | {top_game_str} | {top_genre_str}")

config_plotly = {'full_html': True, 'include_plotlyjs': 'cdn'} 

print("\n--- BƯỚC 2: Đang tạo 9 biểu đồ ---")

if not df.empty:
    # --- 1. HISTOGRAM ---
    if 'global_sales' in df.columns:
        print("1. Tạo Histogram...")
        fig = px.histogram(df, x='global_sales', nbins=50,
                           title='<b>Histogram: Phân bố Doanh số Toàn cầu</b>',
                           template='plotly_dark')
        fig.update_traces(marker=dict(color='#8b5cf6', line=dict(color='#a78bfa', width=1)))
        fig.update_layout(
            margin=dict(l=20, r=20, t=60, b=20), paper_bgcolor='#0f172a', plot_bgcolor='#1e293b',
            font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'), title_font=dict(size=20, color='#f1f5f9'),
            xaxis=dict(gridcolor='#334155', showgrid=True), yaxis=dict(gridcolor='#334155', showgrid=True),
            hovermode='x unified'
        )
        fig.write_html(f"{CHART_DIR}/1_histogram.html", **config_plotly)

    # --- 2. BOX PLOT ---
    if 'genre' in df.columns and 'global_sales' in df.columns:
        print("2. Tạo Box Plot...")
        order = df.groupby('genre')['global_sales'].median().sort_values(ascending=False).index
        fig = px.box(df, x='genre', y='global_sales', 
                     title='<b>Box Plot: Doanh số theo Thể loại Game</b>',
                     category_orders={'genre': order}, template='plotly_dark', color='genre',
                     color_discrete_sequence=px.colors.qualitative.Vivid)
        fig.update_layout(
            margin=dict(l=20, r=20, t=60, b=20), paper_bgcolor='#0f172a', plot_bgcolor='#1e293b',
            font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'), title_font=dict(size=20, color='#f1f5f9'),
            showlegend=False, xaxis=dict(gridcolor='#334155'), yaxis=dict(gridcolor='#334155')
        )
        fig.write_html(f"{CHART_DIR}/2_box_plot.html", **config_plotly)

    # --- 3. VIOLIN PLOT ---
    if 'platform' in df.columns and 'global_sales' in df.columns:
        print("3. Tạo Violin Plot...")
        top_plat = df['platform'].value_counts().nlargest(10).index
        df_violin = df[df['platform'].isin(top_plat)]
        fig = px.violin(df_violin, x='platform', y='global_sales', 
                        color='platform', title='<b>Violin Plot: Phân bố Doanh số Top 10 Nền tảng</b>',
                        template='plotly_dark', box=True, color_discrete_sequence=px.colors.sequential.Plasma)
        fig.update_layout(
            margin=dict(l=20, r=20, t=60, b=20), paper_bgcolor='#0f172a', plot_bgcolor='#1e293b',
            font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'), title_font=dict(size=20, color='#f1f5f9'),
            showlegend=False, xaxis=dict(gridcolor='#334155'), yaxis=dict(gridcolor='#334155')
        )
        fig.write_html(f"{CHART_DIR}/3_violin_plot.html", **config_plotly)

    # --- 4. SCATTER PLOT ---
    if 'na_sales' in df.columns and 'eu_sales' in df.columns:
        print("4. Tạo Scatter Plot...")
        fig = px.scatter(df, x='na_sales', y='eu_sales', 
                         trendline='ols', color='genre' if 'genre' in df.columns else None,
                         hover_name='name', title='<b>Scatter Plot: Tương quan Thị trường NA vs EU</b>',
                         template='plotly_dark', size='global_sales' if 'global_sales' in df.columns else None,
                         color_discrete_sequence=px.colors.qualitative.Bold)
        fig.update_traces(marker=dict(line=dict(width=0.5, color='white')))
        fig.update_layout(
            margin=dict(l=20, r=20, t=60, b=20), paper_bgcolor='#0f172a', plot_bgcolor='#1e293b',
            font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'), title_font=dict(size=20, color='#f1f5f9'),
            xaxis=dict(gridcolor='#334155'), yaxis=dict(gridcolor='#334155')
        )
        fig.write_html(f"{CHART_DIR}/4_scatter_plot.html", **config_plotly)

    # --- 5. HEATMAP ---
    print("5. Tạo Heatmap...")
    sales_cols = [c for c in ['na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales'] if c in df.columns]
    if len(sales_cols) > 1:
        plt.figure(figsize=(10, 8), facecolor='white')
        ax = plt.gca()
        ax.set_facecolor('white')
        sns.heatmap(df[sales_cols].corr(), annot=True, cmap='YlGnBu', fmt='.2f',
                    cbar_kws={'label': 'Correlation'}, linewidths=2, linecolor='white')
        plt.title('Heatmap: Ma trận Tương quan Doanh số', fontsize=16, color='black', pad=20, fontweight='bold')
        plt.xticks(color='black')
        plt.yticks(color='black')
        plt.savefig(f"{CHART_DIR}/5_heatmap.png", dpi=120, bbox_inches='tight', facecolor='white')
        plt.close()

    # --- 6. TREEMAP ---
    if 'publisher' in df.columns and 'global_sales' in df.columns:
        print("6. Tạo Treemap...")
        fig = px.treemap(df, path=[px.Constant('All'), 'publisher', 'name'], 
                         values='global_sales', title='<b>Treemap: Thị phần Nhà phát hành Game</b>',
                         template='plotly_dark', color='global_sales',
                         color_continuous_scale='Turbo')
        fig.update_layout(
            margin=dict(l=10, r=10, t=60, b=10), paper_bgcolor='#0f172a',
            font=dict(family='Inter, sans-serif', size=11, color='#f1f5f9'),
            title_font=dict(size=20, color='#f1f5f9')
        )
        fig.write_html(f"{CHART_DIR}/6_treemap.html", **config_plotly)

    # --- 7. WORDCLOUD ---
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

    # --- 8. LINE CHART ---
    if 'year' in df.columns and 'global_sales' in df.columns:
        print("8. Tạo Line Chart...")
        df_year = df.groupby('year')['global_sales'].sum().reset_index()
        df_year = df_year[(df_year['year'] >= 1980) & (df_year['year'] <= 2026)]
        fig = px.line(df_year, x='year', y='global_sales', 
                      markers=True, title='<b>Line Chart: Xu hướng Doanh số theo Năm</b>',
                      template='plotly_dark')
        fig.update_traces(line=dict(color='#8b5cf6', width=3), 
                          marker=dict(size=8, color='#ec4899', line=dict(width=2, color='white')))
        fig.update_layout(
            margin=dict(l=20, r=20, t=60, b=20), paper_bgcolor='#0f172a', plot_bgcolor='#1e293b',
            font=dict(family='Inter, sans-serif', size=12, color='#e2e8f0'), title_font=dict(size=20, color='#f1f5f9'),
            xaxis=dict(gridcolor='#334155'), yaxis=dict(gridcolor='#334155'),
            hovermode='x unified'
        )
        fig.write_html(f"{CHART_DIR}/8_line_chart.html", **config_plotly)

    # --- 9. SUNBURST ---
    if 'genre' in df.columns and 'platform' in df.columns:
        print("9. Tạo Sunburst...")
        fig = px.sunburst(df, path=['genre', 'platform'], 
                          values='global_sales', title='<b>Sunburst: Phân cấp Genre → Platform</b>',
                          template='plotly_dark', color='global_sales',
                          color_continuous_scale='Rainbow')
        fig.update_layout(
            margin=dict(l=10, r=10, t=60, b=10), paper_bgcolor='#0f172a',
            font=dict(family='Inter, sans-serif', size=11, color='#f1f5f9'),
            title_font=dict(size=20, color='#f1f5f9')
        )
        fig.write_html(f"{CHART_DIR}/9_sunburst.html", **config_plotly)
    
    print("--- Hoàn thành tạo 9 biểu đồ ---")
else:
    print("Bỏ qua BƯỚC 2 vì không có dữ liệu.")


print(f"\n--- BƯỚC 3: Đang tạo Dashboard 1 File (4 Tab): '{REPORT_FILE}' ---")

html_content = f"""
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Phân Tích Doanh Số Game</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        * {{ margin:0; padding:0; box-sizing:border-box; }}
        body {{ 
            font-family:'Inter',sans-serif; 
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color:#f1f5f9; 
            min-height:100vh;
        }}
        .glass-card {{ 
            background:rgba(30,41,59,0.6); 
            backdrop-filter:blur(20px); 
            border:1px solid rgba(148,163,184,0.1);
            border-radius:1.25rem; 
            padding:1.5rem; 
            margin-bottom:2rem;
            transition: all 0.3s ease;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .glass-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(139,92,246,0.2);
            border-color: rgba(139,92,246,0.3);
        }}
        .chart-box {{ 
            height:550px; 
            border-radius:0.75rem; 
            overflow:hidden; 
            background:rgba(15,23,42,0.8);
        }}
        .chart-box iframe {{ width:100%; height:100%; border:none; }}
        .chart-box img {{ 
            width:100%; 
            height:100%; 
            object-fit:contain;
            background: white;
        }}
        
        .tab-button {{
            padding:0.75rem 2rem;
            border-radius:0.75rem;
            font-weight:600;
            cursor:pointer;
            transition: all 0.3s ease;
            border:2px solid transparent;
            background:rgba(51,65,85,0.5);
        }}
        .tab-button:hover {{
            background:rgba(71,85,105,0.7);
            transform:translateY(-2px);
        }}
        .tab-button.active {{
            background:linear-gradient(135deg, #8b5cf6, #ec4899);
            color:white;
            border-color:rgba(139,92,246,0.5);
            box-shadow: 0 8px 20px rgba(139,92,246,0.4);
        }}
        
        .tab-content {{ 
            display:none; 
            animation: fadeIn 0.5s ease; 
        }}
        .tab-content.active {{ 
            display:block; 
        }}
        @keyframes fadeIn {{
            from {{ opacity:0; transform:translateY(10px); }}
            to {{ opacity:1; transform:translateY(0); }}
        }}

        .hero-title {{
            font-size:3.5rem;
            font-weight:900;
            background: linear-gradient(135deg, #8b5cf6, #ec4899, #3b82f6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom:1rem;
            text-align:center;
        }}
        .section-title {{
            font-size:1.75rem;
            font-weight:700;
            margin-bottom:1.5rem;
            padding-left:1rem;
            border-left:5px solid #8b5cf6;
        }}
        .grid-2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(500px,1fr)); gap:2rem; }}
        
        .stat-card {{
            background: linear-gradient(135deg, rgba(139,92,246,0.2), rgba(236,72,153,0.2));
            border-radius:1rem;
            padding:1.5rem;
            text-align:center;
            border:1px solid rgba(139,92,246,0.3);
            overflow-wrap: break-word; 
        }}
        .stat-value {{
            font-size:2.2rem; 
            font-weight:900;
            background: linear-gradient(135deg, #8b5cf6, #ec4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            line-height: 1.2;
            height: 54px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .stat-label {{
            font-size:0.875rem;
            color:#94a3b8;
            margin-top:0.5rem;
        }}

        .analysis-card {{
            background-color: rgba(30, 41, 59, 0.7);
            border-left: 4px solid #8b5cf6;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
            border-radius: 0.5rem;
            color: #cbd5e1;
            line-height: 1.7;
        }}
        .analysis-card h4 {{
            font-size: 1.25rem;
            font-weight: 700;
            color: #c4b5fd;
            margin-bottom: 0.75rem;
        }}
        .analysis-card p {{
            margin-bottom: 1rem;
        }}
        .analysis-card code {{
            background-color: rgba(15, 23, 42, 0.8);
            color: #ec4899;
            padding: 0.2rem 0.5rem;
            border-radius: 0.25rem;
            font-weight: 600;
        }}
        
        @media (max-width:768px) {{
            .hero-title {{ font-size:2rem; }}
            .grid-2 {{ grid-template-columns:1fr; }}
            .tab-button {{ padding:0.5rem 1rem; font-size:0.875rem; }}
            .stat-value {{ height: auto; }}
        }}
    </style>
</head>
<body>
<div class="max-w-7xl mx-auto px-4 py-8">

    <div class="mb-8">
        <h1 class="hero-title">Phân Tích Doanh Số Game</h1>
        <p class="text-center text-slate-400 text-lg">Dữ liệu Video Game Toàn Cầu (VGChartz)</p>
    </div>

    <div class="flex flex-wrap justify-center gap-4 mb-8">
        <button class="tab-button active" onclick="switchTab('overview', this)">Tổng Quan</button>
        <button class="tab-button" onclick="switchTab('correlation', this)">Tương Quan & Xu Hướng</button>
        <button class="tab-button" onclick="switchTab('brand', this)">Thương Hiệu & Nền Tảng</button>
        <button class="tab-button" onclick="switchTab('analysis', this)">Câu Chuyện Dữ Liệu</button>
    </div>

    <div id="tab-overview" class="tab-content active">
        <h2 class="section-title">Tổng Quan Thị Trường</h2>

        <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div class="stat-card">
                <div class="stat-value">{total_sales_str}</div>
                <div class="stat-label">Tổng Doanh Thu Toàn Cầu</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_games_str}</div>
                <div class="stat-label">Tổng Số Game</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{top_game_str}</div>
                <div class="stat-label">Top Game (Doanh thu)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{top_genre_str}</div>
                <div class="stat-label">Top Thể Loại (Số lượng)</div>
            </div>
        </div>

        <div class="glass-card">
            <h3 class="text-xl font-semibold mb-4">Phân Bố Doanh Thu (Histogram)</h3>
            <div class="chart-box">
                <iframe src="{CHART_DIR}/1_histogram.html"></iframe>
            </div>
        </div>
        <div class="grid-2">
            <div class="glass-card">
                <h3 class="text-xl font-semibold mb-4">Doanh Thu theo Thể Loại (Box Plot)</h3>
                <div class="chart-box">
                    <iframe src="{CHART_DIR}/2_box_plot.html"></iframe>
                </div>
            </div>
            <div class="glass-card">
                <h3 class="text-xl font-semibold mb-4">Top 10 Nền Tảng (Violin Plot)</h3>
                <div class="chart-box">
                    <iframe src="{CHART_DIR}/3_violin_plot.html"></iframe>
                </div>
            </div>
        </div>
    </div>

    <div id="tab-correlation" class="tab-content">
        <h2 class="section-title">Tương Quan Thị Trường & Xu Hướng</h2>
        <div class="glass-card">
            <h3 class="text-xl font-semibold mb-4">Tương quan Doanh số Bắc Mỹ (NA) vs Châu Âu (EU)</h3>
            <div class="chart-box">
                <iframe src="{CHART_DIR}/4_scatter_plot.html"></iframe>
            </div>
        </div>
        <div class="grid-2">
            <div class="glass-card">
                <h3 class="text-xl font-semibold mb-4">Ma Trận Tương Quan Doanh Số</h3>
                <div class="chart-box">
                    <img src="{CHART_DIR}/5_heatmap.png" alt="Heatmap Ma Trận Tương Quan">
                </div>
            </div>
            <div class="glass-card">
                <h3 class="text-xl font-semibold mb-4">Xu Hướng Doanh Thu Toàn Cầu Theo Năm</h3>
                <div class="chart-box">
                    <iframe src="{CHART_DIR}/8_line_chart.html"></iframe>
                </div>
            </div>
        </div>
    </div>

    <div id="tab-brand" class="tab-content">
        <h2 class="section-title">Phân Tích Thương Hiệu & Nền Tảng</h2>
        <div class="glass-card">
            <h3 class="text-xl font-semibold mb-4">Thị Phần Nhà Phát Hành (Treemap)</h3>
            <div class="chart-box">
                <iframe src="{CHART_DIR}/6_treemap.html"></iframe>
            </div>
        </div>
        <div class="grid-2">
            <div class="glass-card">
                <h3 class="text-xl font-semibold mb-4">Tên Game Phổ Biến (WordCloud)</h3>
                <div class="chart-box" style="background:#0f172a;">
                    <img src="{CHART_DIR}/7_wordcloud.png" alt="WordCloud Tên Game">
                </div>
            </div>
            <div class="glass-card">
                <h3 class="text-xl font-semibold mb-4">Phân Cấp Thể Loại → Nền Tảng (Sunburst)</h3>
                <div class="chart-box">
                    <iframe src="{CHART_DIR}/9_sunburst.html"></iframe>
                </div>
            </div>
        </div>
    </div>

    <div id="tab-analysis" class="tab-content">
        <h2 class="section-title">Câu Chuyện Dữ Liệu (Phân Tích)</h2>
        <div class="glass-card">
            
            <div class="analysis-card">
                <h4>Heatmap Tương quan (Từ <code>5_heatmap.png</code>) là điểm mấu chốt:</h4>
                <p>Doanh số Bắc Mỹ (NA Sales) và Châu Âu (EU Sales) có mối tương quan <strong>cực kỳ mạnh</strong> với Doanh số Toàn cầu (Global Sales), với hệ số lần lượt là <code>$0.90$</code> và <code>$0.83$</code>.</p>
                <p><strong>Phát hiện quan trọng:</strong> Thị trường Nhật Bản (JP Sales) hoạt động rất khác biệt. Nó chỉ có tương quan yếu với thị trường NA và EU (chỉ <code>$0.27$</code>) và gần như <strong>không tương quan</strong> với các thị trường Khác (Other Sales) (<code>$-0.03$</code>). Điều này cho thấy sở thích chơi game của người Nhật rất độc đáo và không nhất thiết phải giống với phần còn lại của thế giới.</p>
            </div>
            <div class="analysis-card" style="border-left-color: #ec4899;">
                <h4>Ai là "Ông Vua" của ngành Game? (Từ <code>6_treemap.html</code> và <code>7_wordcloud.png</code>):</h4>
                <p>Biểu đồ Treemap cho thấy <strong>Nintendo</strong> chiếm một thị phần khổng lồ, vượt xa các đối thủ khác như Take-Two Interactive, Sony, và Microsoft.</p>
                <p>WordCloud lý giải điều này: các từ "Pokemon", "Mario", "Super", và "Wii" hoàn toàn thống trị, và đây đều là các tài sản trí tuệ (IP) của Nintendo. "Grand Theft Auto" cũng nổi bật, giải thích cho vị trí thứ hai của Take-Two.</p>
            </div>
            <div class="analysis-card" style="border-left-color: #3b82f6;">
                <h4>Thời kỳ Hoàng kim (Từ <code>8_line_chart.html</code>):</h4>
                <p>Biểu đồ đường cho thấy doanh số game toàn cầu đạt đỉnh điểm rõ rệt vào khoảng năm 2008-2010. Đây chính là thời kỳ bùng nổ của hệ máy <strong>Nintendo Wii</strong> và <strong>DS</strong>, vốn sở hữu các game bán chạy nhất mọi thời đại như <i>Wii Sports</i>.</p>
            </div>
            <div class="analysis-card" style="border-left-color: #10b981;">
                <h4>Thể loại nào "Ăn Tiền" nhất? (Từ <code>2_box_plot.html</code>):</h4>
                <p>Biểu đồ Box Plot cho thấy thể loại "Platform" (Đi cảnh) có những game bán chạy ngoại hạng (outlier) cao nhất (như <i>Super Mario Bros.</i>).</p>
                <p>Tuy nhiên, nếu nhìn vào doanh số trung vị (đường kẻ giữa hộp), các thể loại "Shooter" (Bắn súng), "Role-Playing" (Nhập vai) và "Platform" đều có mức doanh số trung bình rất tốt và ổn định.</p>
            </div>

            <h2 class="section-title" style="margin-top: 2rem; margin-bottom: 1.5rem; font-size: 1.5rem; color: #f1f5f9;">Phân Tích Bổ Sung</h2>

            <div class="analysis-card" style="border-left-color: #f97316;">
                <h4>Quy luật "Bom Tấn" của Thị trường (Từ <code>1_histogram.html</code>):</h4>
                <p>Biểu đồ Histogram cho thấy rõ một "Quy luật Lũy thừa" (Power Law). Phần lớn các game (cột bên trái) có doanh số thấp (dưới 5 triệu bản). Trong khi đó, một số lượng rất nhỏ các game "bom tấn" (mega-hits) chiếm trọn phần đuôi bên phải, đạt doanh số 40, 60, và thậm chí hơn 80 triệu bản (như <i>Wii Sports</i>).</p>
                <p><strong>Kết luận:</strong> Đây là một thị trường "được ăn cả, ngã về không". Thành công là hiếm hoi, nhưng khi thành công thì mức độ thành công là cực kỳ lớn.</p>
            </div>
            
            <div class="analysis-card" style="border-left-color: #eab308;">
                <h4>Sức mạnh của Nền tảng (Từ <code>3_violin_plot.html</code>):</h4>
                <p>Biểu đồ Violin cho thấy sự khác biệt lớn về "khả năng tạo hit" của các nền tảng. Các nền tảng của Nintendo (<strong>Wii, GB, DS</strong>) có hình dáng "violin" phình to ở phía trên, cho thấy chúng không chỉ bán được nhiều game mà còn sở hữu những game có doanh số *cao đột biến* (chính là các outliers).</p>
                <p>Trong khi đó, X360 và PS3 có doanh số trung bình ổn định, nhưng thiếu vắng những "ngoại lệ" có thể bán 50-80 triệu bản. Điều này chứng tỏ sức mạnh của tệp khách hàng "đại chúng" (casual) mà Nintendo đã khai thác được trong thời kỳ đó.</p>
            </div>

            <div class="analysis-card" style="border-left-color: #ef4444;">
                <h4>Khẩu vị tương đồng của "Thị trường Phương Tây" (Từ <code>4_scatter_plot.html</code>):</h4>
                <p>Trong khi Heatmap (biểu đồ 5) cho thấy Nhật Bản (JP) là một thị trường riêng biệt, thì biểu đồ Scatter (biểu đồ 4) lại cho thấy điều ngược lại về Bắc Mỹ (NA) và Châu Âu (EU). Có một mối tương quan dương <strong>rất mạnh</strong> (đường xu hướng dốc lên rõ rệt).</p>
                <p><strong>Kết luận:</strong> Một game bán chạy ở Bắc Mỹ gần như *chắc chắn* sẽ bán chạy ở Châu Âu. Hai thị trường này có khẩu vị rất tương đồng và có thể được xem như một khối "Thị trường Phương Tây" thống nhất khi lên kế hoạch phát hành.</p>
            </div>

            <div class="analysis-card" style="border-left-color: #06b6d4;">
                <h4>Mảnh ghép cuối cùng: Thể loại + Nền tảng (Từ <code>9_sunburst.html</code>):</h4>
                <p>Biểu đồ Sunburst kết nối tất cả các thông tin lại với nhau. Nó giải thích *tại sao* một số thể loại lại thành công đến vậy:</p>
                <ul>
                    <li>- <strong>Platform (Đi cảnh)</strong> thành công vì nó gần như là "sân nhà" độc quyền của các hệ máy Nintendo (Wii, DS, GB) - những cỗ máy tạo hit.</li>
                    <li>- <strong>Shooter (Bắn súng)</strong> lại là lãnh địa của X360 và PS3.</li>
                    <li>- <strong>Role-Playing (Nhập vai)</strong> là một "cuộc chiến" thú vị giữa Nintendo (với <i>Pokemon</i> trên GB/DS) và Sony (với <i>Final Fantasy</i> trên PS/PS2).</li>
                </ul>
                <p>Biểu đồ này khẳng định rằng: sự thành công của một game không chỉ phụ thuộc vào thể loại, mà còn phụ thuộc vào việc *chọn đúng nền tảng* cho thể loại đó.</p>
            </div>

        </div>
    </div>

    <footer class="text-center py-8 text-slate-500 text-sm">
        <p>Nguồn dữ liệu: VGChartz • Dashboard được tạo bằng Python, Plotly & Tailwind CSS</p>
    </footer>

</div>
<script>
    function switchTab(tabName, clickedButton) {{
        document.querySelectorAll('.tab-content').forEach(tab => {{
            tab.classList.remove('active');
        }});
        
        document.querySelectorAll('.tab-button').forEach(btn => {{
            btn.classList.remove('active');
        }});
        
        document.getElementById('tab-' + tabName).classList.add('active');
        
        clickedButton.classList.add('active');
    }}
</script>

</body>
</html>
"""
try:
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"\n--- HOÀN THÀNH! (Đã cập nhật Tab 4) ---")
    print(f"Đã tạo thành công dashboard 1 file (4 tab): '{REPORT_FILE}'")
    print("Mở file đó bằng trình duyệt để xem kết quả.")
except Exception as e:
    print(f"\nLỖI khi ghi file HTML: {e}")