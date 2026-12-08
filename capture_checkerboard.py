"""Capture unmarked USB-camera photos of a 9 x 6 inner-corner checkerboard."""

import argparse
import time
from pathlib import Path

import cv2


WINDOW = "Checkerboard Capture"
BOARD_SIZE = (9, 6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", type=int, default=1, help="camera index")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "photos")
    args = parser.parse_args()

    camera = cv2.VideoCapture(args.device)
    saved = 0
    status = "Place the whole checkerboard in view"
    try:
        if not camera.isOpened():
            parser.exit(1, f"Cannot open camera {args.device}.\n")

        while True:
            ok, frame = camera.read()
            if not ok or frame is None:
                parser.exit(1, "Cannot read the camera image.\n")

            height, width = frame.shape[:2]
            preview = frame.copy()
            lines = (f"{width}x{height} | Saved: {saved} | S: capture | Q: quit", status)
            for y, line in zip((24, 49), lines):
                cv2.putText(preview, line, (10, y), cv2.FONT_HERSHEY_SIMPLEX,
                            0.55, (10, 10, 10), 4, cv2.LINE_AA)
                cv2.putText(preview, line, (10, y), cv2.FONT_HERSHEY_SIMPLEX,
                            0.55, (245, 245, 245), 1, cv2.LINE_AA)
            cv2.imshow(WINDOW, preview)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
            if key != ord("s"):
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            found, _ = cv2.findChessboardCornersSB(gray, BOARD_SIZE)
            if not found:
                status = "Board not found. Keep it flat, still and fully visible."
                continue

            ok, png = cv2.imencode(".png", frame)
            if not ok:
                parser.exit(1, "Cannot encode the calibration image.\n")
            args.output.mkdir(parents=True, exist_ok=True)
            path = args.output / f"board_{time.time_ns()}.png"
            path.write_bytes(png.tobytes())
            saved += 1
            status = "54 corners found. Photo saved. Move the board for the next photo."
            print(f"Saved {path.resolve()}", flush=True)
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
