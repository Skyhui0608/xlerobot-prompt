# ============================================================
#  方框偵探 · 第 1 步：淨係搵紅色
#  電腦逐格像素檢查：R 大過 G 同 B 好多 → 白色，唔係 → 黑色。
#  白色連埋一忽，就係一粒紅積木，用方框圈住佢。
#  右邊黑白圖就係「電腦眼中嘅紅色」。
#
#  程式會一直運行，直至你叫佢停：
#    撳 OpenCV 畫面上面嘅「Q」或者「Esc」，又或者撳「停止」。
# ============================================================

import cv2
import numpy as np

# ---------- 你可以試吓改呢幾個數字 ----------
CAMERA = 0        # 鏡頭編號：0 係第一個鏡頭，1 係第二個
DIFF = 60         # 門檻：R 要大過 G 同 B 幾多，先算係紅色
MIN_AREA = 800    # 一忽紅色細過呢個面積（像素）就唔圈
# --------------------------------------------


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

    print("方框偵探第 1 步：將紅色積木放喺鏡頭前面。想停就撳 Q 或者 Esc。")
    try:
        while True:                                     # 一直做，直至撳 Q 或者 Esc
            ok, frame = camera.read()
            if not ok:
                print("鏡頭畫面斷咗，程式停止。")
                break
            frame = cv2.flip(frame, 1)                  # 好似照鏡咁

            # 逐格檢查：OpenCV 嘅次序係 B、G、R
            b, g, r = [c.astype(int) for c in cv2.split(frame)]
            red = (r > g + DIFF) & (r > b + DIFF)       # 係紅色 → True
            mask = red.astype(np.uint8) * 255           # True 變白色，False 變黑色

            # 搵出一忽忽白色，夠大就用方框圈住
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in contours:
                if cv2.contourArea(c) < MIN_AREA:
                    continue                            # 太細，唔理佢
                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (40, 40, 230), 3)
                cv2.putText(frame, "RED", (x, max(20, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (40, 40, 230), 2)

            # 左邊：鏡頭畫面；右邊：黑白圖。並排放喺同一個畫面
            view = np.hstack([frame, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)])
            cv2.putText(view, "Q = stop", (view.shape[1] - 130, view.shape[0] - 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("Box Detective", view)

            key = cv2.waitKey(30) & 0xFF
            if key in (ord("q"), ord("Q"), 27):         # 27 係 Esc 掣
                break
    finally:
        camera.release()                                # 唔再用鏡頭，交返俾其他程式

    cv2.destroyAllWindows()
    print("第 1 步完成！")


if __name__ == "__main__":
    main()
