# GitHub 上传指南

## 第一步：在 GitHub 创建仓库

1. 打开 https://github.com/new
2. 填写信息：
   - **Repository name**: `YearInReview`（或你喜欢的名字）
   - **Description**: 个人年度数据分析系统 - 用 Markdown 记录日常，用 Python 生成洞察
   - **Public** 或 **Private**（建议选 Public，可以展示）
   - ✅ 勾选 "Add a README file"（等下会覆盖）
3. 点击 **Create repository**

## 第二步：本地初始化并推送

在项目根目录打开终端，依次执行：

```bash
# 1. 初始化 Git 仓库
git init

# 2. 添加所有文件到暂存区
git add .

# 3. 提交（创建第一个版本）
git commit -m "feat: initial release - Year In Review data analysis tool"

# 4. 关联远程仓库（替换 YOUR_USERNAME 为你的 GitHub 用户名）
git remote add origin https://github.com/YOUR_USERNAME/YearInReview.git

# 5. 推送到 GitHub
git branch -M main
git push -u origin main
```

## 第三步：验证

刷新 GitHub 页面，应该能看到所有文件了。

## 常用命令（后续更新用）

```bash
# 查看修改状态
git status

# 添加修改的文件
git add .

# 提交修改
git commit -m "描述这次修改的内容"

# 推送到 GitHub
git push
```

## 如果已经创建过 GitHub 仓库

直接执行第二步即可。

## 如果遇到问题

1. **提示 "fatal: not a git repository"** → 先执行 `git init`
2. **提示 "remote origin already exists"** → 执行 `git remote remove origin` 再重新添加
3. **提示权限错误** → 检查是否配置了 GitHub 登录凭证
