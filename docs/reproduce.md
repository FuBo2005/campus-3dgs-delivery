# Воспроизведение / 复现指南

从原始影像到可查看的高斯模型。本文档只写**我们实际跑过的步骤**；未验证的部分明确标为 `TODO`。

参考运行：`floor_imop_v3`（1400 帧，50000 迭代，单卡 RTX 4090 24 GB，耗时约 2 h 34 min）。
其 `cfg_args` 与训练日志中的参数已抄录在下文，可作对照。

---

## 0. 前置条件 / Предварительные требования

| 项 | 要求 |
|---|---|
| GPU | ≥ 24 GB 显存（1 MP–2 MP 分辨率、1400 相机量级） |
| CUDA | 11.8（驱动 ≥ 520） |
| COLMAP | 3.11.1，需带 CUDA 编译（`colmap -h` 应显示 `with CUDA`） |
| 磁盘 | 系统盘放代码，数据集与输出放数据盘（容器内为 `/root/autodl-tmp`） |

环境安装：

```bash
conda env create -f environment.yml
conda activate 3dgs
```

然后克隆并打补丁（**必须**，见 [patches/README.md](../patches/README.md)），
编译三个 submodule：

```bash
git clone https://github.com/graphdeco-inria/gaussian-splatting --recursive
cd gaussian-splatting
git checkout 54c035f7834b564019656c3e3fcc3646292f727d
git apply ../campus-3dgs-delivery/patches/0001-convert-sequential-matcher.patch
git apply ../campus-3dgs-delivery/patches/0002-train-save-interval.patch
pip install submodules/diff-gaussian-rasterization submodules/simple-knn submodules/fused-ssim
```

> 环境提示：AutoDL 镜像的 `/etc/profile.d/autodl.env.sh` 会 `export OMP_NUM_THREADS=0`，
> 导致 torch 导入时打印 `libgomp: Invalid value for environment variable OMP_NUM_THREADS`。
> 不影响运行，但建议在每个脚本前 `export OMP_NUM_THREADS=8`。

## 1. 数据准备 / Подготовка данных

目录约定（与 3DGS 的 `--source_path` 一致）：

```
data/<scene>/
├── input/            # 原始图像，*.jpg
├── distorted/        # convert.py 的中间产物（database.db、sparse/）
├── images/           # convert.py 去畸变后的图像（最长边 1600 px）
└── sparse/0/         # COLMAP 相机与点云
```

原始数据：我们逐帧抽取 1400 张 JPEG（并另行尝试过 312 张的子集）。
若从视频抽帧，保持**文件名有序**——顺序匹配依赖时间邻接。

> `TODO`（第二批）：抽帧与选帧脚本将加入 `tools/`，目前不在仓库内。

## 2. 稀疏重建 / Разреженная реконструкция

```bash
cd gaussian-splatting
python convert.py -s <source_path>
```

`convert.py` 已被 `patches/0001` 修改，等价于：

- `colmap feature_extractor --ImageReader.single_camera 1 --ImageReader.camera_model OPENCV`
- `colmap sequential_matcher --SequentialMatching.overlap 80 --SequentialMatching.quadratic_overlap 1`
- `colmap mapper --Mapper.ba_global_function_tolerance=0.000001`
- `colmap image_undistorter --output_type COLMAP --max_image_size 1600`

**验收：** `sparse/0/cameras.bin`、`images.bin`、`points3D.bin` 存在，且 `images/` 里的图像
最长边为 1600 px。若相机数明显少于输入帧数，先别进训练——多半是匹配参数或帧序有问题。
（这一版的 `convert.py` 会把 mapper 产生的多个模型放在 `sparse/0,1,2…`，注意选对子目录。）

## 3. 训练 / Обучение

```bash
python train.py \
  -s <source_path> \
  -m <model_path> \
  -r 1 \
  --data_device cpu \
  --eval \
  --iterations 50000 \
  --save_interval 1000
```

逐项说明（均取自上表中的参考运行 `cfg_args`）：

| 参数 | 值 | 理由 |
|---|---|---|
| `-r` | `1` | 图像已在去畸变时压到 1600 px，无需再降采样 |
| `--data_device` | `cpu` | 1400 相机时把图像留在内存，显存只放高斯与栅格化缓冲 |
| `--eval` | 开启 | 8:1 训练/测试划分，测试 PSNR 才是可报告的指标 |
| `--iterations` | `50000` | 大场景需要更长的 densify 周期 |
| `--save_interval` | `1000` | **由 `patches/0002` 引入**，每 1000 步评测一次，供报告曲线使用 |

**产物：** `<model_path>/point_cloud/iteration_N/point_cloud.ply`，以及 `cameras.json`、`cfg_args`。

参考运行的收敛情况（`floor_imop_v3`，50000 迭代）：训练集 `PSNR 18.55`、`L1 0.085`，
检查点落在 25000 / 40000 / 50000。该场景高斯数约 8.4 M，`ply` 约 743 MB。

> 显存告急时按顺序尝试：`-r 2` → 减少 `--densify_until_iter` → 降低输入帧数
> （选帧脚本见第二批工具）。改 `-r` 会改变分辨率，报告中的数字需重跑。

## 4. LOD 导出与网页发布 / LOD и публикация

> `TODO`：**本步的导出脚本目前不在仓库内**（`tools/` 尚无 LOD 生成器）。
> README 中“LOD-публикация”一项待补充脚本与命令后才能复现。

已知的产出形态（供对照）：每个站点拆成 `L_i_j` 分块，块内为
`means_l.webp` / `means_u.webp` / `quats.webp` / `scales.webp` / `sh0.webp` /
`shN_centroids.webp` / `shN_labels.webp` + `meta.json`，站点级另有 `lod-meta.json`。
单块约 0.1–0.8 MB，全量 187 MB。

## 5. 查看 / Просмотр

网页（需 HTTP，`file://` 无法加载 webp 分块）：

```bash
python -m http.server 8100
# 打开 http://127.0.0.1:8100/web/cite/campus/tour.html
```

桌面端（SIBR viewer，需自行编译 `SIBR_viewers`）：

```bash
SIBR_gaussianViewer_app -m <model_path>
```

SIBR 要求 `<model_path>/point_cloud/iteration_N/point_cloud.ply` 与 `cfg_args` 同时存在，
且需要能识别数据集类型（COLMAP 结构）；缺 `cfg_args` 会直接报
`Cannot determine type of dataset`。

---

## 已知差异 / Известные расхождения

- 仓库内只含**站点 1** 的 LOD；其余 7 站在线上演示
  （<https://zhao-hongxuan.github.io/campus-3dgs/>），体积原因未纳入 Git。
- 若用未打补丁的上游代码复现，相机数与训练分辨率都会不同，数字不可直接比较。
- 上表的 `PSNR 18.55` 是**训练集**指标；测试集指标需从 TensorBoard 事件文件读取
  （`events.out.tfevents.*`，用 `tensorboard --logdir <model_path>`）。
