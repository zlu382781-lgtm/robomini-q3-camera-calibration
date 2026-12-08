# ROBOMINI 第 3 项 · 虚拟棋盘位姿演示

[观看 15 秒仿真视频](simulation/results/simulated_board_pose_demo.mp4) · [查看仿真数据](simulation/results/simulation_results.json)

![虚拟棋盘仿真视角与结果对照](simulation/results/view_03.png)

## 仿真位姿验证

使用 USB 相机在 640×480 下取得的内参矩阵建立虚拟针孔相机。仿真预设三个不同位置和倾角，渲染虚拟棋盘，再从图像重新找出 54 个内角点，估计棋盘的深度和倾角。程序读入角点、棋盘尺寸和相机内参，预设位姿用于结果对照。

| 视角 | 深度真值（毫米） | 深度估计（毫米） | 棋盘倾角误差（度） |
| --- | ---: | ---: | ---: |
| 1 | 240 | 239.96 | 0.032 |
| 2 | 315 | 314.91 | 0.028 |
| 3 | 390 | 389.79 | 0.058 |

最大深度误差约 0.21 毫米，最大倾角误差约 0.06 度。渲染与解算使用同一内参，仿真畸变为零。这些数字是理想虚拟画面下的误差。演示覆盖虚拟棋盘的位姿解算，正式机关位姿和装置转角仍待验收。

安装 `requirements.txt` 中的依赖，在仓库根目录运行下面的命令。输出包括视频、三张视角对照图和结果 JSON。

```text
python simulation/simulate_checkerboard_pose.py --intrinsics camera_intrinsics_preliminary.json
```

## 实拍标定依据

[标定照片检查图](capture_review.jpg) · [初步相机内参](camera_intrinsics_preliminary.json) · [留出照片位姿结果](paper_board_check/paper_board_verification.json)

USB 相机工作分辨率为 640×480。用 9×6 个内角点的纸质棋盘采集了 19 张照片，单格按实测 17.4 毫米计算。全量初步标定的重投影均方根误差约为 1.35 像素。用其中 16 张重新估计内参后，在另外 3 张照片上拟合纸质棋盘相对于相机的位姿，重投影误差分别为 0.87、1.43 和 1.68 像素。

纸张在部分照片中有弯曲。此处的实拍深度和倾角是估计值，未用外部量具对比。

### 复现实拍标定

在仓库根目录安装依赖并执行。

```text
python -m pip install -r requirements.txt
python calibrate_checkerboard.py --square-mm 17.4 --output camera_intrinsics_preliminary.json
python calibrate_checkerboard.py --square-mm 17.4 --output camera_intrinsics_holdout.json --exclude board_1796703453471920700.png board_1796703479857474600.png board_1796703520620066800.png
python verify_paper_board.py --intrinsics camera_intrinsics_holdout.json --photos photos --output paper_board_check
```
