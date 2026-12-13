# 美妝競品價格與促銷監控儀表板
### Competitor Price Intelligence Dashboard for Skincare Brands

這是一個專為**企業管理（營銷）**學生設計的 Final Bonus 專案。

## 專案說明
本儀表板模擬美妝保養品牌的價格與促銷監控，幫助行銷人員快速了解：
- 競品價格走勢
- 促銷頻率與折扣幅度
- 各通路價格差異
- 簡單的行銷洞察建議

## 如何部署（重要）

### 1. 建立 GitHub Repository
1. 到 [GitHub](https://github.com) 登入你的帳號
2. 點右上角 **New repository**
3. Repository name 可填：`skincare-competitor-price-dashboard`
4. 選擇 **Public**
5. 不要勾選 README（我們已經有了）
6. 點 Create repository

### 2. 上傳檔案
把這個資料夾裡的三個檔案上傳到你的 GitHub repo：
- `app.py`
- `competitor_prices.csv`
- `requirements.txt`

（可以用 GitHub 網頁直接上傳，或用 Git）

### 3. 部署到 Streamlit Community Cloud（免費）
1. 前往 👉 https://share.streamlit.io
2. 用 GitHub 帳號登入
3. 點 **Create app**
4. 選擇你的 repository
5. Main file path 填：`app.py`
6. 點 **Deploy**

幾分鐘後就會得到一個公開網址，例如：
`https://skincare-competitor-price-dashboard.streamlit.app`

這個公開網址就是你 3 分鐘 Demo 要用的。

## 本地測試（可選）
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 專案亮點（報告時可強調）
- 與營銷高度相關：競品監控是品牌行銷與定價策略的核心工作
- 有實際商業價值：中小美妝品牌或代理商可直接使用類似工具
- 視覺化清楚 + 自動產生洞察建議
- 完全免費部署，有公開網址
