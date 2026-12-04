# Сторонние компоненты / 第三方组件与许可声明

本仓库由 СПбПУ（圣彼得堡彼得大帝理工大学）2026 年课程项目组编写。
**MIT 许可证（见 [LICENSE](LICENSE)）仅覆盖本仓库自有的代码与文档**，不覆盖下列第三方组件，
也不覆盖由这些组件生成的模型文件。

## 1. 不在本仓库内、但复现所必需的组件

| 组件 | 来源 | 许可 | 是否随仓库分发 |
|---|---|---|---|
| gaussian-splatting | [graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting) | Gaussian-Splatting License (Inria / MPII) — 仅限非商业研究与评估 | 否（以 patch 形式引用，见 `patches/`） |
| diff-gaussian-rasterization | [graphdeco-inria/diff-gaussian-rasterization](https://github.com/graphdeco-inria/diff-gaussian-rasterization) | 同上（该仓库自带 `LICENSE.md`，为同一份 Inria/MPII 许可） | 否 |
| simple-knn | `graphdeco-inria/simple-knn` | 见其仓库内 `LICENSE` | 否 |
| fused-ssim | `fudan-zvg/fused-ssim` | 见其仓库内 `LICENSE` | 否 |
| COLMAP | [colmap/colmap](https://github.com/colmap/colmap) | BSD-3-Clause | 否（以系统包安装） |

### 关于 Gaussian-Splatting License 的要点

上游许可不是开源许可，关键条款：

- **仅限非商业**的研究与评估用途（§3）。
- 再分发须 (a) 沿用同一许可、(b) 附带完整许可副本、(c) 保留原有版权声明（§4.1）。
- **无转授权权利**（no right to sublicense），因此不能把上游代码并入 MIT 许可的本仓库。
- 商业用途须事先获得 Inria 书面同意（§5）。

正因如此，本仓库**只以 patch 描述对上游的改动**，不分发上游源码。使用方法见 [patches/README.md](patches/README.md)。

引用：

```bibtex
@Article{kerbl3Dgaussians,
  author  = {Kerbl, Bernhard and Kopanas, Georgios and Leimk{\"u}hler, Thomas and Drettakis, George},
  title   = {3D Gaussian Splatting for Real-Time Radiance Field Rendering},
  journal = {ACM Transactions on Graphics},
  number  = {4}, volume = {42}, year = {2023},
  url     = {https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/}
}
```

## 2. 模型文件的许可状态

仓库中的 `web/cite/campus/**`（LOD 数据、`*.meta.json`、`scene.json`）与截图，
是由 Gaussian-Splatting 的输出（`.ply`）转换而来，属于上游许可中的 *Work* 的衍生形式。
因此：

- 这些文件**不适用 MIT**，仅可用于非商业的研究、教学与演示；
- 保留学校署名（СПбПУ / ИКНК）与本文档的许可说明；
- 若需商业使用，须分别取得上游与项目组的授权。

## 3. 网页查看器

`web/cite/assets/` 下的 `entry-*.js`、`chunk-*.js` 等为 **Reall3d 查看器的打包产物**（第三方构建），
不是本项目的源代码。其使用条款以 Reall3d 官方说明为准。

> ⚠️ 待确认：当前仓库**确实分发**了这份打包产物。若 Reall3d 的条款不允许再分发编译结果，
> 应改为在页面中通过其官方 CDN 引用，或移除 `web/cite/assets/` 并在 `web/README-offline.txt`
> 中说明获取方式。此项需在交付前核实。

## 4. 数据

采集数据（照片 / 视频）由项目组在 СПбПУ 教学楼内自行拍摄。原始影像未包含在本仓库中，
以免涉及教室内的人员与设备隐私。如需复现，请使用自己的采集数据，参见
[docs/reproduce.md](docs/reproduce.md)。

## 5. 致谢

- 3DGS 方法与环境原型：Inria GRAPHDECO / MPI Informatik。
- 稀疏重建：COLMAP（Schönberger & Frahm, 2016）。
- 查看器与在线演示：Reall3d，GitHub Pages。
