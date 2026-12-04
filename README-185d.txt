V1.8.5d 測試站專用。覆蓋 admin.html、cloud-check.html、cloud-check.js、.github/workflows/cloud-check.yml。
GitHub Settings > Pages > Build and deployment > Source 改為 GitHub Actions（不是 Deploy from a branch）。
確認沒有其他自訂 Pages 部署 workflow 同時部署。保留原有 Secrets。Actions 手動 Run workflow，確認 check 及 deploy 都成功。
每天台灣 06:00、18:00，周五 04:30；main 更新也觸發。排程可能延遲或停用。
連續備妥從下一發布周開始計算；待驗證、缺連結、過期資料、排程晚於發布日 04:30 均阻止計數。只代表測試站準備狀態，不代表正式站或播放驗證。
若需回復：還原 V1.8.5c HTML/JS 及 V1.8.5b workflow，Pages Source 改回原分支設定。
不修改本機、正式站、LINE 或 API 憑證。尚未實作 LINE 推播及自動重試。
