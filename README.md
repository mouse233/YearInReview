# 📊 Year In Review

一个轻量级的个人年度数据分析系统，用 Markdown 记录日常，用 Python 生成洞察。

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue?logo=python" />
  <img src="https://img.shields.io/badge/Pandas-数据处理-green?logo=pandas" />
  <img src="https://img.shields.io/badge/Matplotlib-可视化-orange?logo=python" />
</p>

---

## ✨ 核心理念

每天记录三个维度：

- **🙏 感恩** —— 记录值得感激的人与事
- **😊 情绪** —— 标记当天的情绪状态
- **🏆 成就** —— 记录完成的事情

年终时，运行脚本即可生成丰富的数据分析和可视化报告。

---

## 🚀 快速开始

### 安装依赖

```bash
pip install pandas numpy matplotlib seaborn scipy openpyxl
```

### 工作流

```bash
# 1. 日常记录
# 在 日记/YYYY-MM-DD.md 中记录当天内容

# 2. 提取分段
python extract_diary_sections.py

# 3. 合并文件
python merge_md.py

# 4. 运行分析
python emotion.py        # 情绪分析
python achievement.py    # 成就分析
python gratitude.py      # 感恩分析
python correlation_analysis.py  # 关联分析
```

---

## 📁 项目结构

```
YearInReview/
├── 日记/                     # 原始日记（未包含，涉及隐私）
├── 情绪/                     # 情绪记录
├── 感恩/                     # 感恩记录
├── 成就/                     # 成就记录
├── 情绪_merged.md            # 合并后的情绪记录
├── 感恩_merged.md            # 合并后的感恩记录
├── 成就_merged.md            # 合并后的成就记录
├── emotion.py                # 情绪数据分析
├── achievement.py            # 成就数据分析
├── gratitude.py              # 感恩数据分析
├── correlation_analysis.py   # 关联分析
├── merge_md.py               # 文件合并工具
├── extract_diary_sections.py # 分段提取工具
└── AGENTS.md                 # 开发文档
```

---

## 📝 记录格式

### 日记文件

文件名：`日记/2025-01-01.md`

```markdown
# 2025-01-01

## 情绪
- 今天总体来说是 #开心 的
- 但工作有点 #焦虑

## 感恩
1. 感激 [[朋友]] 的帮助
2. 感激家人的支持

## 成就
1. 完成了项目文档
2. 去健身房锻炼
```

### 提取后的分段文件

```markdown
# 2025-09-27

- 今天总体来说是非常的 #开心 和 #梦幻
```

---

## 📊 分析能力

| 分析类型 | 输出 |
|---------|------|
| 情绪趋势 | 情绪热力图、时间序列图、词云 |
| 成就统计 | 分类统计、生产力趋势、关键词分析 |
| 感恩分析 | 高频人物、月度趋势 |
| 关联分析 | 情绪-成就-感恩相关性热力图 |

---

## ⚠️ 隐私保护

本项目遵循**代码开源，数据私有**的原则：

- ✅ 所有代码和分析脚本已开源
- ❌ **不包含任何真实个人数据**（日记、情绪、感恩、成就记录均为虚构示例）
- 🔒 `.gitignore` 已配置，防止个人数据被意外提交

如果你要使用本系统，请在本地创建以下目录：
```bash
mkdir 日记 情绪 感恩 成就
```

记录格式可参考 `examples/` 目录下的虚构示例。

---

## 🤝 相关工具

- 与 [Obsidian](https://obsidian.md/) 等 Markdown 笔记软件兼容
- 支持 Obsidian 双向链接语法 `[[人物名]]`

---

## 📜 License

MIT
