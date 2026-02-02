# 🚀 GitHub 上傳指南

## 準備工作

### 1. 確保已安裝 Git
```bash
git --version
```

### 2. 設定 Git (如果還沒設定)
```bash
git config --global user.name "泰翔"
git config --global user.email "你的email@gmail.com"
```

## 🌟 上傳到 GitHub

### 1. 在 GitHub 建立新 Repository
- 前往 https://github.com/new
- Repository name: `taiwan-stock-analyzer`
- 設為 Public 或 Private (看你喜好)
- **不要**勾選 "Add a README file" (我們已經有了)
- 點擊 "Create repository"

### 2. 本地初始化並上傳
```bash
# 進入專案目錄
cd /Users/tonyhuang/.openclaw/workspace/taiwan_stock_analyzer

# 初始化 Git
git init

# 添加所有檔案
git add .

# 第一次 commit
git commit -m "🎉 Initial commit: 台股投資組合分析工具

✨ Features:
- 日線/週線雙重技術分析
- 成交量權重評估
- K線圖自動生成
- 6級投資建議系統
- 針對7支持股優化

🎯 監控標的: 0056, 2330, 2454, 2412, 2317, 1503, 3293"

# 連接到 GitHub (記得替換成你的用戶名)
git remote add origin https://github.com/你的用戶名/taiwan-stock-analyzer.git

# 推送到 GitHub
git push -u origin main
```

## 📝 後續更新

每次修改程式後：
```bash
git add .
git commit -m "📝 更新說明"
git push
```

## 🔧 常用指令

```bash
# 查看狀態
git status

# 查看歷史
git log --oneline

# 建立新分支 (實驗功能時)
git checkout -b feature/新功能

# 切換分支
git checkout main
```

---

晚上9點後照著這個步驟做就可以了！有問題隨時找我 😊