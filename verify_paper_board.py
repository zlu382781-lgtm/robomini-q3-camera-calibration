"""Verify a camera calibration on held-out photos of a printed checkerboard."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intrinsics", type=Path, required=True)
    parser.add_argument("--photos", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    calibration = json.loads(args.intrinsics.read_text(encoding="utf-8"))
    board = tuple(calibration["checkerboard_inner_corners"])
    points = np.zeros((board[0] * board[1], 3), dtype=np.float32)
    points[:, :2] = np.mgrid[0:board[0], 0:board[1]].T.reshape(-1, 2) * calibration["square_size_mm"]
    center = points.mean(axis=0)
    matrix = np.array(calibration["camera_matrix"])
    distortion = np.array(calibration["distortion_coefficients"])
    image_size = calibration["image_size_px"]
    args.output.mkdir(parents=True, exist_ok=True)
    checks = []

    for view in calibration["omitted_views"]:
        if view["reason"] != "Held out for verification":
            continue
        name = view["file"]
        frame = cv2.imdecode(np.frombuffer((args.photos / name).read_bytes(), dtype=np.uint8),
                             cv2.IMREAD_COLOR)
        if frame is None or frame.shape[:2] != (image_size["height"], image_size["width"]):
            parser.error(f"Invalid photo or calibration resolution for {name}")
        found, corners = cv2.findChessboardCornersSB(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), board)
        if not found:
            parser.error(f"Checkerboard not found in {name}")

        ok, rotation, translation = cv2.solvePnP(points, corners, matrix, distortion)
        if not ok:
            parser.error(f"Could not fit the checkerboard pose in {name}")
        transform, _ = cv2.Rodrigues(rotation)
        board_center_mm = transform @ center + translation.ravel()
        tilt_deg = np.degrees(np.arccos(np.clip(abs(transform[2, 2]), 0, 1)))
        projected, _ = cv2.projectPoints(points, rotation, translation, matrix, distortion)
        differences = (corners - projected).reshape(-1, 2)
        rms = float(np.sqrt(np.mean(np.sum(differences ** 2, axis=1))))
        checks.append({"file": name, "paper_board_center_in_camera_mm": board_center_mm.tolist(),
                       "paper_board_normal_inclination_deg": float(tilt_deg),
                       "reprojection_rms_px": rms})

        for observed, estimated in zip(corners.reshape(-1, 2), projected.reshape(-1, 2)):
            cv2.circle(frame, tuple(np.rint(observed).astype(int)), 4, (80, 255, 105), 1, cv2.LINE_AA)
            cv2.circle(frame, tuple(np.rint(estimated).astype(int)), 2, (35, 98, 255), -1, cv2.LINE_AA)
        cv2.rectangle(frame, (0, 0), (image_size["width"], 29), (22, 22, 22), -1)
        cv2.putText(frame, f"Paper checkerboard | Reprojection RMS {rms:.2f} px", (12, 21),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (245, 245, 245), 1, cv2.LINE_AA)
        encoded, png = cv2.imencode(".png", frame)
        if not encoded:
            parser.error(f"Could not encode result for {name}")
        (args.output / f"verification_{len(checks):02d}.png").write_bytes(png.tobytes())
        print(f"{name}: estimated board depth {board_center_mm[2]:.1f} mm, RMS {rms:.3f} px")

    if not checks:
        parser.error("The input calibration contains no held-out photos")
    (args.output / "paper_board_verification.json").write_text(
        json.dumps(checks, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
