# ============================================================
#  方框偵探 · 第 2 步：一次過搵四種顏色
#  每種顏色用返第 1 版嘅 R、G、B 規則，逐格檢查，
#  夠大嘅一忽就用同色方框圈住，再寫上英文名。
#
#  程式會一直運行，直至你叫佢停：
#    撳 OpenCV 畫面上面嘅「Q」或者「Esc」，又或者撳「停止」。
# ============================================================

import cv2
import numpy as np

# ---------- 你可以試吓改呢幾個數字 ----------
CAMERA = 0        # 鏡頭編號：0 係第一個鏡頭，1 係第二個
DIFF = 60         # 門檻：一個顏色要大過其他顏色幾多，先算係嗰隻色
MIN_AREA = 800    # 一忽顏色細過呢個面積（像素）就唔圈
# --------------------------------------------

# 方框顏色：OpenCV 嘅次序係 B、G、R
BOX_COLOURS = {"RED": (40, 40, 230), "YELLOW": (30, 200, 240), "GREEN": (60, 170, 60), "BLUE": (220, 110, 40)}


def open_camera(index):
    # Windows 用 DirectShow 開鏡頭會快啲
    camera = cv2.VideoCapture(index, cv2.CAP_DSHOW) if hasattr(cv2, "CAP_DSHOW") else cv2.VideoCapture(index)
    if not camera.isOpened():
        camera = cv2.VideoCapture(index)
    return camera


def main():
    camera = open_camera(CAMERA)
    ok, frame = camera.read()
    if not ok:
        camera.release()
        print("搵唔到鏡頭。請先關閉 AI 鏡頭同其他用緊鏡頭嘅程式，或者將 CAMERA = 0 改做 1，再撳運行。")
        return

    print("方框偵探第 2 步：放紅、黃、綠、藍積木喺鏡頭前面。想停就撳 Q 或者 Esc。")
    try:
        while True:                                     # 一直做，直至撳 Q 或者 Esc
            ok, frame = camera.read()
            if not ok:
                print("鏡頭畫面斷咗，程式停止。")
                break
            frame = cv2.flip(frame, 1)                  # 好似照鏡咁

            b, g, r = [c.astype(int) for c in cv2.split(frame)]
            rules = {                                   # 同第 1 版一樣嘅規則
                "RED": (r > g + DIFF) & (r > b + DIFF),
                "YELLOW": (r > b + DIFF) & (g > b + DIFF) & (abs(r - g) < DIFF),
                "GREEN": (g > r + DIFF) & (g > b),
                "BLUE": (b > r + DIFF) & (b > g),
            }
            for name, ok_pixels in rules.items():
                mask = ok_pixels.astype(np.uint8) * 255  # 黑白圖：白色 = 係呢隻色
                colour = BOX_COLOURS[name]
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for c in contours:
                    if cv2.contourArea(c) < MIN_AREA:
                        continue                        # 太細，唔理佢
                    x, y, w, h = cv2.boundingRect(c)
                    cv2.rectangle(frame, (x, y), (x + w, y + h), colour, 3)
                    cv2.putText(frame, name, (x, max(20, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, colour, 2)

            h, w = frame.shape[:2]
            cv2.rectangle(frame, (w - 140, h - 40), (w, h), (30, 30, 30), -1)          # 右下角提示點樣停
            cv2.putText(frame, "Q = stop", (w - 130, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("Box Detective", frame)

            key = cv2.waitKey(30) & 0xFF
            if key in (ord("q"), ord("Q"), 27):         # 27 係 Esc 掣
                break
    finally:
        camera.release()                                # 唔再用鏡頭，交返俾其他程式

    cv2.destroyAllWindows()
    print("第 2 步完成！")


if __name__ == "__main__":
    main()
