// 巡游页的三语胶水：给 entry-*.js 提供 window.__ti，并改写静态文案/加按钮
// 依赖：../../home/i18n-data.js（先加载）
(function () {
    const C = window.CAMPUS;
    if (!C) return;
    const L = () => C.lang;
    const site = (n) => C.site(n);
    const roomsOf = (n) => {
        const s = site(n);
        const arr = (s && s.rooms && s.rooms[L()]) || [];
        return arr;
    };

    const T = {
        // ---- 站点 ----
        name(n, fallback) {
            const s = site(n);
            return (s && s.name[L()]) || fallback || ("站点 " + n);
        },
        meta(n, idx, total) {
            const s = site(n);
            const rooms = roomsOf(n);
            const base = (s && s.name[L()]) || "";
            const tail = rooms.length ? " · " + rooms.join(" / ") : "";
            return base + tail + " · " + idx + "/" + total;
        },
        listName(n) {
            const s = site(n);
            return (s && s.name[L()]) || ("站点 " + n);
        },
        listDesc(n) {
            const rooms = roomsOf(n);
            return C.COMMON[L()] + (rooms.length ? " · " + rooms.join(" / ") : "");
        },
        match(n, kw) {
            const s = site(n);
            return s ? C.match({ ...s }, kw) : false;
        },
        here: () => ({ zh: "当前位置", ru: "Вы здесь", en: "You are here" })[L()],
        goTo: () => ({ zh: "前往 →", ru: "Перейти →", en: "Go →" })[L()],
        listEmpty: () => ({
            zh: '没有匹配的编号。可输入 318、ИМОП 3楼 或站点名。',
            ru: 'Ничего не найдено. Попробуйте 318, ИМОП 3 этаж или название точки.',
            en: 'Nothing matched. Try 318, IMOP floor 3 or a stop name.'
        })[L()],
        shortName: (n) => ({ zh: "站点 " + n, ru: "Точка " + n, en: "Stop " + n })[L()],
        arrivedAt: (n) => ({
            zh: "已抵达 站点 " + n,
            ru: "Вы на месте: точка " + n,
            en: "Arrived at stop " + n
        })[L()],
        routeLeft: (n, k) => ({
            zh: "前往 站点 " + n + " · 还剩 " + k + " 站",
            ru: "К точке " + n + ": осталось " + k,
            en: "To stop " + n + ": " + k + " to go"
        })[L()],
        exitNav: () => ({ zh: "退出导航", ru: "Выйти", en: "Exit" })[L()],
        jumpTo: (n) => ({ zh: "跳转到 站点 " + n, ru: "К точке " + n, en: "Jump to " + n })[L()],
        fromLabel: () => ({ zh: "当前位置（可留空）", ru: "Вы здесь (можно пусто)", en: "From (optional)" })[L()],
        toLabel: () => ({ zh: "目的地", ru: "Пункт назначения", en: "Destination" })[L()],
        fromPh: () => ({ zh: "教室号，留空则从当前站点出发", ru: "Номер аудитории; пусто — от текущей точки", en: "Room number; empty = current stop" })[L()],
        toPh: () => ({ zh: "输入房间号，例如 313", ru: "Номер аудитории, напр. 313", en: "Room number, e.g. 313" })[L()],
        startNav: () => ({ zh: "开始导航", ru: "Начать маршрут", en: "Start route" })[L()],
        navHint: () => ({
            zh: "两地都填时：先到「当前位置」所在站点，再按路线提示走；只填目的地时：从当前站点出发。",
            ru: "Оба поля: сначала переход к точке «Вы здесь», затем маршрут. Только пункт назначения: от текущей точки.",
            en: "Both filled: go to the \"from\" stop first, then follow the route. Destination only: start from the current stop."
        })[L()],
        // ---- 状态 ----
        loading: (n) => ({
            zh: "正在加载 " + T.name(n) + "…",
            ru: "Загрузка: " + T.name(n) + "…",
            en: "Loading " + T.name(n) + "…"
        })[L()],
        start: () => ({ zh: "正在加载模型…", ru: "Загрузка модели…", en: "Loading model…" })[L()],
        fail: () => ({ zh: "模型加载失败", ru: "Не удалось загрузить", en: "Failed to load" })[L()],
        cruise: (n) => ({
            zh: "正在前往 " + T.name(n),
            ru: "Переход: " + T.name(n),
            en: "Moving to " + T.name(n)
        })[L()]
    };
    window.__ti = T;

    // ---- 静态文案 ----
    const STR = {
        "brand-h1": { zh: "教学楼虚拟导览", ru: "Виртуальный тур по корпусу", en: "Campus virtual tour" },
        "brand-p": {
            zh: "定点巡游 · 拖动环视 · 左右箭头切换站点",
            ru: "Тур по точкам · обзор перетаскиванием · стрелки меняют точку",
            en: "Fixed-view tour · drag to look · arrows switch stops"
        },
        "navBtn-text": { zh: "导航", ru: "Навигация", en: "Search" },
        "homeBtn-text": { zh: "返回主页", ru: "На главную", en: "Home" },
        "navHead": { zh: "房间导航", ru: "Навигация по аудиториям", en: "Room navigation" },
        "searchInput": {
            zh: "输入教室号或关键词，例如 318、ИМОП 3楼",
            ru: "Аудитория или ключевое слово, напр. 318, ИМОП",
            en: "Room or keyword, e.g. 318, IMOP floor 3"
        },
        "searchHint": {
            zh: "输入编号（318、313…）或 ИМОП 3楼，选中后会自动逐站巡航到目标位置。",
            ru: "Введите номер (318, 313…) или ИМОП; переход выполнится по шагам.",
            en: "Type a room number (318, 313…) or IMOP; the camera walks there stop by stop."
        },
        "cruiseSkip": { zh: "跳过动画，直接前往", ru: "Пропустить анимацию", en: "Skip animation" },
        "hint": {
            zh: "拖动 = 上下左右环视（不移动）<br>← → 键 = 左右看 · PageUp/PageDown = 切换站点",
            ru: "Перетаскивание = обзор (без движения)<br>← → = поворот · PageUp/PageDown = смена точки",
            en: "Drag = look around (no movement)<br>← → = turn · PageUp/PageDown = switch stop"
        }
    };

    function applyStatic() {
        const h1 = document.querySelector("#brand h1");
        if (h1) h1.textContent = STR["brand-h1"][L()];
        const bp = document.querySelector("#brand p");
        if (bp) bp.textContent = STR["brand-p"][L()];
        const nb = document.querySelector("#navBtn");
        if (nb && nb.lastChild && nb.lastChild.nodeType === 3) nb.lastChild.nodeValue = "\n            " + STR["navBtn-text"][L()] + "\n        ";
        const hb = document.querySelector("#homeBtn");
        if (hb && hb.lastChild && hb.lastChild.nodeType === 3) hb.lastChild.nodeValue = "\n            " + STR["homeBtn-text"][L()] + "\n        ";
        const nh = document.querySelector("#navHead h2");
        if (nh) nh.textContent = STR.navHead[L()];
        const si = document.querySelector("#searchInput");
        if (si) si.placeholder = STR.searchInput[L()];
        const sh = document.querySelector("#searchHint");
        if (sh) sh.textContent = STR.searchHint[L()];
        const cs = document.querySelector("#cruiseSkip");
        if (cs) cs.textContent = STR.cruiseSkip[L()];
        const nx = document.querySelector("#navExit");
        if (nx) nx.textContent = T.exitNav();
        const _fl = document.querySelector("#navFromLabel"); if (_fl) _fl.textContent = T.fromLabel();
        const _tl = document.querySelector("#navToLabel"); if (_tl) _tl.textContent = T.toLabel();
        const _sb = document.querySelector("#startNavBtn"); if (_sb) _sb.textContent = T.startNav();
        const _fi = document.querySelector("#fromInput"); if (_fi) _fi.placeholder = T.fromPh();
        const _sh = document.querySelector("#searchHint"); if (_sh) _sh.textContent = T.navHint();
        const nj = document.querySelector("#navJump");
        if (nj) nj.textContent = T.jumpTo(1);
        const hint = document.querySelector("#hint");
        if (hint) hint.innerHTML = STR.hint[L()];
        const lt = document.querySelector("#loadingText");
        if (lt && !document.querySelector("#loading")?.classList.contains("on")) lt.textContent = T.start();
        document.documentElement.lang = L() === "zh" ? "zh-CN" : L();
    }

    // ---- 顶部按钮：返回主页 + 语言 ----
    function mountButtons() {
        if (!document.querySelector("#homeBtn")) {
            const a = document.createElement("a");
            a.id = "homeBtn";
            a.href = "../../home/index.html";
            a.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>\n            ' + STR["homeBtn-text"][L()] + "\n        ";
            document.body.appendChild(a);
        }
        if (!document.querySelector("#langSwitch")) {
            const box = document.createElement("div");
            box.id = "langSwitch";
            C.LANGS.forEach((lg) => {
                const b = document.createElement("button");
                b.type = "button";
                b.dataset.lang = lg;
                b.textContent = { zh: "中文", ru: "Русский", en: "English" }[lg];
                b.addEventListener("click", () => {
                    C.setLang(lg);
                    applyStatic();
                    markLang();
                    if (window.__tour && window.__tour.relabel) window.__tour.relabel();
                });
                box.appendChild(b);
            });
            document.body.appendChild(box);
        }
        markLang();
    }

    function markLang() {
        document.querySelectorAll("#langSwitch button").forEach((b) => {
            b.classList.toggle("on", b.dataset.lang === L());
        });
    }

    function boot() {
        mountButtons();
        applyStatic();
        // 站点名/列表在语言变化后刷新
        document.addEventListener("campus:langchange", () => {
            applyStatic();
            markLang();
            if (window.__tour && window.__tour.relabel) window.__tour.relabel();
        });
    }

    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
    else boot();
})();
