import pandas as pd
import numpy as np
import re
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
from datetime import datetime

# 设置中文字体
plt.rcParams['font.family'] = 'LXGW WenKai'
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

# 成就分类关键词
CATEGORIES = {
    '工作学习': ['工作', '学习', '课程', '报告', '脚本', '研究', '技术', '汇报', '述职', '海燕奖', '项目'],
    '社交人际': ['朋友', '聚会', '婚礼', '伴郎', '同事', '聚餐', '聊天', '分享', '帮助', '感情'],
    '健康运动': ['运动', '爬楼', '减重', '健身', '跑步', '锻炼', '健康'],
    '游戏娱乐': ['小丑牌', '游戏', '通关', '战绩', '出牌', '金注'],
    '生活琐事': ['做饭', '打扫', '洗', '扔垃圾', '日记', '整理', '规划', '订票', '酒店'],
    '技能提升': ['学会', '掌握了', '学会了', '首次', '第一次', '突破', '创造'],
}

# 人物链接模式
PERSON_PATTERN = r'\[\[([^\]|]+)(?:\|[^\]]+)?\]\]'


def parse_achievements(filepath: Path) -> list[dict]:
    """解析成就文件，返回每日成就列表"""
    content = filepath.read_text(encoding='utf-8')
    
    # 分割成各个日期的块
    blocks = re.split(r'\n---\s*\n', content)
    
    data = []
    
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        # 提取日期
        date_match = re.search(r'#\s*(\d{4}-\d{2}-\d{2})', block)
        if not date_match:
            continue
        
        date = date_match.group(1)
        
        # 提取成就条目（以数字开头的行）
        achievements = []
        for line in block.split('\n'):
            line = line.strip()
            # 匹配 "1. xxx" 或 "1. " 开头的行
            if re.match(r'^\d+\.\s*', line):
                # 去掉序号
                content_text = re.sub(r'^\d+\.\s*', '', line)
                if content_text:
                    achievements.append(content_text)
        
        if achievements:
            data.append({
                '日期': date,
                '成就数量': len(achievements),
                '成就列表': achievements,
                '原始文本': '\n'.join(achievements)
            })
    
    return data


def classify_achievement(text: str) -> list[str]:
    """对单条成就进行分类"""
    categories = []
    for cat_name, keywords in CATEGORIES.items():
        for kw in keywords:
            if kw in text:
                categories.append(cat_name)
                break
    return categories if categories else ['其他']


def extract_people(text: str) -> list[str]:
    """提取文中提到的人物"""
    matches = re.findall(PERSON_PATTERN, text)
    # 返回显示名（如果有别名则取别名，否则取原名）
    people = []
    for match in matches:
        if '|' in match:
            people.append(match.split('|')[1])
        else:
            people.append(match)
    return people


def analyze_achievements(data: list[dict]) -> pd.DataFrame:
    """分析成就数据"""
    df = pd.DataFrame(data)
    df['日期'] = pd.to_datetime(df['日期'])
    df['月份'] = df['日期'].dt.month
    df['星期'] = df['日期'].dt.dayofweek
    
    # 分类统计
    all_categories = []
    all_people = []
    
    for idx, row in df.iterrows():
        text = row['原始文本']
        
        # 分类
        cats = classify_achievement(text)
        all_categories.extend(cats)
        df.at[idx, '分类'] = '、'.join(cats)
        
        # 人物
        people = extract_people(text)
        all_people.extend(people)
        df.at[idx, '提及人物'] = '、'.join(people) if people else ''
    
    return df, all_categories, all_people


