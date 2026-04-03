✔ Classification
train model (EfficientNet)
nhận diện giống chó
✔ Explainability
Grad-CAM -> model nhìn vào đâu
✔ Feature-level learning
pseudo parts (tai, mặt, lông)
✔ Prototype learning
vector đại diện cho từng giống
✔ Hybrid inference
suy luận nghi lai bằng:
top-k
khoảng cách feature

# COLAB HYBRID 4 STEP (BẢN DỄ CHẠY TỪ ĐẦU)

Khuyên dùng: EfficientNet-B0 hoặc B2

Mục tiêu: copy đúng từng cell theo thứ tự A -> I là chạy được.

Lưu ý học thuật quan trọng:

- Kết quả "nghi lai" trong pipeline này là suy luận theo tương đồng hình thái.
- Không phải kết luận di truyền (DNA).
- Nếu báo cáo đồ án, cần ghi rõ đây là hệ gợi ý ứng viên lai.

## A) Chuẩn bị trên Google Drive

Trong `MyDrive/DogHybrid` cần có đúng 2 file:

- `dog-breeds-dataset.zip`
- `hybrid_breed_pipeline.py`

> `hybrid_breed_pipeline.py` là file Python, KHÔNG dùng `unzip` cho file này.

## B) Setup Colab (chạy 1 lần đầu phiên)

```python
!pip -q install torch torchvision opencv-python tqdm pillow

from google.colab import drive
drive.mount('/content/drive')

!mkdir -p /content/project

# unzip dataset (ghi đè không hỏi)
!unzip -oq "/content/drive/MyDrive/DogHybrid/dog-breeds-dataset.zip" -d /content/project

# xoá thư mục ẩn .git nếu có (tránh lỗi ImageFolder)
!rm -rf /content/project/dog-breeds-dataset/.git

# copy script vào máy ảo
!cp -f "/content/drive/MyDrive/DogHybrid/hybrid_breed_pipeline.py" /content/project/

%cd /content/project
!python hybrid_breed_pipeline.py --help
```

Nếu thấy lệnh `train, gradcam, prototypes, infer` là OK.

## C) Tách train/test (bắt buộc để đánh giá đúng)

```python
import os, glob, random, shutil

src = "/content/project/dog-breeds-dataset"
train_root = "/content/project/dog-breeds-train"
test_root = "/content/project/dog-breeds-test"

test_ratio = 0.2
seed = 42
random.seed(seed)

for d in [train_root, test_root]:
  if os.path.exists(d):
    shutil.rmtree(d)
  os.makedirs(d, exist_ok=True)

classes = [c for c in os.listdir(src) if os.path.isdir(os.path.join(src, c))]
classes.sort()

for cls in classes:
  cls_dir = os.path.join(src, cls)
  imgs = []
  for ext in ["*.jpg","*.jpeg","*.png","*.bmp","*.webp","*.JPG","*.JPEG","*.PNG"]:
    imgs.extend(glob.glob(os.path.join(cls_dir, ext)))
  if not imgs:
    continue

  random.shuffle(imgs)
  n_test = max(1, int(len(imgs) * test_ratio)) if len(imgs) > 1 else 0
  test_imgs = imgs[:n_test]
  train_imgs = imgs[n_test:]

  os.makedirs(os.path.join(train_root, cls), exist_ok=True)
  os.makedirs(os.path.join(test_root, cls), exist_ok=True)

  for p in train_imgs:
    shutil.copy2(p, os.path.join(train_root, cls, os.path.basename(p)))
  for p in test_imgs:
    shutil.copy2(p, os.path.join(test_root, cls, os.path.basename(p)))

print("Done split")
print("train:", sum(len(files) for _,_,files in os.walk(train_root)))
print("test :", sum(len(files) for _,_,files in os.walk(test_root)))
```

## D) Train mới (khuyến nghị lưu thẳng lên Drive)

```python
!python hybrid_breed_pipeline.py train \
  --data-dir "/content/project/dog-breeds-train" \
  --output-dir "/content/drive/MyDrive/DogHybrid/outputs/classifier" \
  --arch efficientnet_b0 \
  --epochs 60 \
  --batch-size 32 \
  --img-size 224 \
  --workers 1 \
  --device 0
```

## E) Resume khi bị ngắt phiên / đổi tài khoản Colab

```python
!python hybrid_breed_pipeline.py train \
  --data-dir "/content/project/dog-breeds-train" \
  --output-dir "/content/drive/MyDrive/DogHybrid/outputs/classifier" \
  --arch efficientnet_b0 \
  --epochs 60 \
  --batch-size 32 \
  --img-size 224 \
  --workers 1 \
  --device 0 \
  --resume
```

## F) Kiểm tra checkpoint đã lưu lên Drive chưa

```python
!ls -lah "/content/drive/MyDrive/DogHybrid/outputs/classifier"
```

Bạn cần thấy tối thiểu:

- `last_classifier.pth`
- `best_classifier.pth` (sau khi có epoch tốt hơn)
- `class_to_idx.json` (sau khi train kết thúc)

## G) Chạy Grad-CAM + pseudo parts

