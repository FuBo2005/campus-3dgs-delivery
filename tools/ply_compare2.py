# -*- coding: utf-8 -*-
"""ply_compare2.py —— 三份模型同口径质量指标（无 scipy，用体素网格做近邻）。

局部平面性：每个采样点取最近的 K 个邻居做 PCA，取最小特征值的平方根（沿法向残差，mm）。
越接近 0 = 表面越"成面、越锐"；越大 = 发虚/噪声多。
孤立点：3 cm 半径内邻居数 < 6 的采样点比例（近似漂浮碎点）。
"""
import sys
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

MODELS = [
    ('hall_300 (307 张, 新方法)', r'D:\校园3D\hall_300\hall_300.ply', 307),
    ('v2 floor_new @7000 (旧)', r'E:\项目文件\programm\Real3DViewer\public\campus\point_cloud_up2.ply', 88),
    ('v3 floor_3 @30000', r'E:\项目文件\programm\Real3DViewer\public\campus\point_cloud_v3.ply', 929),
]

RNG = np.random.default_rng(7)
K = 16
SAMPLE = 400_000
QUERIES = 12_000
VOX = 0.03          # 3 cm 网格
ISO_R = 0.03        # 孤立点半径


def header(path):
    lines, pos = [], 0
    with open(path, 'rb') as fh:
        while True:
            line = fh.readline()
            if not line:
                break
            pos += len(line)
            lines.append(line.decode('ascii', 'replace').rstrip())
            if line.strip() == b'end_header':
                break
    return lines, pos


def voxel_index(P, vox):
    ijk = np.floor(P / vox).astype(np.int64)
    key = (ijk[:, 0] * 73856093) ^ (ijk[:, 1] * 19349663) ^ (ijk[:, 2] * 83492791)
    order = np.argsort(key, kind='stable')
    keys = key[order]
    bounds = {}
    uk, start = np.unique(keys, return_index=True)
    end = np.append(start[1:], len(keys))
    for u, s, e in zip(uk, start, end):
        bounds[int(u)] = (s, e)
    return ijk, key, order, bounds


def neighbours(P, ijk, key, order, bounds, q, vox, want):
    """返回每个查询点的近邻索引列表（在 27 个邻域体素里找）。"""
    res = []
    cell = np.floor(P[q] / vox).astype(np.int64)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = cell + np.array([dx, dy, dz])
                k = (c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791)
                res.append(k)
    res = np.stack(res, axis=1)                     # (nq, 27)
    out = []
    for j in range(len(q)):
        ids = []
        for k in res[j]:
            b = bounds.get(int(k))
            if b:
                ids.append(order[b[0]:b[1]])
        if not ids:
            out.append(np.empty(0, dtype=np.int64))
        else:
            out.append(np.concatenate(ids))
    return out


def analyse(name, path, cams):
    lines, off = header(path)
    n = int([l for l in lines if l.startswith('element vertex')][0].split()[-1])
    props = [l.split()[-1] for l in lines if l.startswith('property')]
    k = len(props)
    idx = {p: i for i, p in enumerate(props)}
    a = np.memmap(path, dtype='<f4', mode='r', offset=off, shape=(n, k))
    xyz = np.asarray(a[:, [idx['x'], idx['y'], idx['z']]], dtype=np.float64)
    op = 1 / (1 + np.exp(-np.asarray(a[:, idx['opacity']], dtype=np.float64)))
    sc = np.exp(np.asarray(a[:, [idx['scale_0'], idx['scale_1'], idx['scale_2']]],
                           dtype=np.float64))
    size = sc.mean(axis=1)
    ratio = sc.max(axis=1) / np.maximum(sc.min(axis=1), 1e-9)

    m = min(SAMPLE, n)
    sel = RNG.choice(n, size=m, replace=False)
    P = xyz[sel]
    ijk, key, order, bounds = voxel_index(P, VOX)
    q = RNG.choice(m, size=min(QUERIES, m), replace=False)
    nbrs = neighbours(P, ijk, key, order, bounds, q, VOX, K)

    res, iso = [], 0
    for j, ids in enumerate(nbrs):
        d = np.linalg.norm(P[ids] - P[q[j]], axis=1)
        keep = ids[np.argsort(d)[:K]]
        dd = np.linalg.norm(P[keep] - P[q[j]], axis=1)
        if len(keep) < K:
            continue
        if (np.linalg.norm(P[ids] - P[q[j]], axis=1) <= ISO_R).sum() < 6:
            iso += 1
        nb = P[keep] - P[keep].mean(axis=0)
        cov = nb.T @ nb / max(len(keep) - 1, 1)
        w = np.linalg.eigvalsh(cov)
        res.append(np.sqrt(max(w[0], 0.0)))
    res = np.array(res)
    iso_frac = iso / max(len(q), 1)

    sh = 'SH3 (62 属性)' if k >= 62 else ('SH2 (41 属性)' if k >= 41 else f'{k} 属性')
    print(f'\n=== {name}')
    print(f'  高斯 {n:,} | {Path(path).stat().st_size / 1048576:.1f} MB | {sh} | 每相机 {n / cams:,.0f}')
    print(f'  不透明度  p25 {np.percentile(op, 25):.3f} | 中位 {np.median(op):.3f} | '
          f'p75 {np.percentile(op, 75):.3f} | <0.10 {(op < 0.10).mean() * 100:.1f} % | '
          f'>0.50 {(op > 0.50).mean() * 100:.1f} %')
    print(f'  粒径  中位 {np.median(size) * 1000:.2f} mm | p95 {np.percentile(size, 95) * 1000:.1f} mm | '
          f'长宽比中位 {np.median(ratio):.2f}')
    print(f'  局部平面性  中位 {np.median(res) * 1000:.1f} mm | p90 {np.percentile(res, 90) * 1000:.1f} mm '
          f'（有效样本 {len(res):,}）')
    print(f'  孤立点 {iso_frac * 100:.1f} %')
    return dict(n=n, low=float((op < 0.10).mean()), hi=float((op > 0.50).mean()),
                op_med=float(np.median(op)), size=float(np.median(size)),
                plan=float(np.median(res)), plan90=float(np.percentile(res, 90)),
                iso=iso_frac, per_cam=n / cams)


if __name__ == '__main__':
    out = {}
    for name, path, cams in MODELS:
        if not Path(path).exists():
            print('缺文件:', path)
            continue
        out[name] = analyse(name, path, cams)

    print('\n=== 汇总')
    print(f'{"模型":30}{"平面性中位mm":>12}{"p90mm":>8}{"孤立点%":>9}{"不透明度中位":>12}{"<0.1%":>7}{"高斯/相机":>11}')
    for name, m in out.items():
        print(f'{name:30}{m["plan"] * 1000:12.1f}{m["plan90"] * 1000:8.1f}'
              f'{m["iso"] * 100:9.1f}{m["op_med"]:12.3f}{m["low"] * 100:7.1f}'
              f'{m["per_cam"]:11,.0f}')
