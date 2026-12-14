# ============================================================
#  RGB 顏色偵探 · 第 2 堂（第 1 版：睇中間方格）
#  鏡頭睇住畫面中間個方格，計出入面嘅 R（紅）G（綠）B（藍）數值，
#  再用「邊個數最大」去估係咩顏色。
#
#  程式會一直運行，直至你叫佢停：
#    撳 OpenCV 畫面上面嘅「Q」或者「Esc」，又或者撳「停止」。
#  開唔到鏡頭？先關咗「AI 鏡頭」同其他用緊鏡頭嘅程式，
#  再試吓將下面 CAMERA = 0 改做 1。
# ============================================================

import time

import cv2

# ---------- 你可以試吓改呢幾個數字 ----------
CAMERA = 0        # 鏡頭編號：0 係第一個鏡頭，1 係第二個
BOX = 120         # 中間方格有幾大（像素）
DIFF = 40         # 門檻：一個顏色要大過其他顏色幾多，先算係嗰隻色
# --------------------------------------------

# 畫面上用英文顯示（OpenCV 畫面顯示唔到中文），輸出就用中文
NAMES = {
    "RED": ("紅色", (40, 40, 230)),
    "YELLOW": ("黃色", (40, 200, 230)),
    "GREEN": ("綠色", (60, 170, 60)),
    "BLUE": ("藍色", (220, 110, 40)),
    "NOT SURE": ("唔肯定（白、灰、黑或者混色）", (140, 140, 140)),
}


def guess(r, g, b):
    """用 R、G、B 三個數字估顏色。"""
    if r > g + DIFF and r > b + DIFF:
        return "RED"
    if r > b + DIFF and g > b + DIFF and abs(r - g) < DIFF:
        return "YELLOW"
    if g > r + DIFF and g > b:
        return "GREEN"
    if b > r + DIFF and b > g:
        return "BLUE"
    return "NOT SURE"


def open_camera(index):
    # Windows 用 DirectShow 開鏡頭會快啲
    camera = cv2.VideoCapture(index, cv2.CAP_DSHOW) if hasattr(cv2, "CAP_DSHOW") else cv2.VideoCapture(index)
    if not camera.isOpened():
        camera = cv2.VideoCapture(index)
    return camera


def bar(frame, x, y, value, colour, letter):
    """喺畫面左上角畫一條數值棒。"""
    cv2.putText(frame, letter, (x, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.rectangle(frame, (x + 24, y), (x + 24 + 255, y + 20), (60, 60, 60), -1)
    cv2.rectangle(frame, (x + 24, y), (x + 24 + int(value), y + 20), colour, -1)
    cv2.putText(frame, str(int(value)), (x + 290, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def main():
    camera = open_camera(CAMERA)
    ok, frame = camera.read()
    if not ok:
        camera.release()
        print("搵唔到鏡頭。請先關閉 AI 鏡頭同其他用緊鏡頭嘅程式，或者將 CAMERA = 0 改做 1，再撳運行。")
        return

    print("RGB 顏色偵探開始！將積木放喺畫面中間個方格入面。")
    print("程式會一直運行。想停：撳畫面上面嘅 Q 或者 Esc，又或者撳「停止」。")
    last_answer, last_print = "", 0.0

    try:
        while True:                                     # 一直做，直至撳 Q 或者 Esc
            ok, frame = camera.read()
            if not ok:
                print("鏡頭畫面斷咗，程式停止。")
                break
            frame = cv2.flip(frame, 1)                  # 好似照鏡咁，左右唔會調轉
            h, w = frame.shape[:2]
            x1, y1 = (w - BOX) // 2, (h - BOX) // 2
            x2, y2 = x1 + BOX, y1 + BOX

            # OpenCV 嘅次序係 B、G、R，所以要倒轉讀
            b, g, r = cv2.mean(frame[y1:y2, x1:x2])[:3]
            answer = guess(r, g, b)
            name, colour = NAMES[answer]

            cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 4)
            cv2.rectangle(frame, (0, 0), (360, 120), (30, 30, 30), -1)
            bar(frame, 10, 10, r, (60, 60, 230), "R")
            bar(frame, 10, 42, g, (60, 180, 60), "G")
            bar(frame, 10, 74, b, (220, 120, 50), "B")
            cv2.putText(frame, answer, (x1, y2 + 40), cv2.FONT_HERSHEY_SIMPLEX, 1.1, colour, 3)
            cv2.rectangle(frame, (w - 140, h - 40), (w, h), (30, 30, 30), -1)          # 右下角提示點樣停
            cv2.putText(frame, "Q = stop", (w - 130, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("RGB Color Detective", frame)

            now = time.time()
            if answer != last_answer or now - last_print > 3:
                print(f"我睇到：{name}　R={r:.0f}　G={g:.0f}　B={b:.0f}")
                last_answer, last_print = answer, now

            key = cv2.waitKey(30) & 0xFF
            if key in (ord("q"), ord("Q"), 27):         # 27 係 Esc 掣
                break
    finally:
        camera.release()                                # 唔再用鏡頭，交返俾其他程式

    cv2.destroyAllWindows()
    print("顏色偵探完成，辛苦晒！")


if __name__ == "__main__":
    main()
