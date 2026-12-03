# -*- coding: utf-8 -*-
"""toc_tool2.py —— 目录页码回填（pypdf 版，替代 pymupdf）。用法： python toc_tool2.py <docx> fill
"""
import re
import subprocess
import sys
import time
from pathlib import Path

from docx import Document
from pypdf import PdfReader

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

NODE = r'E:\deepseek\resources\runtime\primary-runtime\dependencies\node\bin\node.exe'
CLI = (r'E:\deepseek\resources\app.asar.unpacked\dsh\node_modules'
       r'\@deepseek-ai\libreoffice-kit\lib\cli.js')

TOC_TITLES = {'СОДЕРЖАНИЕ', '目录'}
FRONT = {'ТЕРМИНЫ И СОКРАЩЕНИЯ', 'ПАСПОРТ ПРОЕКТА', 'МАТРИЦА ПРИМЕНИМОСТИ', 'ВВЕДЕНИЕ',
         '术语与缩写', '项目护照', '适用性矩阵', '引言', '结论', '参考文献'}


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


def texts(pdf_path):
    r = PdfReader(str(pdf_path))
    return [(p.extract_text() or '') for p in r.pages]


def toc_region(pars):
    ti = next(i for i, p in enumerate(pars)
              if p.text.strip().replace('\u3000', '') in TOC_TITLES)
    k, slots = ti + 1, []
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


def fill(docx, doc):
    raws = texts(export(docx))
    total = len(raws)
    pages = [sig(t) for t in raws]
    toc_last = max([i for i, t in enumerate(raws) if '.....' in t] or [0])

    pars = doc.paragraphs
    ti, slots = toc_region(pars)
    cursor = toc_last + 1
    filled, miss = 0, []
    for idx in slots:
        q = pars[idx]
        name = q.text.split('\t')[0].strip()
        key = sig(name)
        pg = None
        for i in range(cursor, len(pages)):
            if key[:20] in pages[i]:
                pg, cursor = i + 1, i
                break
        if pg is None:
            for i in range(cursor, len(pages)):
                if key[:12] in pages[i]:
                    pg, cursor = i + 1, i
                    break
        if pg is None:
            miss.append(name)
            continue
        q.runs[0].text = name + '\t' + str(pg)
        for r in q.runs[1:]:
            r.text = ''
        filled += 1
    doc.save(str(docx))

    pg_sig = [sig(t) for t in texts(export(docx))]
    n_pages = len(pg_sig)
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
    for m in miss[:8]:
        print('   缺:', m[:44])


def main():
    docx = Path(sys.argv[1])
    doc = Document(str(docx))
    fill(docx, doc)


if __name__ == '__main__':
    main()