def plot_analysis(df: pd.DataFrame, all_categories: list, all_people: list):
    """绘制分析图表"""
    fig = plt.figure(figsize=(20, 14))
    
    # 1. 每日成就数量趋势
    ax1 = plt.subplot(2, 3, 1)
    ax1.plot(df['日期'], df['成就数量'], marker='o', markersize=3, linewidth=1.5, color='#3498db')
    ax1.axhline(y=df['成就数量'].mean(), color='red', linestyle='--', linewidth=1.5,
                label=f'平均: {df["成就数量"].mean():.1f}件/天')
    ax1.fill_between(df['日期'], 0, df['成就数量'], alpha=0.3, color='#3498db')
    ax1.set_xlabel('日期')
    ax1.set_ylabel('成就数量')
    ax1.set_title('每日成就数量趋势')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # 2. 分类统计（饼图）
    ax2 = plt.subplot(2, 3, 2)
    cat_counter = Counter(all_categories)
    colors = plt.cm.Set3(np.linspace(0, 1, len(cat_counter)))
    wedges, texts, autotexts = ax2.pie(cat_counter.values(), labels=cat_counter.keys(), 
                                        autopct='%1.1f%%', colors=colors, startangle=90)
    ax2.set_title('成就分类占比')
    
    # 3. 月度成就总数
    ax3 = plt.subplot(2, 3, 3)
    monthly_stats = df.groupby('月份').agg({
        '成就数量': ['sum', 'mean', 'count']
    }).round(1)
    monthly_stats.columns = ['总成就', '日均', '记录天数']
    
    months = range(1, 13)
    totals = [monthly_stats.loc[m, '总成就'] if m in monthly_stats.index else 0 for m in months]
    
    bars = ax3.bar([f'{m}月' for m in months], totals, color='#2ecc71', alpha=0.7, edgecolor='black')
    ax3.set_xlabel('月份')
    ax3.set_ylabel('成就总数')
    ax3.set_title('月度成就总数')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # 标注数值
    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                     f'{int(height)}', ha='center', va='bottom', fontsize=9)
    
    # 4. 星期统计
    ax4 = plt.subplot(2, 3, 4)
    weekday_stats = df.groupby('星期')['成就数量'].mean()
    weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    colors = ['#e74c3c' if x < df['成就数量'].mean() else '#2ecc71' for x in weekday_stats.values]
    bars = ax4.bar(weekday_names, weekday_stats.values, color=colors, alpha=0.7, edgecolor='black')
    ax4.axhline(y=df['成就数量'].mean(), color='red', linestyle='--', linewidth=1.5, 
                label=f'平均: {df["成就数量"].mean():.1f}')
    ax4.set_xlabel('星期')
    ax4.set_ylabel('平均成就数')
    ax4.set_title('按星期的平均成就数')
    ax4.legend()
    ax4.grid(True, alpha=0.3, axis='y')
    
    # 5. 高频人物 Top 10
    ax5 = plt.subplot(2, 3, 5)
    if all_people:
        person_counter = Counter(all_people)
        top_people = person_counter.most_common(10)
        names, counts = zip(*top_people)
        bars = ax5.barh(range(len(names)), counts, color='#9b59b6', alpha=0.7, edgecolor='black')
        ax5.set_yticks(range(len(names)))
        ax5.set_yticklabels(names)
        ax5.invert_yaxis()
        ax5.set_xlabel('提及次数')
        ax5.set_title('高频提及人物 Top 10')
        ax5.grid(True, alpha=0.3, axis='x')
        
        # 标注数值
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax5.text(width, bar.get_y() + bar.get_height()/2.,
                     f' {int(width)}', ha='left', va='center', fontsize=9)
    else:
        ax5.text(0.5, 0.5, '无人物数据', ha='center', va='center', transform=ax5.transAxes)
        ax5.set_title('高频提及人物')
    
    # 6. 成就数量分布直方图
    ax6 = plt.subplot(2, 3, 6)
    ax6.hist(df['成就数量'], bins=range(1, df['成就数量'].max()+2), 
             edgecolor='black', color='#f39c12', alpha=0.7, align='left')
    ax6.axvline(x=df['成就数量'].mean(), color='red', linestyle='--', linewidth=2,
                label=f'平均: {df["成就数量"].mean():.1f}')
    ax6.set_xlabel('每日成就数')
    ax6.set_ylabel('天数')
    ax6.set_title('每日成就数量分布')
    ax6.legend()
    ax6.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('achievement_analysis.png', dpi=300, bbox_inches='tight')
    print("图表已保存为 achievement_analysis.png")


