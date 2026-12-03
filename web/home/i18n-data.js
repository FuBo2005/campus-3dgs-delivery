// 教学楼虚拟导览 · 站点数据（三语）
// 只做数据，不含逻辑；home/index.html 与 cite/campus/tour.html 共用。
(function () {
    const LANGS = ["zh", "ru", "en"];
    const COMMON = { zh: "ИМОП 3楼", ru: "ИМОП, 3 этаж", en: "IMOP, floor 3" };

    const SITES = [
        {
            n: 1,
            name: { zh: "走廊起点", ru: "Начало коридора", en: "Corridor start" },
            rooms: { zh: ["电梯", "329"], ru: ["Лифт", "329"], en: ["Lift", "329"] }
        },
        {
            n: 2,
            name: { zh: "走廊左侧", ru: "Левая сторона коридора", en: "Corridor left" },
            rooms: { zh: ["328"], ru: ["328"], en: ["328"] }
        },
        {
            n: 3,
            name: { zh: "走廊中段", ru: "Середина коридора", en: "Corridor middle" },
            rooms: { zh: ["326"], ru: ["326"], en: ["326"] }
        },
        {
            n: 4,
            name: { zh: "走廊右侧", ru: "Правая сторона коридора", en: "Corridor right" },
            rooms: { zh: ["319", "321", "322"], ru: ["319", "321", "322"], en: ["319", "321", "322"] }
        },
        {
            n: 5,
            name: { zh: "走廊纵深", ru: "Глубина коридора", en: "Corridor depth" },
            rooms: { zh: ["320"], ru: ["320"], en: ["320"] }
        },
        {
            n: 6,
            name: { zh: "走廊尽头", ru: "Конец коридора", en: "End of corridor" },
            rooms: { zh: ["318"], ru: ["318"], en: ["318"] }
        },
        {
            n: 7,
            name: { zh: "回廊", ru: "Галерея", en: "Gallery" },
            rooms: { zh: ["313", "316"], ru: ["313", "316"], en: ["313", "316"] }
        },
        {
            n: 8,
            name: { zh: "大厅", ru: "Холл", en: "Hall" },
            rooms: { zh: ["311", "312", "大厅"], ru: ["311", "312", "Холл"], en: ["311", "312", "Hall"] }
        }
    ];

    const SCENES = [
        {
            name: { zh: "教学楼大厅", ru: "Холл корпуса", en: "Building hall" },
            desc: { zh: "第一人称漫游 · LOD 流式", ru: "Свободная ходьба · LOD", en: "First-person walk · LOD" },
            href: "../campus/index.html?model=/campus/hall.scene.json",
            rooms: { zh: ["大厅"], ru: ["Холл"], en: ["Hall"] }
        },
        {
            name: { zh: "地面场景 · 第三版", ru: "Сцена пола · версия 3", en: "Floor scene · v3" },
            desc: { zh: "第一人称漫游 · LOD 流式", ru: "Свободная ходьба · LOD", en: "First-person walk · LOD" },
            href: "../campus/index.html?model=/campus/floor_3.scene.json",
            rooms: { zh: [], ru: [], en: [] }
        }
    ];

    const UI = {
        title: { zh: "教学楼虚拟导览", ru: "Виртуальный тур по корпусу", en: "Campus virtual tour" },
        subtitle: {
            zh: "基于 3D Gaussian Splatting 的三维数字模型 · 选择场景后进入浏览",
            ru: "Трёхмерные модели на 3D Gaussian Splatting · выберите сцену",
            en: "3D Gaussian Splatting models · pick a scene to explore"
        },
        search: {
            zh: "搜索教室号、站点或 ИМОП 3楼（例：318、大厅）",
            ru: "Поиск по аудитории, точке или ИМОП 3 этаж (напр. 318)",
            en: "Search room, stop or IMOP floor 3 (e.g. 318)"
        },
        tourGroup: { zh: "定点巡游", ru: "Точечный тур", en: "Fixed-view tour" },
        sceneGroup: { zh: "自由漫游", ru: "Свободная ходьба", en: "Free walk" },
        tourEmpty: { zh: "没有匹配的巡游站点。", ru: "Нет подходящих точек.", en: "No matching stops." },
        sceneEmpty: { zh: "没有匹配的漫游场景。", ru: "Нет подходящих сцен.", en: "No matching scenes." },
        navTitle: { zh: "路线导航", ru: "Маршрут", en: "Route" },
        fromLabel: { zh: "当前位置（可留空）", ru: "Вы здесь (можно не заполнять)", en: "You are here (optional)" },
        toLabel: { zh: "目的地", ru: "Пункт назначения", en: "Destination" },
        fromPh: { zh: "教室号，例如 318", ru: "Номер аудитории, например 318", en: "Room number, e.g. 318" },
        toPh: { zh: "教室号，例如 313", ru: "Номер аудитории, например 313", en: "Room number, e.g. 313" },
        startNav: { zh: "开始导航", ru: "Начать маршрут", en: "Start navigation" },
        navHint: { zh: "填目的地即可；当前位置留空时从你打开的这一站出发。",
                   ru: "Достаточно указать пункт назначения; если «Вы здесь» пусто — старт с текущей точки.",
                   en: "Destination is enough; leave \"You are here\" empty to start from the current point." },
        foot: {
            zh: "巡游模式：仅在该点原地环视，左右箭头或圆点切换站点（拖动可上下左右看）。自由漫游：第一人称，按住 W/A/S/D 或左下角摇杆移动。",
            ru: "Тур: осмотр на месте, стрелки переключают точки (перетаскивание — обзор). Ходьба: от первого лица, W/A/S/D или джойстик.",
            en: "Tour: look around from a fixed point; arrows switch stops (drag to look). Walk: first-person, W/A/S/D or the joystick."
        }
    };

    function normalizeLang(value) {
        const v = String(value || "").toLowerCase();
        if (v.startsWith("ru")) return "ru";
        if (v.startsWith("en")) return "en";
        return "zh";
    }

    function pickLang() {
        const q = new URLSearchParams(location.search).get("lang");
        if (q) return normalizeLang(q);
        try {
            const saved = localStorage.getItem("campus-lang");
            if (saved) return normalizeLang(saved);
        } catch (e) { /* 隐私模式下忽略 */ }
        return normalizeLang(navigator.language);
    }

    window.CAMPUS = {
        LANGS, COMMON, SITES, SCENES, UI,
        lang: pickLang(),
        setLang(lang) {
            this.lang = normalizeLang(lang);
            try { localStorage.setItem("campus-lang", this.lang); } catch (e) { /* 忽略 */ }
            document.documentElement.lang = this.lang === "zh" ? "zh-CN" : this.lang;
            document.dispatchEvent(new CustomEvent("campus:langchange", { detail: this.lang }));
        },
        site(n) { return SITES.find((s) => s.n === Number(n)); },
        // 搜索匹配：三语名称 + 教室号 + 通用关键词（ИМОП 3楼）
        match(item, keyword) {
            const words = String(keyword || "").trim().toLowerCase().split(/\s+/).filter(Boolean);
            if (!words.length) return true;
            const langs = LANGS;
            const bag = [];
            langs.forEach((l) => {
                if (item.name && item.name[l]) bag.push(item.name[l]);
                if (item.desc && item.desc[l]) bag.push(item.desc[l]);
                const rooms = item.rooms && item.rooms[l];
                if (Array.isArray(rooms)) bag.push(...rooms);
                bag.push(COMMON[l]);
            });
            bag.push("имоп", "imop", "3楼", "3 этаж", "floor 3", "site" + (item.n || ""));
            const hay = bag.join(" ").toLowerCase();
            return words.every((w) => hay.includes(w));
        }
    };
})();
