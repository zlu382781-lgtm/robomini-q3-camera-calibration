# ROBOMINI 第 3 项 · 相机标定与纸质棋盘位姿验证

[标定照片检查图](capture_review.jpg) · [初步相机内参](camera_intrinsics_preliminary.json) · [留出照片位姿结果](paper_board_check/paper_board_verification.json)

![留出照片的观测角点与重投影位置](paper_board_check/verification_03.png)

USB 相机工作分辨率为 640×480。用 9×6 个内角点的纸质棋盘采集了 19 张照片，单格按实测 17.4 毫米计算。全量初步标定的重投影均方根误差约为 1.35 像素。用其中 16 张重新估计内参后，在另外 3 张照片上拟合纸质棋盘相对于相机的位姿，重投影误差分别为 0.87、1.43 和 1.68 像素。

纸张在部分照片中有弯曲。深度和倾角是估计值，未用外部量具对比。本仓库展示的是相机标定和纸质棋盘位姿实验，正式机关位姿和装置转角仍待验收。

## 复现

在仓库根目录安装依赖并执行。

```text
python -m pip install -r requirements.txt
python calibrate_checkerboard.py --square-mm 17.4 --output camera_intrinsics_preliminary.json
python calibrate_checkerboard.py --square-mm 17.4 --output camera_intrinsics_holdout.json --exclude board_1796703453471920700.png board_1796703479857474600.png board_1796703520620066800.png
python verify_paper_board.py --intrinsics camera_intrinsics_holdout.json --photos photos --output paper_board_check
```
