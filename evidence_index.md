# 第三问画面与输出对照

以下对应关系在解码后的视频中逐帧抽查，并与仓库的图像和 JSON 记录核对。视频时间是这份 31 秒演示的播放位置。

## 实拍纸棋盘

| 视频片段 | 原始照片 | 标注画面 | 对应输出 |
| --- | --- | --- | --- |
| 00:04–00:08 | [照片一](photos/board_1796703453471920700.png) | [标注一](paper_board_check/verification_01.png) | 留出结果第 1 条，重投影 RMS 0.872 像素 |
| 00:08–00:12 | [照片二](photos/board_1796703479857474600.png) | [标注二](paper_board_check/verification_02.png) | 留出结果第 2 条，重投影 RMS 1.435 像素 |
| 00:12–00:16 | [照片三](photos/board_1796703520620066800.png) | [标注三](paper_board_check/verification_03.png) | 留出结果第 3 条，重投影 RMS 1.677 像素 |

输出文件为 [paper_board_verification.json](paper_board_check/paper_board_verification.json)，其中的照片文件名可与上表逐项核对。

## 虚拟棋盘

| 视频片段 | 仿真画面 | 对应输出 |
| --- | --- | --- |
| 00:16–00:21 | [视角一](simulation/results/view_01.png) | 仿真结果 `view: 1`，三维中心误差 0.203 毫米 |
| 00:21–00:26 | [视角二](simulation/results/view_02.png) | 仿真结果 `view: 2`，三维中心误差 0.270 毫米 |
| 00:26–00:31 | [视角三](simulation/results/view_03.png) | 仿真结果 `view: 3`，三维中心误差 0.338 毫米 |

输出文件为 [simulation_results.json](simulation/results/simulation_results.json)，包含棋盘中心 XYZ 与旋转向量。视频画面展示深度、倾角和误差，完整三维分量见 JSON。对称棋盘的平面朝向歧义见 README。

## 旧仿真记录和正式验收

旧归档中有 `pnp_latest.json` 和 `latest.png`，两者的文件修改时间相同，记录来自不同脚本。JSON 的 `frame` 字段用于标记坐标系，现有记录缺可核对的共同帧号和该次完整的题面转角结果。两份旧材料保留为调试参考。第三问正式结果待补。
