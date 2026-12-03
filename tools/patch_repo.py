# -*- coding: utf-8 -*-
"""patch_repo.py —— 在线上仓库克隆里做最小改动（保留 CRLF，不引入整文件重写）。"""
import io
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

R = 'E:/deepseekASH_data/deploy/pages-repo/'


def read(p):
    return io.open(R + p, encoding='utf-8', newline='').read()


def write(p, s):
    io.open(R + p, 'w', encoding='utf-8', newline='').write(s)


def sub(t, old, new, path):
    n = t.count(old)
    assert n == 1, f'{path}: 预期 1 处，实际 {n} 处 → {old[:60]}'
    return t.replace(old, new)


# ---------- 1) bundle ----------
p = 'cite/assets/entry-DGL6aw_x.js'
t = read(p)
for old, new in [
    ('c.pitch=Math.max(-1.35,Math.min(1.35,c.pitch-p*.0042))', 'c.pitch=0'),
    ('c&&(c.pitch=Math.max(-1.35,c.pitch+.08))', 'c&&(c.pitch=0)'),
    ('c&&(c.pitch=Math.min(1.35,c.pitch-.08))', 'c&&(c.pitch=0)'),
    ('navStart(n.site)', '(navStart(n.site),w(n.site))'),
    ('navStart(t[0].site)', '(navStart(t[0].site),w(t[0].site))'),
]:
    t = sub(t, old, new, p)
write(p, t)
print('✔ bundle：俯仰归零 + 点击/回车直接跳站')

# ---------- 2) tour.html ----------
p = 'cite/campus/tour.html'
t = read(p)
t = sub(t,
        '<div id="hint">拖动 = 上下左右环视（不移动）<br />'
        '← → 键 = 左右看 · PageUp/PageDown = 切换站点</div>',
        '<div id="hint">拖动 = 左右环视（不支持上下）<br />'
        '← → 键 = 左右看 · PageUp/PageDown = 切换站点</div>', p)
t = sub(t, '?v=20261202d', '?v=20261203b', p)
write(p, t)
print('✔ tour.html：提示文案 + 版本号 20261203b')

# ---------- 3) tour-i18n.js ----------
p = 'home/tour-i18n.js'
t = read(p)
for old, new in [
    ('zh: "拖动 = 上下左右环视（不移动）<br>← → 键 = 左右看 · PageUp/PageDown = 切换站点"',
     'zh: "拖动 = 左右环视（不支持上下）<br>← → 键 = 左右看 · PageUp/PageDown = 切换站点"'),
    ('ru: "Перетаскивание = обзор (без движения)<br>← → = поворот · PageUp/PageDown = смена точки"',
     'ru: "Перетаскивание = обзор влево-вправо (без наклона)<br>← → = поворот · PageUp/PageDown = смена точки"'),
    ('en: "Drag = look around (no movement)<br>← → = turn · PageUp/PageDown = switch stop"',
     'en: "Drag = look left/right (no tilting)<br>← → = turn · PageUp/PageDown = switch stop"'),
    ('zh: "输入编号（318、313…）或 ИМОП 3楼，选中后会自动逐站巡航到目标位置。"',
     'zh: "输入编号（318、313…）或 ИМОП 3楼，选中后直接跳到对应站点。"'),
    ('ru: "Введите номер (318, 313…) или ИМОП; переход выполнится по шагам."',
     'ru: "Введите номер (318, 313…) или ИМОП; выбранная точка откроется сразу."'),
    ('en: "Type a room number (318, 313…) or IMOP; the camera walks there stop by stop."',
     'en: "Type a room number (318, 313…) or IMOP; the selected stop opens at once."'),
]:
    t = sub(t, old, new, p)
write(p, t)
print('✔ tour-i18n.js：hint / searchHint 三语')

# ---------- 4) site3.scene.json ----------
p = 'cite/campus/site3.scene.json'
t = read(p)
old_name = re.search(r'"name":\s*"([^"]*)"', t).group(0)
t = t.replace(old_name, '"name": "站点 3（重拍 399 张 / 912 700 高斯 / LOD 23 MB）"')
# 在 _readme 数组末尾补一条说明（保持 CRLF 与缩进风格）
m = re.search(r'("_readme":\s*\[(?:[^\]]*?))\]', t)
if m and '2026-12-03' not in t:
    ind = '    '
    add = (f',\r\n{ind}"2026-12-03 更新：name 已同步为实际模型（912 700 高斯），'
           f'此前误留旧串（重训 308 张 / 205 690 点）。"')
    t = t[:m.end(1)] + add + t[m.end(1):]
write(p, t)
json.loads(t)   # 校验仍是合法 JSON
print('✔ site3.scene.json：name 同步 + 备注（JSON 校验通过）')