```python
!python hybrid_breed_pipeline.py gradcam \
  --data-dir "/content/project/dog-breeds-train" \
  --ckpt "/content/drive/MyDrive/DogHybrid/outputs/classifier/best_classifier.pth" \
  --heatmap-out "/content/drive/MyDrive/DogHybrid/outputs/gradcam_mean" \
  --parts-out "/content/drive/MyDrive/DogHybrid/outputs/pseudo_parts" \
  --max-per-class 40 \
  --threshold 0.65 \
  --save-individual-parts \
  --workers 1 \
  --device 0
```

## H) Build prototypes

```python
!python hybrid_breed_pipeline.py prototypes \
  --data-dir "/content/project/dog-breeds-train" \
  --ckpt "/content/drive/MyDrive/DogHybrid/outputs/classifier/best_classifier.pth" \
  --output-dir "/content/drive/MyDrive/DogHybrid/outputs/prototypes" \
  --batch-size 128 \
  --workers 1 \
  --device 0
```

## I) Inference ảnh test (đúng tập test đã tách)

```python
# Lấy ngẫu nhiên 1 ảnh trong TEST set
import glob, random
imgs = glob.glob("/content/project/dog-breeds-test/*/*.*")
test_img = random.choice(imgs)
print("Test image:", test_img)
```

```python
# Infer ảnh vừa chọn
!python hybrid_breed_pipeline.py infer \
  --image "$test_img" \
  --ckpt "/content/drive/MyDrive/DogHybrid/outputs/classifier/best_classifier.pth" \
  --prototypes "/content/drive/MyDrive/DogHybrid/outputs/prototypes/class_prototypes.npy" \
  --topk 5 \
  --min-score 0.55 \
  --min-score-2 0.50 \
  --max-gap 0.12 \
  --min-ratio 0.88 \
  --min-mean-score 0.53 \
  --device 0
```

```python
# Chạy thêm cell này để hiện ảnh vừa test:
import matplotlib.pyplot as plt
from PIL import Image

img = Image.open(test_img).convert("RGB")
plt.figure(figsize=(6,6))
plt.imshow(img)
plt.axis("off")
plt.title(test_img.split("/")[-2])
plt.show()
```

## J) Chạy benchmark nhiều cấu hình ngưỡng (khuyến nghị cho báo cáo)

```python
import glob, os, re, csv, subprocess
from collections import defaultdict

ckpt = "/content/drive/MyDrive/DogHybrid/outputs/classifier/best_classifier.pth"
proto = "/content/drive/MyDrive/DogHybrid/outputs/prototypes/class_prototypes.npy"
test_imgs = glob.glob("/content/project/dog-breeds-test/*/*.*")

configs = [
  ("strict", 0.70, 0.70, 0.08, 0.90, 0.60),
  ("balanced", 0.55, 0.50, 0.12, 0.88, 0.53),
  ("sensitive", 0.40, 0.35, 0.15, 0.85, 0.45),
]

rows = []
for img in test_imgs:
  for name, min_s, min_s2, max_gap, min_ratio, min_mean in configs:
    cmd = [
      "python", "hybrid_breed_pipeline.py", "infer",
      "--image", img,
      "--ckpt", ckpt,
      "--prototypes", proto,
      "--topk", "5",
      "--min-score", str(min_s),
      "--min-score-2", str(min_s2),
      "--max-gap", str(max_gap),
      "--min-ratio", str(min_ratio),
      "--min-mean-score", str(min_mean),
      "--device", "0",
    ]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    is_hybrid = 1 if "Suspected hybrid" in out else 0
    rows.append([name, img, is_hybrid])

os.makedirs("/content/drive/MyDrive/DogHybrid/outputs/eval", exist_ok=True)
with open("/content/drive/MyDrive/DogHybrid/outputs/eval/hybrid_eval_quick.csv", "w", newline="", encoding="utf-8") as f:
  w = csv.writer(f)
  w.writerow(["config", "image", "is_hybrid"])
  w.writerows(rows)

print("Saved: /content/drive/MyDrive/DogHybrid/outputs/eval/hybrid_eval_quick.csv")
```

## Lỗi thường gặp (fix nhanh)

1. `End-of-central-directory signature not found`

- Bạn đang `unzip` nhầm file `.py`.
- Sửa: `cp` thay vì `unzip`.

2. `replace ... ? [y]es, [n]o ...`

- Bạn unzip lặp lại cùng thư mục.
- Sửa: dùng `unzip -oq`.

3. `Found no valid file for the classes .git`

- Dataset có thư mục `.git`.
- Sửa: `!rm -rf /content/project/dog-breeds-dataset/.git`

4. Hết RAM/GPU

- Giảm `--batch-size` xuống `8` hoặc `16`
- Giảm `--workers` còn `1`
- Giữ `--img-size 192`

5. Kết quả nghi lai có vẻ "quá tự tin"

- Đây là heuristic theo ảnh, không phải ADN.
- Điều chỉnh lại: `--min-score`, `--min-score-2`, `--max-gap`, `--min-ratio`, `--min-mean-score`.

## Gợi ý chạy ổn định nhất

- Luôn để `--output-dir` nằm trong `/content/drive/MyDrive/...`
- Mỗi phiên mới: chạy lại cell B trước
- Khi bị ngắt: chạy cell E (`--resume`)
- Luôn đánh giá trên `dog-breeds-test`, không dùng lại train set để test.
