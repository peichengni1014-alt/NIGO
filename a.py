import os
import subprocess
import sys
import time
from pathlib import Path

import cv2


# 影片檔放在與程式相同資料夾
VIDEO_PATH = Path(__file__).with_name(
    "bad_apple.mp4"
)
ASCII_CHARS = "@%#*+=-:. "
FRAME_WIDTH = 80
# 用旗標避免子行程再次開新視窗
CHILD_FLAG = "--ascii-child"


def frame_to_ascii(gray_frame, width: int) -> str:
    src_h, src_w = gray_frame.shape
    # 文字字元通常比像素高，乘上 0.55 修正顯示比例
    dst_h = max(1, int(width * (src_h / src_w) * 0.55))
    resized = cv2.resize(gray_frame, (width, dst_h), interpolation=cv2.INTER_AREA)

    levels = len(ASCII_CHARS) - 1
    lines = []
    for row in resized:
        # 依亮度把 0~255 映射到 ASCII 字元層級
        line = "".join(ASCII_CHARS[(int(pixel) * levels) // 255] for pixel in row)
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    cap = cv2.VideoCapture(str(VIDEO_PATH))
    if not cap.isOpened():
        raise SystemExit(1)

    # 優先跟隨原影片 FPS，抓不到就退回 30 FPS
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_delay = 1 / 30 if fps <= 0 else 1 / fps

    while True:
        tick = time.perf_counter()
        ok, frame = cap.read()
        if not ok:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        ascii_frame = frame_to_ascii(gray, FRAME_WIDTH)
        # 清空終端後只印出當前 ASCII 影格
        os.system("cls")
        print(ascii_frame, end="")

        remain = frame_delay - (time.perf_counter() - tick)
        if remain > 0:
            time.sleep(remain)

    cap.release()


def relaunch_in_new_console_if_needed() -> None:
    # 僅在 Windows 執行；非 Windows 不做任何事
    if os.name != "nt":
        return
    # 子行程已在新視窗內，避免無限遞迴開窗
    if CHILD_FLAG in sys.argv:
        return

    # 主行程只負責開一個新終端機，真正播放由子行程執行
    subprocess.Popen(
        [sys.executable, str(Path(__file__)), CHILD_FLAG],
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    raise SystemExit(0)


if __name__ == "__main__":
    relaunch_in_new_console_if_needed()
    main()
