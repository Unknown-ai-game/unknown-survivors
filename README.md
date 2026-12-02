# 霧燈紀行 · Mistlantern

**[立即遊玩《霧燈紀行》](https://irons163.github.io/ro-like-survivors/)** · **[下載單機版 ZIP（v1.0.0）](https://github.com/irons163/ro-like-survivors/releases/download/v1.0.0/Mistlantern-Offline.zip)**

開啟瀏覽器即可用訪客身分玩單機。

## 啟動

準備 Python 3。在 macOS 雙擊 `start-local.command`，啟動器會開啟瀏覽器。也可以在專案目錄執行下列指令。

```sh
python3 serve_local.py
```

開啟本機遊戲後，使用「訪客」建立角色，找微光渡口廣場的遠征隊長，即可進入第一關「金穗草原」。遊戲和素材隨發行檔提供，角色進度儲存在瀏覽器。[本機遊戲](http://127.0.0.1:8765/)

固定使用同一個本機網址即可沿用該網址的存檔。如果預設的 8765 連接埠已被占用，可用 `python3 serve_local.py --port 8766` 換一個連接埠。不同連接埠各有自己的存檔。

## GitHub Pages 網頁版

Pages 的發布根目錄使用 `ro-survivors-frontend-2026-12-02/` 的內容，讓其中的 `index.html` 位於部署成品的第一層。網站支援專案網址的 `/ro-like-survivors/` 子路徑。

開啟網頁後可直接以訪客身分遊玩單機。Pages 提供靜態遊戲檔，玩家只需要瀏覽器。角色進度依網址儲存在瀏覽器，網頁版與本機版各有自己的存檔。
