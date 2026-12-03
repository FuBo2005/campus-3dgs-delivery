# -*- coding: utf-8 -*-
"""toc_tool.py —— 目录工具：sync（同步条目标题）/ fill（顺序游标回填页码）。

用法： python toc_tool.py <docx> sync|fill
"""
import re
import subprocess
import sys
import time
from pathlib import Path

import pymupdf
from docx import Document
from docx.shared import Pt

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

NODE = r'E:\deepseek\resources\runtime\primary-runtime\dependencies\node\bin\node.exe'
CLI = (r'E:\deepseek\resources\app.asar.unpacked\dsh\node_modules'
       r'\@deepseek-ai\libreoffice-kit\lib\cli.js')

FRONT = {'ТЕРМИНЫ И СОКРАЩЕНИЯ', 'ПАСПОРТ ПРОЕКТА', 'МАТРИЦА ПРИМЕНИМОСТИ', 'ВВЕДЕНИЕ',
         '术语与缩写', '项目护照', '适用性矩阵', '引言', '结论', '参考文献'}
TOC_TITLES = {'СОДЕРЖАНИЕ', '目录'}


def sig(s):
    s = s.replace('ё', 'е').replace('Ё', 'Е').lower()
    return re.sub(r'[^a-zа-я0-9\u4e00-\u9fff]', '', s)


def export(docx):
    pdf = docx.with_suffix('.pdf')
    for _ in range(8):
        try:
            if pdf.exists():
                pdf.unlink()
            break
        except PermissionError:
            time.sleep(1)
    subprocess.run([NODE, CLI, 'convert', '--input', str(docx), '--output', str(pdf)],
                   check=False, capture_output=True)
    return pdf


def toc_region(pars):
    ti = next(i for i, p in enumerate(pars)
              if p.text.strip().replace('\u3000', '') in TOC_TITLES)
    k = ti + 1
    slots = []
    while k < len(pars) and '\t' in pars[k].text:
        slots.append(k)
        k += 1
    return ti, slots


def level_of(p):
    t = p.text.strip()
    if not t or len(t) > 95 or '\t' in p.text or t.endswith('。') or t.endswith('.'):
        return 0
    runs = [r for r in p.runs if r.text.strip()]
    if not runs or not all(r.bold for r in runs):
        return 0
    if re.match(r'^(Таблица|Рисунок|表|图)\s*\d+\s*[–-]', t):
        return 0
    if re.match(r'^\d+\.\d+\.\d+', t):
        return 0
    if t.isupper():
        return 1
    if t in FRONT or t.startswith(('ПРИЛОЖЕНИЕ', '附录')):
        return 1
    if re.match(r'^\d+\.\d+\s', t) or re.match(r'^[А-Я]\.\d+\s', t):
        return 2
    if re.match(r'^\d+\s', t):
        return 1
    return 0


def sync(doc):
    pars = doc.paragraphs
    ti, slots = toc_region(pars)
    heads = []
    for i in range(slots[-1] + 1 if slots else ti + 1, len(pars)):
        lv = level_of(pars[i])
        if lv:
            heads.append(pars[i].text.strip())
    print(f'目录条目 {len(slots)}，正文标题 {len(heads)}')
    if len(slots) != len(heads):
        print('！数量不一致，跳过同步（请人工检查）')
        return
    changed = 0
    for idx, name in zip(slots, heads):
        q = pars[idx]
        old = q.text.split('\t')[0].strip()
        if old == name:
            continue
        pg = q.text.split('\t')[1].strip()
        q.runs[0].text = name + '\t' + pg
        for r in q.runs[1:]:
            r.text = ''
        changed += 1
        print(f'   更新: {old[:40]} → {name[:40]}')
    print('同步条目:', changed)


def fill(docx, doc):
    pdf_path = export(docx)
    pdf = pymupdf.open(str(pdf_path))
    raws = [pg.get_text('text') for pg in pdf]
    total = pdf.page_count
    pdf.close()
    pages = [sig(t) for t in raws]
    toc_last = max([i for i, t in enumerate(raws) if '.....' in t] or [0])

    pars = doc.paragraphs
    ti, slots = toc_region(pars)
    # 正文标题（用于按序匹配时优先命中标题而非正文引用）
    heads = []
    for i in range(slots[-1] + 1 if slots else ti + 1, len(pars)):
        if level_of(pars[i]):
            heads.append(sig(pars[i].text.strip()))

    cursor = toc_last + 1
    filled, miss = 0, []
    for idx in slots:
        q = pars[idx]
        name = q.text.split('\t')[0].strip()
        key = sig(name)
        pg = None
        for i in range(cursor, len(pages)):
            if key[:20] in pages[i]:
                pg = i + 1
                cursor = i
                break
        if pg is None:
            for i in range(cursor, len(pages)):
                if key[:12] in pages[i]:
                    pg = i + 1
                    cursor = i
                    break
        if pg is None:
            miss.append(name)
            continue
        q.runs[0].text = name + '\t' + str(pg)
        for r in q.runs[1:]:
            r.text = ''
        filled += 1
    doc.save(str(docx))

    # 自检
    pdf = pymupdf.open(str(export(docx)))
    pg_sig = [sig(p.get_text('text')) for p in pdf]
    n_pages = pdf.page_count
    pdf.close()
    doc2 = Document(str(docx))
    pars = doc2.paragraphs
    ti, slots = toc_region(pars)
    prev, bad = 0, 0
    for idx in slots:
        name, pg = pars[idx].text.split('\t')
        n = int(pg) if pg.strip().isdigit() else -1
        key = sig(name)[:20]
        if n < prev or n < 1 or n > n_pages or key not in pg_sig[n - 1]:
            bad += 1
        prev = max(prev, n)
    print(f'回填 {filled}，未找到 {len(miss)}；自检不符 {bad}；PDF {total} 页')
    for m in miss[:6]:
        print('   缺:', m[:44])


def main():
    docx = Path(sys.argv[1])
    action = sys.argv[2]
    doc = Document(str(docx))
    if action == 'sync':
        sync(doc)
        doc.save(str(docx))
    else:
        fill(docx, doc)


if __name__ == '__main__':
    main()
