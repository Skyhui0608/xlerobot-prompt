# ============================================================
#  方框偵探 · 第 2 堂（第 2 版：自動圈住積木）
#  第 1 版淨係睇中間個方格；今次電腦會逐格像素檢查，
#  用返同一套 R、G、B 規則，搵出每一忽同色嘅地方，
#  再用方框圈住佢，寫上顏色名，仲會數埋有幾多粒。
#
#  程式會一直運行，直至你叫佢停：
#    撳 OpenCV 畫面上面嘅「Q」或者「Esc」，又或者撳「停止」。
# ============================================================

import time

import cv2
import numpy as np

# ---------- 你可以試吓改呢幾個數字 ----------
CAMERA = 0        # 鏡頭編號：0 係第一個鏡頭，1 係第二個
DIFF = 60         # 門檻：逐格睇要嚴格啲，一個顏色要大過其他顏色 60 先算
MIN_AREA = 800    # 一忽顏色細過呢個面積（像素）就唔圈，避免圈到雜點
# --------------------------------------------

# 英文名：(中文名, 方框顏色)。OpenCV 嘅顏色次序係 B、G、R
COLOURS = {
    "RED": ("紅色", (40, 40, 230)),
    "YELLOW": ("黃色", (30, 200, 240)),
    "GREEN": ("綠色", (60, 170, 60)),
    "BLUE": ("藍色", (220, 110, 40)),
}


def open_camera(index):
    # Windows 用 DirectShow 開鏡頭會快啲
    camera = cv2.VideoCapture(index, cv2.CAP_DSHOW) if hasattr(cv2, "CAP_DSHOW") else cv2.VideoCapture(index)
    if not camera.isOpened():
        camera = cv2.VideoCapture(index)
    return camera


def colour_masks(frame):
    """逐格像素檢查，每種顏色整一張黑白圖：白色 = 係呢隻色。"""
    smooth = cv2.GaussianBlur(frame, (5, 5), 0)          # 輕輕模糊，減少雜色
    b, g, r = [c.astype(int) for c in cv2.split(smooth)]  # OpenCV 次序係 B、G、R
    rules = {                                             # 同第 1 版一樣嘅規則
        "RED": (r > g + DIFF) & (r > b + DIFF),
        "YELLOW": (r > b + DIFF) & (g > b + DIFF) & (abs(r - g) < DIFF),
        "GREEN": (g > r + DIFF) & (g > b),
        "BLUE": (b > r + DIFF) & (b > g),
    }
    tidy = np.ones((5, 5), np.uint8)
    masks = {}
    for name, ok in rules.items():
        mask = ok.astype(np.uint8) * 255                  # True 變白色，False 變黑色
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, tidy)  # 清走細碎白點
        masks[name] = mask
    return masks


def draw_label(frame, text, x, y, colour):
    """喺方框上面寫英文名，加個同色嘅底，容易睇。"""
    (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    top = max(0, y - th - 10)
    cv2.rectangle(frame, (x, top), (x + tw + 10, top + th + 10), colour, -1)
    cv2.putText(frame, text, (x + 5, top + th + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def main():
    camera = open_camera(CAMERA)
    ok, frame = camera.read()
    if not ok:
        camera.release()
        print("搵唔到鏡頭。請先關閉 AI 鏡頭同其他用緊鏡頭嘅程式，或者將 CAMERA = 0 改做 1，再撳運行。")
        return

    print("方框偵探開始！將幾粒唔同顏色嘅積木放喺鏡頭前面。")
    print("程式會一直運行。想停：撳畫面上面嘅 Q 或者 Esc，又或者撳「停止」。")
    last_print = 0.0

    try:
        while True:                                     # 一直做，直至撳 Q 或者 Esc
            ok, frame = camera.read()
            if not ok:
                print("鏡頭畫面斷咗，程式停止。")
                break
            frame = cv2.flip(frame, 1)                  # 好似照鏡咁
            counts = {}

            for name, mask in colour_masks(frame).items():
                colour = COLOURS[name][1]
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                counts[name] = 0
                for c in contours:                      # 每一忽白色就係一粒積木
                    if cv2.contourArea(c) < MIN_AREA:
                        continue                        # 太細，可能只係雜點
                    x, y, w, h = cv2.boundingRect(c)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), colour, 3)
                    draw_label(frame, name, x, y, colour)
                    counts[name] += 1

            # 左上角：每種顏色圈到幾多粒
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 36), (30, 30, 30), -1)
            x = 10
            for name, (_, colour) in COLOURS.items():
                text = f"{name} {counts[name]}"
                cv2.putText(frame, text, (x, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.65, colour, 2)
                x += cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)[0][0] + 24
            h, w = frame.shape[:2]
            cv2.rectangle(frame, (w - 140, h - 40), (w, h), (30, 30, 30), -1)          # 右下角提示點樣停
            cv2.putText(frame, "Q = stop", (w - 130, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("Box Detective", frame)

            now = time.time()
            if now - last_print > 1:                    # 每秒報告一次
                found = "，".join(f"{COLOURS[n][0]} {k} 粒" for n, k in counts.items() if k)
                print(f"圈到 {sum(counts.values())} 粒積木：{found or '未見到積木'}")
                last_print = now

            key = cv2.waitKey(30) & 0xFF
            if key in (ord("q"), ord("Q"), 27):         # 27 係 Esc 掣
                break
    finally:
        camera.release()                                # 唔再用鏡頭，交返俾其他程式

    cv2.destroyAllWindows()
    print("方框偵探完成，辛苦晒！")


if __name__ == "__main__":
    main()
