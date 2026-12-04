# Патчи к upstream / 上游改动补丁

本项目训练与重建所用的 3DGS 代码**不是原版**。下面两个 patch 是对
[graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting)
的本地改动，缺少它们无法复现报告中的相机数与训练分辨率。

上游仓库本体不包含在本仓库内（见 [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md)）。

## 固定版本 / Pinned upstream

| 项 | 值 |
|---|---|
| Repository | `https://github.com/graphdeco-inria/gaussian-splatting` |
| Commit | `54c035f7834b564019656c3e3fcc3646292f727d` |
| `submodules/diff-gaussian-rasterization` | `9c5c2028f6fbee2be239bc4c9421ff894fe4fbe0` (`remotes/origin/dr_aa`) |
| `submodules/simple-knn` | `86710c2d4b46680c02301765dd79e465819c8f19` |
| `submodules/fused-ssim` | `1272e21a282342e89537159e4bad508b19b34157` |
| `SIBR_viewers` | `d8856f60c5384cc1975439193bb627d77d917d77` |

上游 submodule 是**三层嵌套**，克隆必须带 `--recursive`，否则 `train.py` 会在 import 阶段失败。

## 应用 / 应用顺序

```bash
git clone https://github.com/graphdeco-inria/gaussian-splatting --recursive
cd gaussian-splatting
git checkout 54c035f7834b564019656c3e3fcc3646292f727d

git apply ../campus-3dgs-delivery/patches/0001-convert-sequential-matcher.patch
git apply ../campus-3dgs-delivery/patches/0002-train-save-interval.patch
```

两个 patch 都基于上述 commit 生成，顺序不可颠倒（互不重叠，但都要求该基线）。

## 0001 — `convert.py`：顺序匹配 + 去畸变限幅

原版用 `exhaustive_matcher`（两两全匹配）。对连续拍摄的 312 帧序列，本改动换成：

- `sequential_matcher` + `--SequentialMatching.overlap 80` + `--SequentialMatching.quadratic_overlap 1`
  —— 只匹配时间邻域内的帧，避免全匹配产生的错边。
- `image_undistorter` 增加 `--max_image_size 1600`
  —— 把去畸变后的图像限制在最长边 1600 px。

**影响：** 稀疏重建的相机数（**307/307**）与训练分辨率都由这两处决定。不改这两处，
跑出来的相机数和显存占用都与报告不一致。

## 0002 — `train.py`：每 1000 步评测

- 新增 `--save_interval`（默认 1000），把 `test_iterations` 补齐成等差序列，并对结果排序。
- 移除了 tensorboard 的可选导入，改为硬依赖（环境中已安装 `tensorboard==2.20.0`）。

**影响：** 报告里的损失 / PSNR 曲线来自这些中间评测点。原版只有 7000 与 30000 两个点。

## 不作改动的部分

`submodules/simple-knn` 在远端 `git status` 里显示为 `M`，但我们导出时确认它**只包含**未跟踪的
`build/` 与 `simple_knn.egg-info/`（编译产物），源码无改动，因此不提供 patch。

## 许可 / License

这两个 patch 属于衍生作品，适用上游的非商业研究许可：

> Inria / MPII, Gaussian-Splatting License — non-commercial research and evaluation use only,
> no right to sublicense. Redistribution must be under the same license with a complete copy.

因此 patch 只描述改动，不重分发上游源码。引用时请同时保留上游 `LICENSE.md` 与下方论文引用。

```bibtex
@Article{kerbl3Dgaussians,
  author    = {Kerbl, Bernhard and Kopanas, Georgios and Leimk{\"u}hler, Thomas and Drettakis, George},
  title     = {3D Gaussian Splatting for Real-Time Radiance Field Rendering},
  journal   = {ACM Transactions on Graphics},
  number    = {4},
  volume    = {42},
  month     = {July},
  year      = {2023},
  url       = {https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/}
}
```