def print_stats(df: pd.DataFrame, all_categories: list, all_people: list):
    """打印统计信息"""
    print("\n" + "="*60)
    print("成就数据统计摘要")
    print("="*60)
    
    print(f"\n数据时间范围: {df['日期'].min().strftime('%Y-%m-%d')} 至 {df['日期'].max().strftime('%Y-%m-%d')}")
    print(f"总记录天数: {len(df)} 天")
    print(f"总成就数: {df['成就数量'].sum()} 件")
    
    print(f"\n成就生产力:")
    print(f"  - 日均成就: {df['成就数量'].mean():.2f} 件")
    print(f"  - 最高单日: {df['成就数量'].max()} 件 (日期: {df.loc[df['成就数量'].idxmax(), '日期'].strftime('%Y-%m-%d')})")
    print(f"  - 最低单日: {df['成就数量'].min()} 件")
    
    # 分类统计
    print(f"\n分类统计:")
    cat_counter = Counter(all_categories)
    for cat, count in cat_counter.most_common():
        print(f"  - {cat}: {count} 次")
    
    # 人物统计
    if all_people:
        print(f"\n高频人物 Top 5:")
        person_counter = Counter(all_people)
        for person, count in person_counter.most_common(5):
            print(f"  - {person}: {count} 次")
    
    # 月度统计
    print(f"\n月度统计:")
    monthly = df.groupby('月份')['成就数量'].sum().sort_index()
    for month, total in monthly.items():
        days = df[df['月份'] == month].shape[0]
        print(f"  - {month}月: {total} 件 (记录 {days} 天, 日均 {total/days:.1f})")
    
    # 连续记录
    print(f"\n连续打卡记录:")
    consecutive = 1
    max_consecutive = 1
    dates = sorted(df['日期'].tolist())
    for i in range(1, len(dates)):
        if (dates[i] - dates[i-1]).days == 1:
            consecutive += 1
            max_consecutive = max(max_consecutive, consecutive)
        else:
            consecutive = 1
    print(f"  - 最长连续记录: {max_consecutive} 天")
    
    # 高产出日
    high_output = df[df['成就数量'] >= 5]
    print(f"\n高产出日 (>=5件): {len(high_output)} 天")
    if len(high_output) > 0:
        for _, row in high_output.head(3).iterrows():
            print(f"  - {row['日期'].strftime('%Y-%m-%d')}: {row['成就数量']} 件")
    
    print("\n" + "="*60)
    print("分析完成！")
    print("="*60)


def main():
    # 读取成就文件
    filepath = Path(__file__).parent / '成就_merged.md'
    
    if not filepath.exists():
        print(f"找不到文件: {filepath}")
        return
    
    print(f"正在读取: {filepath}")
    data = parse_achievements(filepath)
    
    if not data:
        print("未找到任何成就数据")
        return
    
    print(f"成功提取 {len(data)} 天的成就记录")
    
    # 分析
    df, all_categories, all_people = analyze_achievements(data)
    
    # 输出统计
    print_stats(df, all_categories, all_people)
    
    # 绘制图表
    plot_analysis(df, all_categories, all_people)
    
    # 保存Excel
    excel_data = df[['日期', '成就数量', '分类', '提及人物']].copy()
    excel_data['日期'] = excel_data['日期'].dt.strftime('%Y-%m-%d')
    excel_data.to_excel("achievement_stats.xlsx", index=False)
    print("\nExcel文件已保存: achievement_stats.xlsx")


if __name__ == '__main__':
    main()
