# ============================================================
#  AI 顏色分類 · 第 2 堂
#  用你在 Teachable Machine 訓練好的「模型 B：橙色／白色／其他」，
#  機械人會說出它看到甚麼顏色，再轉向左邊（橙色）或右邊（白色）。
#
#  運行之前：
#    1. 在「Python 編程」按「AI 設定」，匯入你的模型，再選做「目前模型」
#    2. 按「開啟 AI 鏡頭」
#    3. 上面選「電腦試玩」，再按「喺電腦試玩」
# ============================================================

from molekiu_robot import Robot

# ---------- 你可以試試改這幾個數字 ----------
SURE = 80        # 信心值要達到多少 % 才轉動（0 至 100）
TURN = 20        # 轉多少度
ROUNDS = 20      # 看多少次（大約每次 1 至 5 秒）
# --------------------------------------------


def colour_of(label):
    """把模型的類別名變成「橙色／白色／其他」。類別名有「橙」或 orange，就算橙色。"""
    text = label.lower()
    if "其他" in text or "other" in text:
        return "其他"
    if "橙" in text or "orange" in text:
        return "橙色"
    if "白" in text or "white" in text:
        return "白色"
    return "其他"


with Robot() as robot:
    robot.say("AI 顏色分類開始！將積木放喺鏡頭前面。")
    last = ""
    for _ in range(ROUNDS):
        label = robot.class_label()        # 模型認為是哪一類
        score = robot.confidence()         # 有多肯定（0 至 100）
        colour = colour_of(label)

        if score < SURE:
            robot.say(f"我唔肯定……（{label} {score:.0f}%）")
        elif colour == last:
            robot.say(f"仲係{colour}（{score:.0f}%）")
        else:
            robot.say(f"我見到{colour}！（{label} {score:.0f}%）")
            if colour == "橙色":
                robot.arm("left", "shoulder_pan", TURN)       # 橙色：轉左
                robot.gripper("left", 80)
                robot.wait(0.5)
                robot.arm("left", "shoulder_pan", -TURN)      # 轉回中間
            elif colour == "白色":
                robot.arm("left", "shoulder_pan", -TURN)      # 白色：轉右
                robot.gripper("left", 80)
                robot.wait(0.5)
                robot.arm("left", "shoulder_pan", TURN)       # 轉回中間
            last = colour
        robot.wait(1)

    robot.say("完成！你嘅 AI 分到幾多粒積木？")
