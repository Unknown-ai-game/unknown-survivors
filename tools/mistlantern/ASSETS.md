# 霧燈紀行素材

角色素材涵蓋 29 個職業形態的男女版本與 147 套髮型。劍士用護甲與劍呈現近戰定位，魔法師用長袍與法杖，弓手用輕斗篷與弓，服事用儀杖，盜賊用短皮甲與匕首，商人用長外套與斜背包。隱藏、進階與騎乘職業也有各自的裝備輪廓、色盤與動作圖集。

金穗草原使用碎石小徑與枝葉，燧石城堡使用石柱、城垛與暖色燈火，空晶洞窟使用深灰藍岩床、積水與冷色晶簇。19 張地圖在既有關卡的座標和事件介面上使用新地表、路線、場景物件與環境音。

新作曲與音效由 `audio.py` 產生。〈Gold Between the Reeds〉用 88 BPM 的笛聲和撥弦伴奏，〈An Echo Cuts the Slate〉用 74 BPM 的鐘音留出空間，〈The Flintward Hold〉用 108 BPM 的弦樂推進，〈Ember Standard〉用 146 BPM 的銅管和鼓聲烘托首領戰。環境音由 `lands.py` 產生。共 13 首配樂、366 個音效與 19 段環境音。

## 主視覺

使用 ImageGen 從文字生成一張原創插畫。主視覺位於遊戲的 `splash/mistlantern.jpg`，分享圖位於 `splash/mistlantern-share.jpg`。

> Create an entirely original 3:2 landscape title-screen illustration for a retro pixel-art fantasy adventure called Mistlantern (no text or typography). Scene: an emerald-green hooded light-leather ranger, full length from the back in the middle right, holding a wooden recurve bow and carrying a russet quiver, gazing down a wildflower meadow toward a layered silver-stone castle and arched bridge. An amber hand-lantern hangs from a timber trail marker and lights the cloak. In the blue green distance a far cave mouth sits among slate hills. Late afternoon with gold grass, teal shadows, small clear pixel clusters and rich hand-pixelled 32-bit RPG environmental art, strong atmosphere and a clear silhouette. Preserve dark simple negative space across the left quarter and around the top-left for UI. Art only, no text, no emblems, no frame, no resemblance to a specific existing video game, no copied characters or outfits.

## 重建與驗證

素材工具使用 Python、Pillow 和 NumPy，配樂輸出另需 FFmpeg。一般啟動遊戲只需要 Python 3。各工具的參數可用 `--help` 查詢。修改素材後執行 `cache.py` 更新快取版本，再執行 `audit.py` 檢查素材引用、地圖二進位資料與音訊格式。
