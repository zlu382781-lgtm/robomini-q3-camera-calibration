"""Render a virtual paper checkerboard and verify pose estimates against known values."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


VIEWS = (
    ((-28, 20, 240), (7, 10, 0)),
    ((31, 27, 315), (15, -18, 7)),
    ((0, 6, 390), (-23, 17, -10)),
)
DISTORTION = np.zeros(5)
HALF_TURN_ABOUT_BOARD_NORMAL = np.diag([-1, -1, 1])


def inclination(rotation):
    transform, _ = cv2.Rodrigues(rotation)
    return float(np.degrees(np.arccos(np.clip(abs(transform[2, 2]), 0, 1))))


def rotation_distance_degrees(first, second):
    relative = first @ second.T
    cosine = np.clip((np.trace(relative) - 1) / 2, -1, 1)
    return float(np.degrees(np.arccos(cosine)))


def draw_board(image_size, camera, square_mm, rotation, translation):
    width, height = image_size
    image = np.full((2 * height, 2 * width, 3), (95, 101, 112), dtype=np.uint8)
    render_camera = camera.copy()
    render_camera[:2] *= 2

    def draw_rectangle(x0, y0, x1, y1, shade):
        rectangle = np.array([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]) * square_mm
        projected, _ = cv2.projectPoints(rectangle, rotation, translation, render_camera, DISTORTION)
        polygon = np.rint(projected.reshape(4, 2)).astype(np.int32)
        cv2.fillConvexPoly(image, polygon, (shade, shade, shade), cv2.LINE_AA)

    draw_rectangle(-1.7, -1.7, 9.7, 6.7, 250)
    for row in range(7):
        for column in range(10):
            if (row + column) % 2 == 0:
                draw_rectangle(column - 1, row - 1, column, row, 16)
    return cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)


def caption(frame, text, position, scale=0.75, color=(244, 247, 247)):
    cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, scale, color, 2, cv2.LINE_AA)


def make_slide(image, detected, case):
    frame = np.full((720, 1280, 3), (41, 32, 24), dtype=np.uint8)
    caption(frame, f"Virtual checkerboard  /  View {case['view']} of 3", (35, 64), 1.05)
    caption(frame, "Rendered camera frame and detected corners", (35, 118), .72, (193, 225, 123))
    view_image = image.copy()
    cv2.drawChessboardCorners(view_image, (9, 6), detected, True)
    frame[144:624, 35:675] = view_image
    x = 724
    caption(frame, "KNOWN vs ESTIMATED", (x, 175), .76, (193, 225, 123))
    caption(frame, f"Depth: {case['true_center_depth_mm']:.1f} / {case['estimated_center_depth_mm']:.1f} mm", (x, 243))
    caption(frame, f"Tilt:  {case['true_tilt_deg']:.2f} / {case['estimated_tilt_deg']:.2f} deg", (x, 293))
    caption(frame, f"Center error: {case['center_error_mm']:.2f} mm", (x, 373))
    caption(frame, f"Tilt error: {case['tilt_error_deg']:.2f} deg", (x, 425))
    caption(frame, f"Reprojection RMS: {case['reprojection_rms_px']:.2f} px", (x, 477))
    caption(frame, "Ideal pinhole simulation  |  No lens distortion or real-camera noise", (35, 687), .65, (190, 200, 202))
    return frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intrinsics", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    model = json.loads(args.intrinsics.read_text(encoding="utf-8"))
    camera = np.array(model["camera_matrix"], dtype=np.float64)
    image_size = (model["image_size_px"]["width"], model["image_size_px"]["height"])
    if image_size != (640, 480):
        parser.error("This demonstration uses the recorded 640 x 480 calibration")
    square_mm = float(model["square_size_mm"])
    args.output.mkdir(parents=True, exist_ok=True)
    points = np.zeros((54, 3), dtype=np.float64)
    points[:, :2] = np.mgrid[0:9, 0:6].T.reshape(-1, 2) * square_mm
    center = points.mean(axis=0)

    mp4 = args.output / "simulated_board_pose_demo.mp4"
    writer = cv2.VideoWriter(str(mp4), cv2.VideoWriter_fourcc(*"mp4v"), 15, (1280, 720))
    if not writer.isOpened():
        parser.error(f"Cannot create {mp4}")

    results = []
    try:
        for index, (true_center, angles) in enumerate(VIEWS, 1):
            rotation = np.deg2rad(angles)
            transform, _ = cv2.Rodrigues(rotation)
            translation = np.array(true_center) - transform @ center
            image = draw_board(image_size, camera, square_mm, rotation, translation)
            found, detected = cv2.findChessboardCornersSB(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), (9, 6))
            if not found:
                parser.error(f"Virtual view {index} did not yield 54 checkerboard corners")
            ok, recovered_rotation, recovered_translation = cv2.solvePnP(points, detected, camera, DISTORTION)
            if not ok:
                parser.error(f"Pose estimation failed in virtual view {index}")
            recovered_transform, _ = cv2.Rodrigues(recovered_rotation)
            recovered_center = recovered_transform @ center + recovered_translation.ravel()
            recovered_tilt = inclination(recovered_rotation)
            true_tilt = inclination(rotation)
            projected, _ = cv2.projectPoints(points, recovered_rotation, recovered_translation, camera, DISTORTION)
            residual = (projected - detected).reshape(-1, 2)
            direct_rotation_error = rotation_distance_degrees(recovered_transform, transform)
            reversed_rotation_error = rotation_distance_degrees(
                recovered_transform @ HALF_TURN_ABOUT_BOARD_NORMAL, transform
            )
            symmetry_adjusted_error = min(direct_rotation_error, reversed_rotation_error)

            case = {"view": index, "true_center_depth_mm": true_center[2],
                    "estimated_center_depth_mm": float(recovered_center[2]),
                    "true_center_xyz_mm": list(true_center),
                    "estimated_center_xyz_mm": recovered_center.tolist(),
                    "true_board_rotation_vector_rad": rotation.tolist(),
                    "estimated_board_rotation_vector_rad": recovered_rotation.ravel().tolist(),
                    "board_rotation_error_deg": direct_rotation_error,
                    "rotation_error_up_to_checkerboard_symmetry_deg": symmetry_adjusted_error,
                    "true_tilt_deg": true_tilt, "estimated_tilt_deg": recovered_tilt,
                    "center_error_mm": float(np.linalg.norm(recovered_center - true_center)),
                    "tilt_error_deg": abs(recovered_tilt - true_tilt),
                    "reprojection_rms_px": float(np.sqrt(np.mean(np.sum(residual ** 2, axis=1))))}
            results.append(case)
            slide = make_slide(image, detected, case)
            encoded, png = cv2.imencode(".png", slide)
            if not encoded:
                parser.error(f"Cannot encode result for virtual view {index}")
            (args.output / f"view_{index:02d}.png").write_bytes(png.tobytes())
            for _ in range(75):
                writer.write(slide)
    finally:
        writer.release()

    report = {"camera_model": "Ideal pinhole camera using the fitted intrinsic matrix",
              "position_reference": "Checkerboard center in the camera coordinate frame",
              "orientation_reference": "Rotation of the checkerboard axes into the camera coordinate frame",
              "orientation_ambiguity": "The unmarked board has a 180-degree in-plane symmetry",
              "rendered_distortion_coefficients": DISTORTION.tolist(),
              "image_size_px": list(image_size), "square_mm": square_mm, "views": results}
    (args.output / "simulation_results.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
