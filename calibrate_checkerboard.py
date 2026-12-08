"""Estimate USB camera intrinsics from photos of a printed checkerboard."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


BOARD = (9, 6)
ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photos", type=Path, default=ROOT / "photos")
    parser.add_argument("--square-mm", type=float, required=True)
    parser.add_argument("--exclude", nargs="*", default=[], help="photo names held out from the fit")
    parser.add_argument("--output", type=Path, default=ROOT / "camera_intrinsics.json")
    args = parser.parse_args()
    if not np.isfinite(args.square_mm) or args.square_mm <= 0:
        parser.error("Square side length must be a positive value in millimetres")

    files = sorted(args.photos.glob("*.png"))
    missing = set(args.exclude).difference(file.name for file in files)
    if missing:
        parser.error(f"Held-out photos not found: {', '.join(sorted(missing))}")
    points = np.zeros((BOARD[0] * BOARD[1], 3), dtype=np.float32)
    points[:, :2] = np.mgrid[0:BOARD[0], 0:BOARD[1]].T.reshape(-1, 2) * args.square_mm
    size = None
    accepted = []
    omitted = []
    corners = []

    for file in files:
        if file.name in args.exclude:
            omitted.append({"file": file.name, "reason": "Held out for verification"})
            continue
        frame = cv2.imdecode(np.frombuffer(file.read_bytes(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
        if frame is None:
            omitted.append({"file": file.name, "reason": "Cannot decode"})
            continue
        if size is not None and frame.shape[::-1] != size:
            parser.error(f"Mixed image sizes found in {file.name}. Use photos from one camera mode.")
        found, detected = cv2.findChessboardCornersSB(frame, BOARD)
        if not found:
            omitted.append({"file": file.name, "reason": "54 inner corners not found"})
            continue
        size = frame.shape[::-1]
        accepted.append(file.name)
        corners.append(detected)

    if len(accepted) < 3:
        parser.error(f"Only {len(accepted)} usable views found in {args.photos}. Capture more positions and angles.")

    rms, matrix, distortion, rotations, translations = cv2.calibrateCamera(
        [points] * len(accepted), corners, size, None, None
    )
    view_errors = []
    for name, actual, rotation, translation in zip(accepted, corners, rotations, translations):
        projected, _ = cv2.projectPoints(points, rotation, translation, matrix, distortion)
        residuals = (projected - actual).reshape(-1, 2)
        error = float(np.sqrt(np.mean(np.sum(residuals ** 2, axis=1))))
        view_errors.append({"file": name, "reprojection_rms_px": error})

    all_points = np.vstack(corners).reshape(-1, 2)
    report = {
        "image_size_px": {"width": size[0], "height": size[1]},
        "checkerboard_inner_corners": list(BOARD),
        "square_size_mm": args.square_mm,
        "views_used": len(accepted),
        "omitted_views": omitted,
        "camera_matrix": matrix.tolist(),
        "distortion_model": ["k1", "k2", "p1", "p2", "k3"],
        "distortion_coefficients": distortion.ravel().tolist(),
        "reprojection_rms_px": float(rms),
        "corner_bounds_px": {"min_xy": all_points.min(axis=0).tolist(),
                             "max_xy": all_points.max(axis=0).tolist()},
        "per_view": view_errors,
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Used {len(accepted)}/{len(files)} photos at {size[0]}x{size[1]}")
    print(f"Reprojection RMS: {rms:.3f} px")
    print(f"Saved {args.output.resolve()}")


if __name__ == "__main__":
    main()
