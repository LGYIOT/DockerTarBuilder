# Sheep Detection and Counting (YOLOv8)

本项目是一个基于 **Python + YOLOv8 (Ultralytics) + PyTorch + OpenCV** 的羊群检测与自动计数系统。
核心流程：
1. 准备并标注羊群数据集（YOLO 格式）。
2. 使用 `train.py` 训练目标检测模型。
3. 使用 `predict.py` 对图片进行检测并自动统计羊只数量。

---

## 1. 项目结构

```text
DockerTarBuilder/
├── datasets/
│   └── sheep/
│       ├── data.yaml
│       ├── images/
│       │   ├── train/
│       │   └── val/
│       └── labels/
│           ├── train/
│           └── val/
├── outputs/
├── runs/
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── counter.py
│   ├── detector.py
│   └── trainer.py
├── train.py
├── predict.py
└── requirements.txt
```

---

## 2. 环境安装

建议使用 Python 3.9+。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> 若你有 NVIDIA GPU，可根据本机 CUDA 版本安装对应 PyTorch 版本以获得更快训练速度。

---

## 3. 数据采集与标注（YOLO 格式）

1. 从网络收集羊群图片，按训练集/验证集划分。
2. 使用 LabelImg（或同类工具）进行标注，保存为 YOLO 格式。
3. 确保目录结构如下：

```text
datasets/sheep/
├── images/
│   ├── train/
│   │   ├── img1.jpg
│   │   └── ...
│   └── val/
│       ├── img2.jpg
│       └── ...
└── labels/
    ├── train/
    │   ├── img1.txt
    │   └── ...
    └── val/
        ├── img2.txt
        └── ...
```

YOLO 标签每行格式：

```text
<class_id> <x_center> <y_center> <width> <height>
```

其中坐标是相对比例（0~1）。本项目默认单类别：`sheep`（类别 id 为 0）。

---

## 4. 数据配置文件

`datasets/sheep/data.yaml` 示例：

```yaml
path: datasets/sheep
train: images/train
val: images/val
nc: 1
names: [sheep]
```

---

## 5. 训练模型

执行：

```bash
python train.py --data datasets/sheep/data.yaml --model yolov8n.pt --epochs 100 --imgsz 640 --batch 16
```

训练完成后，权重通常输出在：

```text
runs/detect/train/weights/best.pt
```

---

## 6. 检测与计数

执行：

```bash
python predict.py --weights runs/detect/train/weights/best.pt --image path/to/sheep.jpg --conf 0.25
```

程序会：
- 加载训练好的 YOLOv8 模型。
- 对输入图片进行羊只检测。
- 通过检测框数量统计羊只数量。
- 在图片上绘制检测框和 `Sheep Count: N` 文本。
- 将结果图保存到 `outputs/` 目录。

---

## 7. 模块说明

- `src/trainer.py`：封装 YOLOv8 训练流程。
- `src/detector.py`：封装模型加载、检测和可视化保存。
- `src/counter.py`：封装目标计数逻辑（统计检测框数量）。
- `train.py`：训练入口脚本。
- `predict.py`：推理与计数入口脚本。

---

## 8. 常见问题

1. **找不到 `best.pt`**：请先完成训练，或检查 `runs/detect/.../weights/` 是否存在。
2. **检测结果不理想**：可增加数据量、提升标注质量、调大模型（如 `yolov8s.pt`）和训练轮次。
3. **显存不足**：降低 `--batch` 或 `--imgsz`。

---

## 9. 许可证

项目遵循仓库中的 `LICENSE`。
