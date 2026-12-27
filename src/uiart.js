/* 介面圖示（全部自己畫的向量圖）：技能、職能、介面按鈕。回傳 SVG 字串。 */
(function (root) {
'use strict';
const svg = (vb, body, cls) => `<svg class="${cls}" viewBox="0 0 ${vb} ${vb}" aria-hidden="true">${body}</svg>`;

// ---------------------------------------------------------------- 技能：48×48，底色漸層＋亮面圖案（id 重複無妨，內容相同）
const SHIELD = 'M24 6.500 38 11v11.500c0 9.500-6 15.800-14 19-8-3.200-14-9.500-14-19V11z';
const BLADE = 'M38.500 6.500 36.900 15.200 19.600 32.500 15.500 28.400 32.800 11.100z';
const HILT = 'M12.300 26.600 21.400 35.700 19.300 37.800 16.700 35.200 11.700 40.200 8.900 40.900 7.100 39.100 7.800 36.300 12.800 31.300 10.200 28.700z';
/** 每個技能：[亮底色, 暗底色, 圖案]。圖案用白～淡色，靠底色區分類別：紅＝攻擊、藍＝防禦、綠＝治療、紫＝魔法、橘＝削弱、金＝極限技。 */
const SKILL = {
  atk: ['#b3402e', '#2c0b0b', `<path d="M7 17C15 6 32 4 41 13 31 9 18 11 11 23z" fill="#ffd9b0" opacity=".75"/><path d="${BLADE}" fill="#fff"/><path d="M38.500 6.500 36.900 15.200 19.600 32.500 17.600 30.500z" fill="#c9d3de"/><path d="${HILT}" fill="#f0c680"/>`],
  shot: ['#2f8f6a', '#08261f', `<path d="M13 8C27 11 37 21 40 35" fill="none" stroke="#f3dda4" stroke-width="3.400" stroke-linecap="round"/><path d="M13 8 40 35" stroke="#dff7ec" stroke-width="1.200"/><path d="M8 40 30 18" stroke="#fff" stroke-width="2.600"/><path d="M36 12 33.500 22.500 25.500 14.500z" fill="#fff"/><path d="M7 34.500 13.500 41 9.500 42.500 5.500 38.500z" fill="#8ff0c8"/>`],
  spell: ['#6a4fd0', '#130b36', `<circle cx="24" cy="25" r="11" fill="#b9a4ff" opacity=".45"/><path d="M24 7 27.600 20.400 41 24 27.600 27.600 24 41 20.400 27.600 7 24 20.400 20.400z" fill="#fff"/><path d="M24 14 26 22 34 24 26 26 24 34 22 26 14 24 22 22z" fill="#cdbdff"/><circle cx="36" cy="12" r="2.200" fill="#fff"/><circle cx="12" cy="36" r="1.700" fill="#fff"/><circle cx="37" cy="36" r="1.300" fill="#d9ccff"/>`],
  raise: ['#c39a3c', '#2e1c05', `<path d="M24 41C12 37 6 27 7 13c5 3 9 6 11 11-1-6 0-12 6-18 6 6 7 12 6 18 2-5 6-8 11-11 1 14-5 24-17 28z" fill="#fff6d8"/><path d="M24 41C16 34 14 27 15.500 21.500 18 27 21 30 24 31c3-1 6-4 8.500-9.500C34 27 32 34 24 41z" fill="#f2c55a"/><path d="M24 12v13" stroke="#b9812a" stroke-width="1.600" stroke-linecap="round"/>`],
  swift: ['#8a49c8', '#1d0a33', `<circle cx="24" cy="24" r="15.500" fill="none" stroke="#e7cfff" stroke-width="2.600"/><path d="M24 8.500V12M24 36v3.500M8.500 24H12M36 24h3.500" stroke="#e7cfff" stroke-width="2.200" stroke-linecap="round"/><path d="M27.500 10.500 16 26.500h7L20.500 38 33 21h-7.200z" fill="#fff"/><path d="M27.500 10.500 25.800 21 23 26.500 20.500 38 33 21h-7.200z" fill="#e2b8ff"/>`],
  sprint: ['#7f9a2c', '#1a2206', `<path d="M16 9.500h9.500l-.8 13 11.800 5.200c3 1.300 4.300 3.500 4.300 6.800H15.500z" fill="#fff8d8"/><path d="M15.500 34.500h25.300V38H15z" fill="#d6b45c"/><path d="M16 9.500h9.500l-.3 4.300H15.900z" fill="#d6b45c"/><path d="M5 16h7M3.500 22.500H12M6 29h6" stroke="#e9ffb0" stroke-width="2.200" stroke-linecap="round"/>`],
  arms: ['#4a7393', '#0b1a26', `<circle cx="24" cy="10.500" r="4" fill="none" stroke="#fff" stroke-width="2.800"/><path d="M24 15v25" stroke="#fff" stroke-width="3.400"/><path d="M15.500 20h17" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M8.500 27.500C9.500 35.500 16 40.500 24 41.500c8-1 14.500-6 15.500-14" fill="none" stroke="#cfe4f5" stroke-width="3.400" stroke-linecap="round"/><path d="M5.500 31 8.600 23.500 14 29.500zM42.500 31 39.400 23.500 34 29.500z" fill="#cfe4f5"/>`],
  mit: ['#3f77d6', '#0a1840', `<path d="${SHIELD}" fill="#e8f0ff"/><path d="M24 6.500 38 11v11.500c0 9.500-6 15.800-14 19z" fill="#a9c4f5"/><path d="M24 12.500 32.800 15.200v7.500c0 6-3.500 10.200-8.800 12.800-5.300-2.600-8.800-6.800-8.800-12.800v-7.500z" fill="#2c5cb4"/><path d="M24 17v13M18.500 22.500h11" stroke="#e8f0ff" stroke-width="2.600"/>`],
  inv: ['#d0a02c', '#3a2404', `<path d="M24 2v7M24 39v7M2 24h7M39 24h7M8.500 8.500l5 5M34.500 34.500l5 5M39.500 8.500l-5 5M8.500 39.500l5-5" stroke="#ffeaa8" stroke-width="2.400" stroke-linecap="round"/><path d="M24 9.500 35 13v9.500c0 7.500-4.500 12.500-11 15.500-6.500-3-11-8-11-15.500V13z" fill="#fff8de"/><path d="M24 9.500 35 13v9.500c0 7.500-4.500 12.500-11 15.500z" fill="#f3cf6a"/><path d="M24 15.500l2.200 5 5.300.5-4 3.600 1.200 5.300L24 27.200l-4.700 2.700 1.200-5.300-4-3.600 5.300-.5z" fill="#a8700f"/>`],
  reprisal: ['#c2592a', '#2e0e05', `<path d="M10 8 30 28 26.500 31.500 8.500 13.500z" fill="#fff"/><path d="M38 8 18 28l3.500 3.500 18-18z" fill="#ffd9bd"/><path d="M31.500 25 36 29.500l-3 3L37.500 37 35 39.500 30.500 35l-3 3-4.500-4.500zM16.500 25 12 29.500l3 3L10.500 37 13 39.500 17.500 35l3 3 4.500-4.500z" fill="#f0b45a"/>`],
  pmit: ['#2f9a68', '#07261a', `<path d="M6 34C6 18 14 9 24 9s18 9 18 25" fill="#bff5d6" opacity=".35"/><path d="M6 34C6 18 14 9 24 9s18 9 18 25" fill="none" stroke="#e6fff1" stroke-width="2.800" stroke-linecap="round"/><path d="M24 9v5M10.500 17.500l3.600 3.200M37.500 17.500l-3.600 3.200" stroke="#e6fff1" stroke-width="2"/><circle cx="24" cy="25" r="4" fill="#fff"/><path d="M16.500 39c0-5.500 3-8.500 7.500-8.500s7.500 3 7.500 8.500z" fill="#fff"/><circle cx="13.800" cy="30" r="2.800" fill="#c9f7de"/><circle cx="34.200" cy="30" r="2.800" fill="#c9f7de"/><path d="M8.500 39c0-3.500 2-5.500 5.300-5.500M39.500 39c0-3.500-2-5.500-5.300-5.500" fill="none" stroke="#c9f7de" stroke-width="3" stroke-linecap="round"/>`],
  troub: ['#c84f86', '#30091d', `<path d="M8 24c5-9 11-9 16 0s11 9 16 0" fill="none" stroke="#ffd0e2" stroke-width="2.200" opacity=".7"/><path d="M19 11.500 35 8v20.500" fill="none" stroke="#fff" stroke-width="3"/><path d="M19 11.500V33" stroke="#fff" stroke-width="3"/><path d="M19 11.500 35 8v5.500L19 17z" fill="#fff"/><ellipse cx="15" cy="34" rx="5.600" ry="4.200" transform="rotate(-18 15 34)" fill="#fff"/><ellipse cx="31" cy="30" rx="5.600" ry="4.200" transform="rotate(-18 31 30)" fill="#ffc4da"/>`],
  feint: ['#c98a2c', '#2d1705', `<path d="M10 7.500 28 23l-3.500 3.500L8 10z" fill="#fff"/><path d="M28 23l3-1.200 4.500 4.500-1.800 1.800 4.300 4.300-2.600 2.600-4.300-4.300-1.800 1.800-4.500-4.500 1.200-1.200z" fill="#f4d08c"/><path d="M15 26v10M10 31.500 15 37.500l5-6" fill="none" stroke="#ffe0a8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><path d="M36 8c3 3 4 6 4 10" fill="none" stroke="#ffe0a8" stroke-width="2.200" stroke-linecap="round" opacity=".8"/>`],
  addle: ['#8d5bd6', '#1b0b38', `<path d="M24 24c0-3 4.500-3 4.500.8 0 5.200-8.500 5.700-10 0-1.600-7.300 6-11 12-8.500 8.500 3.500 7.500 15 .5 19-8.500 4.800-19.500.5-21.500-9C7.500 15 15 6.500 25 6.500" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round"/><path d="M36.500 7 38 11l4 1.500-4 1.500-1.500 4-1.500-4-4-1.500 4-1.500z" fill="#e2cbff"/>`],
  lb: ['#e0a92a', '#4a1d05', `<path d="M24 3 28 17 42 10 32.500 22.500 46 26 31.500 29.500 37 43 24.500 33.500 14 44 16 30 2 27 15 21.500 6 9 20 16.500z" fill="#fff3c4"/><path d="M24 12 26.500 20.500 35 17.500 29.500 24 38 26.500 29 28.200 31.500 36 24.500 30.500 18 36.500 19 28.500 10.500 26.500 18.500 23.500 13.500 16.500 21.500 20.500z" fill="#ff9d2e"/><circle cx="24" cy="25" r="4" fill="#fff"/>`],
};
SKILL.sure = ['#5a63c4', '#0d1034', SKILL.arms[2].replace(/#cfe4f5/g, '#d3d6ff')];
const skill = (id) => { const [a, b, body] = SKILL[id]; return svg(48, `<defs><radialGradient id="sk-${id}" cx=".5" cy=".3" r=".85"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient></defs><rect width="48" height="48" fill="url(#sk-${id})"/>${body}<path d="M0 0h48v15C32 20 16 20 0 15z" fill="#fff" opacity=".1"/>`, 'ski'); };

// ---------------------------------------------------------------- 職能（坦克／補師／近戰／遠程／法系）
const ROLE = {
  tank: '<path d="M12 2.500 20 5v6.500c0 5-3.300 8.300-8 10-4.700-1.700-8-5-8-10V5z"/>',
  healer: '<path d="M9.500 3h5v6.500H21v5h-6.500V21h-5v-6.500H3v-5h6.500z"/>',
  melee: '<path d="M21 3l-.8 4.200L10.500 17 7 13.500 16.800 3.800zM5.500 14l4.500 4.500-1.300 1.300-1.300-1.200L4.700 21 3 19.300l2.400-2.700-1.200-1.300z"/>',
  ranged: '<path d="M6 3c8 1.500 13.500 7 15 15l-2.200.4L12.700 12.700 6.500 19 8 21l-2.600.6L2.400 18.600 3 16l2 1.500 6.300-6.200L5.600 5.200z"/>',
  caster: '<path d="M12 2l2.200 6 6.300-1.300L16.200 12l4.300 5.300-6.300-1.300L12 22l-2.200-6-6.300 1.300L7.800 12 3.500 6.700 9.800 8z"/>',
};
const ROLE_OF = ['tank', 'tank', 'healer', 'healer', 'melee', 'melee', 'ranged', 'caster'];
const role = (slot) => svg(24, `<g fill="currentColor">${ROLE[ROLE_OF[slot]]}</g>`, 'rli');

// ---------------------------------------------------------------- 介面按鈕（線條圖）
const GLYPH = {
  back: '<path d="M15 5l-7 7 7 7"/>', pause: '<path d="M9 5.500v13M15 5.500v13" stroke-width="3"/>', play: '<path d="M8 5l11 7-11 7z" fill="currentColor"/>',
  redo: '<path d="M4.500 12a7.500 7.500 0 1 0 2.300-5.400M4.500 4v4.500H9"/>', gear: '<circle cx="12" cy="12" r="3.200"/><path d="M12 3v2.800M12 18.200V21M3 12h2.800M18.200 12H21M5.600 5.600l2 2M16.400 16.400l2 2M5.600 18.400l2-2M16.400 7.600l2-2"/>',
  snd: '<path d="M4 10v4h3.200l4.800 4V6l-4.800 4zM15.500 9c1.300 1.800 1.300 4.200 0 6M18.300 6.500c2.700 3.200 2.700 7.800 0 11"/>', mute: '<path d="M4 10v4h3.200l4.800 4V6l-4.800 4zM16 9.500l5 5M21 9.500l-5 5"/>',
  pin: '<path d="M12 21s6-5.700 6-11a6 6 0 0 0-12 0c0 5.300 6 11 6 11z"/><circle cx="12" cy="10" r="2"/>', ppl: '<circle cx="9" cy="8" r="3"/><path d="M3.500 19c.5-3.500 2.700-5 5.500-5s5 1.500 5.500 5M16 5.500a2.700 2.700 0 0 1 0 5.200M17.500 14.300c1.800.6 2.800 2.100 3 4.700"/>',
  help: '<circle cx="12" cy="12" r="8.500"/><path d="M9.600 9.600c.2-3.400 5-3.200 4.800-.1-.1 1.900-2.400 2-2.400 4.100M12 16.800v.2"/>', close: '<path d="M6 6l12 12M18 6L6 18"/>', dice: '<rect x="4.500" y="4.500" width="15" height="15" rx="3"/><path d="M9 9v.1M15 9v.1M9 15v.1M15 15v.1M12 12v.1" stroke-width="2.600"/>',
  bot: '<rect x="5" y="8" width="14" height="10.500" rx="2.500"/><path d="M12 8V4.500M9.500 12.500v1.500M14.500 12.500v1.500M2.500 12v3M21.500 12v3"/>', door: '<path d="M13 4H5.500v16H13M10 12h10.500M17 8l4 4-4 4"/>', flag: '<path d="M6 21V4M6 5c4-2.500 8 2.500 12 0v8.500c-4 2.500-8-2.500-12 0"/>', rew: '<path d="M11.500 6l-8 6 8 6zM20.500 6l-8 6 8 6z" fill="currentColor"/>', eye: '<path d="M2.500 12c3-4.700 6-6.500 9.500-6.500s6.500 1.800 9.500 6.500c-3 4.700-6 6.500-9.500 6.500S5.500 16.700 2.500 12z"/><circle cx="12" cy="12" r="2.800"/>',
};
const glyph = (name) => svg(24, `<g fill="none" stroke="currentColor" stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round">${GLYPH[name]}</g>`, 'gl');
/** 把頁面上 data-g="名稱" 的元素填入按鈕圖示。 */
const fill = (el) => el.querySelectorAll('[data-g]').forEach((x) => { x.insertAdjacentHTML('afterbegin', glyph(x.dataset.g)); });

root.UWU_ART = { skill, role, glyph, fill };
})(window);
