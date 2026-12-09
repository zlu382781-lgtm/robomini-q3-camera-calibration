# ROBOMINI 第 3 项 · 相机标定与棋盘位姿验证

[观看 31 秒实拍与仿真演示](checkerboard_pose_review.mp4) · [查看仿真数据](simulation/results/simulation_results.json)

![虚拟棋盘仿真视角与结果对照](simulation/results/view_03.png)

展示视频先给出实拍棋盘的留出照片、角点拟合和误差，再展示三个带预设真值的虚拟棋盘视角。正式目标的位姿及题面要求的转角结果仍待补。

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

### 2026 年 12 月 9 日五组留出复核

将 19 张原有照片按文件名排序，依次分到 5 组。每轮留出一组，使用其余 15 或 16 张照片重新标定，再用该轮标定结果检查留出的照片。每张照片都作为留出样本检查了一次，19 张均成功识别棋盘并完成拟合。

| 组 | 标定照片 | 留出照片 | 留出重投影 RMS 范围（像素） |
| --- | ---: | ---: | ---: |
| 1 | 15 | 4 | 0.865–1.690 |
| 2 | 15 | 4 | 0.884–2.491 |
| 3 | 15 | 4 | 0.656–2.868 |
| 4 | 15 | 4 | 0.863–1.520 |
| 5 | 16 | 3 | 0.927–1.295 |

19 张留出照片的重投影 RMS 中位数为 1.165 像素。复核使用同一批纸质棋盘和现有标定、验证脚本，结果衡量角点拟合效果。纸张平整度和实物位姿精度仍缺独立量具对照。

### 复现实拍标定

在仓库根目录安装依赖并执行。

```text
python -m pip install -r requirements.txt
python calibrate_checkerboard.py --square-mm 17.4 --output camera_intrinsics_preliminary.json
python calibrate_checkerboard.py --square-mm 17.4 --output camera_intrinsics_holdout.json --exclude board_1796703453471920700.png board_1796703479857474600.png board_1796703520620066800.png
python verify_paper_board.py --intrinsics camera_intrinsics_holdout.json --photos photos --output paper_board_check
```
