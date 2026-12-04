V1.8.5a 測試站增量包
將所有檔案依原路徑上傳到 bible-reading-web-test main。.github/workflows/cloud-check.yml 可用 GitHub Add file / Create new file 建立。
Actions → Bible cloud check (test) → Run workflow → main。確認成功並下載 cloud-check-result artifact。
注意：GITHUB_TOKEN 推送可能不觸發 GitHub Pages 分支部署。若管理頁仍無結果，下載 artifact 並手動上傳 latest.json 到 cloud-status/latest.json，以正常提交觸發 Pages。下一版再整合 Pages 自動部署。
不修改 admin.js、LINE、正式站、本機快照。不要從舊本機平台重新部署 admin.html，否則可能覆蓋入口。
