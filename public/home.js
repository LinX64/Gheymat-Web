(function () {
  'use strict';
  var store = document.getElementById('homeData');
  if (!store) return;
  var root = document.documentElement;
  var body = document.body;
  var LANGS = ['en', 'fa', 'de', 'tr'];
  var LOCALES = ['en-US', 'fa-IR', 'de-DE', 'tr-TR'];
  var L = Math.max(0, LANGS.indexOf(root.lang));
  var fa = L === 1;
  var BASE = L ? '/' + root.lang : '', PRO = BASE + '/pro';
  var locale = LOCALES[L];
  var DAY = 864e5;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  function solid(d) { return '<svg viewBox="-16 -16 288 288" aria-hidden="true" fill="currentColor"><path d="' + d + '"/></svg>'; }
  var ICONS = {
    "prices": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><path d=\"M4 3a1 1 0 0 1 1 1v14h15a1 1 0 0 1 0 2H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z\"/><path d=\"M7 16v-3l4-5 3 3 5-6v11z\"/></svg>",
    "markets": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><rect x=\"3\" y=\"11\" width=\"5\" height=\"10\" rx=\"1.5\"/><rect x=\"9.5\" y=\"3\" width=\"5\" height=\"18\" rx=\"1.5\"/><rect x=\"16\" y=\"8\" width=\"5\" height=\"13\" rx=\"1.5\"/></svg>",
    "insights": '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 1.8a7.2 7.2 0 0 0-4.4 12.9c1 .8 1.6 1.7 1.7 2.7h5.4c.1-1 .7-1.9 1.7-2.7A7.2 7.2 0 0 0 12 1.8zM10 18.8h4a.9.9 0 0 1 0 1.8h-4a.9.9 0 0 1 0-1.8zM11 21.6h2a.8.8 0 0 1 0 1.6h-2a.8.8 0 0 1 0-1.6z"/></svg>',
    "convert": '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><g transform="rotate(90 12 12)"><path d="M15 3l6 5-6 5v-3H4V6h11zM9 11l-6 5 6 5v-3h11v-4H9z"/></g></svg>',
    "gap": solid("M128,24A104,104,0,1,0,232,128,104.11,104.11,0,0,0,128,24Zm12,152h-4v8a8,8,0,0,1-16,0v-8H104a8,8,0,0,1,0-16h36a12,12,0,0,0,0-24H116a28,28,0,0,1,0-56h4V72a8,8,0,0,1,16,0v8h16a8,8,0,0,1,0,16H116a12,12,0,0,0,0,24h24a28,28,0,0,1,0,56Z"),
    "coin": solid("M184,89.57V84c0-25.08-37.83-44-88-44S8,58.92,8,84v40c0,20.89,26.25,37.49,64,42.46V172c0,25.08,37.83,44,88,44s88-18.92,88-44V132C248,111.3,222.58,94.68,184,89.57ZM56,146.87C36.41,141.4,24,132.39,24,124V109.93c8.16,5.78,19.09,10.44,32,13.57Zm80-23.37c12.91-3.13,23.84-7.79,32-13.57V124c0,8.39-12.41,17.4-32,22.87Zm-16,71.37C100.41,189.4,88,180.39,88,172v-4.17c2.63.1,5.29.17,8,.17,3.88,0,7.67-.13,11.39-.35A121.92,121.92,0,0,0,120,171.41Zm0-44.62A163,163,0,0,1,96,152a163,163,0,0,1-24-1.75V126.46A183.74,183.74,0,0,0,96,128a183.74,183.74,0,0,0,24-1.54Zm64,48a165.45,165.45,0,0,1-48,0V174.4a179.48,179.48,0,0,0,24,1.6,183.74,183.74,0,0,0,24-1.54ZM232,172c0,8.39-12.41,17.4-32,22.87V171.5c12.91-3.13,23.84-7.79,32-13.57Z"),
    "bank": solid("M248,208a8,8,0,0,1-8,8H16a8,8,0,0,1,0-16H240A8,8,0,0,1,248,208ZM16.3,98.18a8,8,0,0,1,3.51-9l104-64a8,8,0,0,1,8.38,0l104,64A8,8,0,0,1,232,104H208v64h16a8,8,0,0,1,0,16H32a8,8,0,0,1,0-16H48V104H24A8,8,0,0,1,16.3,98.18ZM144,160a8,8,0,0,0,16,0V112a8,8,0,0,0-16,0Zm-48,0a8,8,0,0,0,16,0V112a8,8,0,0,0-16,0Z"),
    "near": solid("M128,16a88.1,88.1,0,0,0-88,88c0,75.3,80,132.17,83.41,134.55a8,8,0,0,0,9.18,0C136,236.17,216,179.3,216,104A88.1,88.1,0,0,0,128,16Zm0,56a32,32,0,1,1-32,32A32,32,0,0,1,128,72Z"),
    "invest": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><rect x=\"4\" y=\"7\" width=\"6\" height=\"10\" rx=\"1.5\"/><rect x=\"6\" y=\"3\" width=\"2\" height=\"18\" rx=\"1\"/><rect x=\"14\" y=\"5\" width=\"6\" height=\"11\" rx=\"1.5\"/><rect x=\"16\" y=\"2\" width=\"2\" height=\"19\" rx=\"1\"/></svg>",
    "learn": solid("M240,56V200a8,8,0,0,1-8,8H160a24,24,0,0,0-24,23.94,7.9,7.9,0,0,1-5.12,7.55A8,8,0,0,1,120,232a24,24,0,0,0-24-24H24a8,8,0,0,1-8-8V56a8,8,0,0,1,8-8H88a32,32,0,0,1,32,32v87.73a8.17,8.17,0,0,0,7.47,8.25,8,8,0,0,0,8.53-8V80a32,32,0,0,1,32-32h64A8,8,0,0,1,240,56Z"),
    "dates": solid("M208,32H184V24a8,8,0,0,0-16,0v8H88V24a8,8,0,0,0-16,0v8H48A16,16,0,0,0,32,48V208a16,16,0,0,0,16,16H208a16,16,0,0,0,16-16V48A16,16,0,0,0,208,32Zm0,48H48V48H72v8a8,8,0,0,0,16,0V48h80v8a8,8,0,0,0,16,0V48h24Z"),
    "sig": "<svg width=\"19\" height=\"12\" viewBox=\"0 0 19 12\" fill=\"currentColor\"><rect x=\"0\" y=\"8\" width=\"3.4\" height=\"4\" rx=\"1\"></rect><rect x=\"5.2\" y=\"5.5\" width=\"3.4\" height=\"6.5\" rx=\"1\"></rect><rect x=\"10.4\" y=\"2.8\" width=\"3.4\" height=\"9.2\" rx=\"1\"></rect><rect x=\"15.6\" y=\"0\" width=\"3.4\" height=\"12\" rx=\"1\"></rect></svg>",
    "wifi": "<svg width=\"17\" height=\"12\" viewBox=\"0 0 17 12\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\"><path d=\"M1.5 4.2a10 10 0 0 1 14 0\"></path><path d=\"M4 7a6.5 6.5 0 0 1 9 0\"></path><circle cx=\"8.5\" cy=\"10\" r=\"1\" fill=\"currentColor\"></circle></svg>",
    "batt": "<svg width=\"27\" height=\"13\" viewBox=\"0 0 27 13\"><rect x=\"0.5\" y=\"0.5\" width=\"23\" height=\"12\" rx=\"3.5\" fill=\"none\" stroke=\"currentColor\" stroke-opacity=\".4\"></rect><rect x=\"2\" y=\"2\" width=\"20\" height=\"9\" rx=\"2.2\" fill=\"currentColor\"></rect><path d=\"M25 4.5v4a2 2 0 0 0 0-4z\" fill=\"currentColor\" fill-opacity=\".4\"></path></svg>",
    "bell": solid("M221.8,175.94C216.25,166.38,208,139.33,208,104a80,80,0,1,0-160,0c0,35.34-8.26,62.38-13.81,71.94A16,16,0,0,0,48,200H88.81a40,40,0,0,0,78.38,0H208a16,16,0,0,0,13.8-24.06ZM128,216a24,24,0,0,1-22.62-16h45.24A24,24,0,0,1,128,216Z"),
    "ask": solid("M208,144a15.78,15.78,0,0,1-10.42,14.94L146,178l-19,51.62a15.92,15.92,0,0,1-29.88,0L78,178l-51.62-19a15.92,15.92,0,0,1,0-29.88L78,110l19-51.62a15.92,15.92,0,0,1,29.88,0L146,110l51.62,19A15.78,15.78,0,0,1,208,144ZM152,48h16V64a8,8,0,0,0,16,0V48h16a8,8,0,0,0,0-16H184V16a8,8,0,0,0-16,0V32H152a8,8,0,0,0,0,16Zm88,32h-8V72a8,8,0,0,0-16,0v8h-8a8,8,0,0,0,0,16h8v8a8,8,0,0,0,16,0V96h8a8,8,0,0,0,0-16Z"),
    "gold": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M6 3h12l4 6-10 13L2 9zM11 3 8 9l4 13 4-13-3-6M2 9h20\"/></svg>",
    "ingots": "<svg viewBox=\"0 0 26 26\" aria-hidden=\"true\" fill=\"currentColor\"><path d=\"M7 5h12l2.5 7h-17zM4 13.5h8.2L13.5 21h-12zM14 13.5h8l2.5 7.5H15z\"/><path d=\"M8 6.5h10M5 15h6M15 15h6\" stroke=\"#fff\" stroke-opacity=\".6\" stroke-width=\"1.2\" stroke-linecap=\"round\"/></svg>",
    "swap": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M7.5 20V4M3.5 8l4-4 4 4M16.5 4v16M12.5 16l4 4 4-4\"/></svg>",
    "close": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M18 6 6 18M6 6l12 12\"/></svg>",
    "user": solid("M230.93,220a8,8,0,0,1-6.93,4H32a8,8,0,0,1-6.92-12c15.23-26.33,38.7-45.21,66.09-54.16a72,72,0,1,1,73.66,0c27.39,8.95,50.86,27.83,66.09,54.16A8,8,0,0,1,230.93,220Z"),
    "find": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><circle cx=\"11\" cy=\"11\" r=\"7\"/><path d=\"m20 20-4-4\"/></svg>",
    "drop": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m7 10 5 5 5-5\"/></svg>",
    "next": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m9 5 7 7-7 7\"/></svg>",
    "verdict": solid("M128,24A104,104,0,1,0,232,128,104.11,104.11,0,0,0,128,24Zm45.66,85.66-56,56a8,8,0,0,1-11.32,0l-24-24a8,8,0,0,1,11.32-11.32L112,148.69l50.34-50.35a8,8,0,0,1,11.32,11.32Z"),
    "recap": solid("M208,32H48A16,16,0,0,0,32,48V208a16,16,0,0,0,16,16H208a16,16,0,0,0,16-16V48A16,16,0,0,0,208,32ZM68,188a12,12,0,1,1,12-12A12,12,0,0,1,68,188Zm0-48a12,12,0,1,1,12-12A12,12,0,0,1,68,140Zm0-48A12,12,0,1,1,80,80,12,12,0,0,1,68,92Zm124,92H104a8,8,0,0,1,0-16h88a8,8,0,0,1,0,16Zm0-48H104a8,8,0,0,1,0-16h88a8,8,0,0,1,0,16Zm0-48H104a8,8,0,0,1,0-16h88a8,8,0,0,1,0,16Z"),
    "plus": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 5v14M5 12h14\"/></svg>",
    "back": "<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m15 5-7 7 7 7\"/></svg>",
  };
  var MAP = "M98 2h0M102 2h0M106 2h0M110 2h0M114 2h0M118 2h0M122 2h0M126 2h0M130 2h0M134 2h0M138 2h0M102 6h0M106 6h0M110 6h0M114 6h0M118 6h0M122 6h0M126 6h0M130 6h0M134 6h0M138 6h0M234 6h0M238 6h0M242 6h0M246 6h0M250 6h0M254 6h0M258 6h0M262 6h0M266 6h0M270 6h0M274 6h0M278 6h0M14 10h0M18 10h0M22 10h0M110 10h0M114 10h0M118 10h0M122 10h0M126 10h0M130 10h0M134 10h0M138 10h0M182 10h0M186 10h0M6 14h0M10 14h0M14 14h0M18 14h0M22 14h0M26 14h0M110 14h0M114 14h0M118 14h0M122 14h0M126 14h0M130 14h0M174 14h0M178 14h0M182 14h0M186 14h0M6 18h0M10 18h0M14 18h0M18 18h0M22 18h0M26 18h0M110 18h0M114 18h0M118 18h0M122 18h0M166 18h0M170 18h0M174 18h0M178 18h0M182 18h0M186 18h0M170 22h0M174 22h0M178 22h0M182 22h0M186 22h0M170 26h0M174 26h0M178 26h0M182 26h0M186 26h0M178 30h0M182 30h0M186 30h0M190 30h0M194 30h0M198 30h0M202 30h0M206 30h0M210 30h0M214 30h0M218 30h0M222 30h0M226 30h0M230 30h0M234 30h0M238 30h0M242 30h0M246 30h0M250 30h0M254 30h0M258 30h0M262 30h0M266 30h0M270 30h0M274 30h0M278 30h0M282 30h0M286 30h0M290 30h0M98 34h0M102 34h0M178 34h0M182 34h0M186 34h0M190 34h0M194 34h0M198 34h0M202 34h0M206 34h0M210 34h0M214 34h0M218 34h0M222 34h0M226 34h0M230 34h0M286 34h0M178 38h0M182 38h0M186 38h0M190 38h0M194 38h0M198 38h0M202 38h0M206 38h0M210 38h0M214 38h0M218 38h0M222 38h0M226 38h0M230 38h0M286 38h0M182 42h0M206 42h0M210 42h0M214 42h0M218 42h0M222 42h0M226 42h0M230 42h0M290 42h0M158 46h0M162 46h0M166 46h0M194 46h0M198 46h0M222 46h0M226 46h0M230 46h0M286 46h0M290 46h0M154 50h0M158 50h0M162 50h0M166 50h0M170 50h0M174 50h0M178 50h0M194 50h0M198 50h0M222 50h0M226 50h0M230 50h0M150 54h0M154 54h0M158 54h0M162 54h0M166 54h0M170 54h0M174 54h0M178 54h0M182 54h0M186 54h0M190 54h0M194 54h0M198 54h0M222 54h0M226 54h0M230 54h0M62 58h0M66 58h0M150 58h0M154 58h0M158 58h0M162 58h0M166 58h0M170 58h0M174 58h0M178 58h0M182 58h0M186 58h0M190 58h0M198 58h0M202 58h0M206 58h0M222 58h0M66 62h0M70 62h0M78 62h0M146 62h0M150 62h0M154 62h0M158 62h0M162 62h0M166 62h0M170 62h0M174 62h0M178 62h0M182 62h0M186 62h0M190 62h0M194 62h0M198 62h0M202 62h0M206 62h0M210 62h0M70 66h0M74 66h0M78 66h0M146 66h0M150 66h0M154 66h0M158 66h0M162 66h0M166 66h0M170 66h0M174 66h0M178 66h0M182 66h0M186 66h0M190 66h0M194 66h0M202 66h0M206 66h0M250 66h0M254 66h0M258 66h0M262 66h0M78 70h0M146 70h0M150 70h0M154 70h0M158 70h0M162 70h0M166 70h0M170 70h0M174 70h0M178 70h0M182 70h0M186 70h0M190 70h0M194 70h0M198 70h0M250 70h0M254 70h0M258 70h0M90 74h0M94 74h0M98 74h0M102 74h0M150 74h0M154 74h0M158 74h0M162 74h0M166 74h0M170 74h0M174 74h0M178 74h0M182 74h0M186 74h0M190 74h0M194 74h0M198 74h0M202 74h0M90 78h0M94 78h0M98 78h0M102 78h0M106 78h0M154 78h0M158 78h0M162 78h0M166 78h0M170 78h0M174 78h0M178 78h0M182 78h0M186 78h0M190 78h0M194 78h0M198 78h0M202 78h0M90 82h0M170 82h0M174 82h0M178 82h0M182 82h0M186 82h0M190 82h0M194 82h0M198 82h0M86 86h0M90 86h0M174 86h0M178 86h0M182 86h0M186 86h0M190 86h0M194 86h0M198 86h0M86 90h0M90 90h0M174 90h0M178 90h0M182 90h0M186 90h0M190 90h0M194 90h0M198 90h0M90 94h0M174 94h0M178 94h0M182 94h0M186 94h0M190 94h0M194 94h0M174 98h0M178 98h0M182 98h0M186 98h0M190 98h0M194 98h0M174 102h0M178 102h0M182 102h0M186 102h0M190 102h0M194 102h0M174 106h0M178 106h0M182 106h0M186 106h0M190 106h0M194 106h0M178 110h0M182 110h0M186 110h0M190 110h0M178 114h0M182 114h0M186 114h0M94 118h0M98 118h0M102 118h0M106 118h0M110 118h0M178 118h0M182 118h0M94 122h0M98 122h0M102 122h0M106 122h0M94 126h0M98 126h0M94 130h0M98 130h0M94 134h0M98 134h0M202 46h0M206 46h0M210 46h0M214 46h0M218 46h0M202 50h0M206 50h0M210 50h0M214 50h0M218 50h0M202 54h0M206 54h0M210 54h0M214 54h0M218 54h0M34 10h0M38 10h0M42 10h0M46 10h0M50 10h0M54 10h0M58 10h0M62 10h0M66 10h0M70 10h0M74 10h0M78 10h0M82 10h0M106 10h0M30 14h0M34 14h0M38 14h0M42 14h0M46 14h0M50 14h0M54 14h0M58 14h0M62 14h0M66 14h0M70 14h0M74 14h0M78 14h0M82 14h0M86 14h0M90 14h0M30 18h0M34 18h0M38 18h0M42 18h0M46 18h0M50 18h0M54 18h0M58 18h0M62 18h0M66 18h0M70 18h0M74 18h0M78 18h0M82 18h0M86 18h0M90 18h0M94 18h0M98 18h0M30 22h0M34 22h0M38 22h0M42 22h0M46 22h0M50 22h0M54 22h0M58 22h0M62 22h0M66 22h0M70 22h0M74 22h0M78 22h0M82 22h0M86 22h0M90 22h0M94 22h0M98 22h0M102 22h0M38 26h0M42 26h0M46 26h0M50 26h0M54 26h0M58 26h0M62 26h0M66 26h0M70 26h0M74 26h0M78 26h0M82 26h0M86 26h0M90 26h0M94 26h0M98 26h0M102 26h0M106 26h0M42 30h0M46 30h0M50 30h0M54 30h0M58 30h0M62 30h0M66 30h0M70 30h0M74 30h0M78 30h0M82 30h0M86 30h0M90 30h0M94 30h0M98 30h0M102 30h0M106 30h0M166 30h0M170 30h0M174 30h0M46 34h0M50 34h0M54 34h0M58 34h0M62 34h0M66 34h0M70 34h0M74 34h0M78 34h0M82 34h0M86 34h0M90 34h0M94 34h0M158 34h0M162 34h0M166 34h0M170 34h0M174 34h0M234 34h0M238 34h0M242 34h0M246 34h0M250 34h0M254 34h0M258 34h0M262 34h0M266 34h0M270 34h0M274 34h0M278 34h0M282 34h0M46 38h0M50 38h0M54 38h0M58 38h0M62 38h0M66 38h0M70 38h0M74 38h0M78 38h0M82 38h0M86 38h0M90 38h0M94 38h0M158 38h0M162 38h0M166 38h0M234 38h0M238 38h0M242 38h0M246 38h0M250 38h0M254 38h0M258 38h0M262 38h0M266 38h0M270 38h0M274 38h0M278 38h0M282 38h0M46 42h0M50 42h0M54 42h0M58 42h0M62 42h0M66 42h0M70 42h0M74 42h0M78 42h0M82 42h0M86 42h0M90 42h0M154 42h0M158 42h0M174 42h0M234 42h0M238 42h0M242 42h0M246 42h0M250 42h0M254 42h0M258 42h0M262 42h0M266 42h0M270 42h0M278 42h0M50 46h0M54 46h0M58 46h0M62 46h0M66 46h0M70 46h0M74 46h0M78 46h0M82 46h0M86 46h0M90 46h0M234 46h0M238 46h0M242 46h0M246 46h0M250 46h0M254 46h0M258 46h0M262 46h0M266 46h0M270 46h0M278 46h0M54 50h0M58 50h0M62 50h0M66 50h0M70 50h0M74 50h0M78 50h0M82 50h0M86 50h0M234 50h0M238 50h0M242 50h0M246 50h0M250 50h0M254 50h0M258 50h0M262 50h0M266 50h0M270 50h0M58 54h0M62 54h0M66 54h0M70 54h0M74 54h0M234 54h0M238 54h0M242 54h0M246 54h0M250 54h0M254 54h0M258 54h0M262 54h0M266 54h0M270 54h0M210 58h0M226 58h0M230 58h0M234 58h0M238 58h0M242 58h0M246 58h0M250 58h0M254 58h0M258 58h0M262 58h0M266 58h0M270 58h0M226 62h0M230 62h0M234 62h0M238 62h0M246 62h0M250 62h0M254 62h0M258 62h0M262 62h0M230 66h0M234 66h0M234 70h0M218 10h0M222 10h0M226 10h0M230 10h0M234 10h0M238 10h0M242 10h0M246 10h0M250 10h0M254 10h0M258 10h0M262 10h0M266 10h0M270 10h0M274 10h0M278 10h0M282 10h0M286 10h0M290 10h0M294 10h0M298 10h0M302 10h0M306 10h0M310 10h0M314 10h0M190 14h0M194 14h0M198 14h0M202 14h0M206 14h0M210 14h0M214 14h0M218 14h0M222 14h0M226 14h0M230 14h0M234 14h0M238 14h0M242 14h0M246 14h0M250 14h0M254 14h0M258 14h0M262 14h0M266 14h0M270 14h0M274 14h0M278 14h0M282 14h0M286 14h0M290 14h0M294 14h0M298 14h0M302 14h0M306 14h0M310 14h0M314 14h0M318 14h0M322 14h0M326 14h0M190 18h0M194 18h0M198 18h0M202 18h0M206 18h0M210 18h0M214 18h0M218 18h0M222 18h0M226 18h0M230 18h0M234 18h0M238 18h0M242 18h0M246 18h0M250 18h0M254 18h0M258 18h0M262 18h0M266 18h0M270 18h0M274 18h0M278 18h0M282 18h0M286 18h0M290 18h0M294 18h0M298 18h0M302 18h0M306 18h0M310 18h0M314 18h0M318 18h0M190 22h0M194 22h0M198 22h0M202 22h0M206 22h0M210 22h0M214 22h0M218 22h0M222 22h0M226 22h0M230 22h0M234 22h0M238 22h0M242 22h0M246 22h0M250 22h0M254 22h0M258 22h0M262 22h0M266 22h0M270 22h0M274 22h0M278 22h0M282 22h0M286 22h0M290 22h0M294 22h0M298 22h0M302 22h0M306 22h0M310 22h0M158 26h0M190 26h0M194 26h0M198 26h0M202 26h0M206 26h0M210 26h0M214 26h0M218 26h0M222 26h0M226 26h0M230 26h0M234 26h0M238 26h0M242 26h0M246 26h0M250 26h0M254 26h0M258 26h0M262 26h0M266 26h0M270 26h0M274 26h0M278 26h0M282 26h0M286 26h0M290 26h0M294 26h0M298 26h0M158 30h0M186 42h0M190 42h0M194 42h0M198 42h0M202 42h0M94 82h0M98 82h0M102 82h0M106 82h0M110 82h0M94 86h0M98 86h0M102 86h0M106 86h0M110 86h0M114 86h0M118 86h0M94 90h0M98 90h0M102 90h0M106 90h0M110 90h0M114 90h0M118 90h0M122 90h0M126 90h0M94 94h0M98 94h0M102 94h0M106 94h0M110 94h0M114 94h0M118 94h0M122 94h0M94 98h0M98 98h0M102 98h0M106 98h0M110 98h0M114 98h0M118 98h0M122 98h0M282 98h0M286 98h0M290 98h0M98 102h0M102 102h0M106 102h0M110 102h0M114 102h0M118 102h0M278 102h0M282 102h0M286 102h0M290 102h0M294 102h0M98 106h0M102 106h0M106 106h0M110 106h0M114 106h0M118 106h0M270 106h0M274 106h0M278 106h0M282 106h0M286 106h0M290 106h0M294 106h0M298 106h0M94 110h0M98 110h0M102 110h0M106 110h0M110 110h0M114 110h0M270 110h0M274 110h0M278 110h0M282 110h0M286 110h0M290 110h0M294 110h0M298 110h0M302 110h0M94 114h0M98 114h0M102 114h0M106 114h0M110 114h0M270 114h0M274 114h0M278 114h0M282 114h0M286 114h0M290 114h0M294 114h0M298 114h0M302 114h0M270 118h0M286 118h0M290 118h0M294 118h0M298 118h0M294 122h0M298 122h0";
  var REGIONS = [['usd', 28, 92, 34, 54], ['eur', 148, 180, 30, 50], ['gbp', 138, 148, 24, 36], ['try', 180, 198, 40, 50], ['aed', 202, 212, 58, 66], ['toman', 202, 218, 46, 54]];
  var ROWS = {
    "usd": ["currencies", "USD", "us", ["US dollar", "دلار آمریکا", "US-Dollar", "ABD doları"]],
    "eur": ["currencies", "EUR", "eu", ["Euro", "یورو", "Euro", "Euro"]],
    "aed": ["currencies", "AED", "ae", ["UAE dirham", "درهم امارات", "VAE-Dirham", "BAE dirhemi"]],
    "gbp": ["currencies", "GBP", "gb", ["British pound", "پوند انگلیس", "Britisches Pfund", "İngiliz sterlini"]],
    "try": ["currencies", "TRY", "tr", ["Turkish lira", "لیر ترکیه", "Türkische Lira", "Türk lirası"]],
    "gram": ["gold", "18K", null, ["Gold 18k", "طلای ۱۸ عیار", "Gold 18 Karat", "18 ayar altın"]],
    "emami": ["coins", "EMAMI", null, ["Emami coin", "سکه امامی", "Emami-Münze", "Emami sikkesi"]],
    "btc": ["crypto", "BTC", null, ["Bitcoin", "بیت‌کوین", "Bitcoin", "Bitcoin"]],
    "eth": ["crypto", "ETH", null, ["Ethereum", "اتریوم", "Ethereum", "Ethereum"]]
  };
  var CATS = [["currencies", ["Currencies", "ارزها", "Währungen", "Döviz"]], ["gold", ["Gold", "طلا", "Gold", "Altın"]], ["coins", ["Coins", "سکه", "Münzen", "Sikkeler"]], ["crypto", ["Crypto", "رمزارز", "Krypto", "Kripto"]]];
  var GLYPHS = { btc: '₿', eth: 'Ξ' };
  var AMOUNTS = { currencies: [100, 200, 500, 1000, 2000, 5000], gold: [1, 5, 10, 50, 100, 500], coins: [1, 2, 5, 10, 25, 50], crypto: [0.01, 0.1, 0.5, 1, 5, 10] };
  var TILES = { verdict: ['indigo', 'weigh'], recap: ['teal', 'week'], learn: ['violet', 'page'], dates: ['teal', 'days'], setalert: ['teal', 'ring', 'alerts', 'bell'], invest: ['indigo', 'rise', 'invest'] };
  var TABS = ['prices', 'markets', 'insights', 'invest', 'convert'];
  var PERIODS = { '1W': 7, '1M': 30, '3M': 90, '1Y': 365 };
  var SPANS = { '1W': 'w1', '1M': 'm1', '3M': 'm3', '1Y': 'y1' };
  var T = {
    "since": ["since {date}", "از {date}", "seit {date}", "{date} sonrası"],
    "searchbar": ["Search", "جستجو", "Suchen", "Ara"],
    "invest": ["Invest", "سرمایه", "Invest", "Yatırım"],
    "noidea": ["No new idea", "ایدهٔ تازه‌ای نیست", "Keine neue Idee", "Yeni fikir yok"],
    "dollar": ["Dollar", "دلار", "Dollar", "Dolar"],
    "dollarin": ["Dollar in {year}", "دلار در {year}", "Dollar {year}", "{year} yılında dolar"],
    "month": ["This month", "این ماه", "Dieser Monat", "Bu ay"],
    "coinweek": ["Bitcoin, last 7 days", "بیت‌کوین، ۷ روز گذشته", "Bitcoin, letzte 7 Tage", "Bitcoin, son 7 gün"],
    "alertfor": ["{name} alert", "هشدار {name}", "{name}: Warnung", "{name} uyarısı"],
    "togo": ["{price} to go", "{price} مانده", "noch {price}", "{price} kaldı"],
    "goal": ["Target", "هدف", "Ziel", "Hedef"],
    "setalert": ["Set alert", "ساخت هشدار", "Warnung", "Uyarı kur"],
    "trip": ["{n} lira in Istanbul", "{n} لیر در استانبول", "{n} Lira in Istanbul", "İstanbul’da {n} lira"],
    "tools": ["Tools", "ابزارها", "Werkzeuge", "Araçlar"],
    "gap": ["Tether", "تتر", "Tether", "Tether"],
    "coin": ["Coin", "سکه", "Münze", "Sikke"],
    "bank": ["Bank times", "ساعت بانک‌ها", "Bankzeiten", "Banka saatleri"],
    "near": ["Near you", "نزدیک شما", "In der Nähe", "Yakınınızda"],
    "risk": ["Not advice. You can lose money.", "مشاوره نیست. ممکن است پول از دست بدهید.", "Keine Beratung. Du kannst Geld verlieren.", "Tavsiye değil. Para kaybedebilirsiniz."],
    "learn": ["Learn", "آموزش", "Lernen", "Öğren"],
    "dates": ["Dates", "تاریخ‌ها", "Termine", "Tarihler"],
    "now": ["Now", "اکنون", "Jetzt", "Şimdi"],
    "edit": ["Edit", "ویرایش", "Bearbeiten", "Düzenle"],
    "addfav": ["Add favourite", "افزودن علاقه‌مندی", "Favorit hinzufügen", "Favori ekle"],
    "seeall": ["See all", "دیدن همه", "Alle ansehen", "Tümünü gör"],
    "cars": ["Cars", "خودرو", "Autos", "Otomobiller"],
    "worldprices": ["World prices", "قیمت‌های جهانی", "Weltmarktpreise", "Dünya fiyatları"],
    "metals": ["Metals", "فلزات", "Metalle", "Metaller"],
    "energy": ["Energy", "انرژی", "Energie", "Enerji"],
    "forex": ["Forex", "فارکس", "Forex", "Forex"],
    "pro": ["Pro", "پرو", "Pro", "Pro"],
    "ask": ["Ask", "بپرس", "Fragen", "Sor"],
    "toman": ["toman", "تومان", "Toman", "toman"],
    "1W": ["1W", "۱ هفته", "1W", "1H"],
    "1M": ["1M", "۱ ماه", "1M", "1A"],
    "3M": ["3M", "۳ ماه", "3M", "3A"],
    "1Y": ["1Y", "۱ سال", "1J", "1Y"],
    "w1": ["this week", "این هفته", "diese Woche", "bu hafta"],
    "m1": ["this month", "این ماه", "diesen Monat", "bu ay"],
    "m3": ["past 3 months", "۳ ماه اخیر", "3 Monate", "3 ay"],
    "y1": ["past year", "یک سال اخیر", "1 Jahr", "1 yıl"],
    "high": ["High", "بالاترین", "Hoch", "En yüksek"],
    "low": ["Low", "پایین‌ترین", "Tief", "En düşük"],
    "example": ["Example data", "دادهٔ نمونه", "Beispieldaten", "Örnek veri"],
    "fav": ["Favourites", "علاقه‌مندی‌ها", "Favoriten", "Favoriler"],
    "brief": ["Today's AI brief", "خلاصهٔ هوشمند امروز", "Heutiger KI-Überblick", "Bugünün AI özeti"],
    "verdict": ["Verdict", "نتیجه", "Check", "Sonuç"],
    "recap": ["Recap", "خلاصه", "Rückblick", "Haftalık"],
    "youralerts": ["Your alerts", "هشدارهای من", "Deine Warnungen", "Uyarılarınız"],
    "active1": ["active alert", "هشدار فعال", "aktive Warnung", "etkin uyarı"],
    "active": ["active alerts", "هشدار فعال", "aktive Warnungen", "etkin uyarı"],
    "tehran": ["Tehran", "تهران", "Teheran", "Tahran"],
    "paused": ["Paused", "متوقف", "Pausiert", "Duraklatıldı"],
    "pergram": ["Per gram", "هر گرم", "Pro Gramm", "Gram başına"],
    "goldcoin": ["Gold coin", "سکهٔ طلا", "Goldmünze", "Altın sikke"],
    "titleabove": ["{name} above {price}", "{name} بالاتر از {price}", "{name} über {price}", "{name}, {price} üstünde"],
    "titlebelow": ["{name} below {price}", "{name} پایین‌تر از {price}", "{name} unter {price}", "{name}, {price} altında"],
    "switch": ["Next price", "قیمت بعدی", "Nächster Preis", "Sonraki fiyat"],
    "search": ["Search markets", "جستجوی بازارها", "Märkte suchen", "Piyasalarda ara"],
    "up": ["up", "صعودی", "im Plus", "yükselen"],
    "down": ["down", "نزولی", "im Minus", "düşen"],
    "mover": ["Top mover", "بیشترین تغییر", "Top-Bewegung", "En çok oynayan"],
    "insights": ["Insights", "بینش‌ها", "Insights", "Analizler"],
    "movers": ["Movers", "پرتحرک‌ها", "Bewegungen", "Hareketliler"],
    "tabtoday": ["Today", "امروز", "Heute", "Bugün"],
    "tabweek": ["This week", "این هفته", "Diese Woche", "Bu hafta"],
    "news": ["News moving prices", "خبرهایی که قیمت را جابه‌جا کردند", "Nachrichten, die Preise bewegen", "Fiyatları etkileyen haberler"],
    "convert": ["Convert", "تبدیل", "Umrechner", "Çevirici"],
    "swap": ["Swap", "جابه‌جا کردن", "Tauschen", "Yer değiştir"],
    "tomanname": ["Toman", "تومان", "Toman", "Toman"],
    "prices": ["Prices", "قیمت‌ها", "Preise", "Fiyatlar"],
    "markets": ["Markets", "بازارها", "Märkte", "Piyasalar"],
    "headu": ["Dollar is up today", "دلار امروز گران‌تر شد", "Der Dollar steigt heute", "Dolar bugün yükselişte"],
    "headd": ["Dollar is down today", "دلار امروز ارزان‌تر شد", "Der Dollar fällt heute", "Dolar bugün düşüşte"],
    "headz": ["Dollar is steady today", "دلار امروز تغییر چندانی نداشت", "Der Dollar ist heute stabil", "Dolar bugün sabit"],
    "brand": ["Gheymat", "قیمت", "Gheymat", "Gheymat"],
    "asof": ["As of {time}", "به‌روزرسانی: {time}", "Stand: {time}", "Güncelleme: {time}"],
    "alerts": ["Alerts", "هشدارها", "Warnungen", "Uyarılar"],
    "newalert": ["New alert", "هشدار جدید", "Neue Warnung", "Yeni uyarı"],
    "savealert": ["Save alert", "ذخیرهٔ هشدار", "Warnung speichern", "Uyarıyı kaydet"],
    "close": ["Close", "بستن", "Schließen", "Kapat"],
    "back": ["Back", "برگشت", "Zurück", "Geri"],
    "amount": ["Amount", "مقدار", "Betrag", "Tutar"],
    "target": ["Target price", "قیمت هدف", "Zielpreis", "Hedef fiyat"],
    "nothing": ["Nothing found", "چیزی پیدا نشد", "Nichts gefunden", "Sonuç yok"],
    "reached": ["Reached", "به هدف رسید", "Erreicht", "Ulaşıldı"],
    "above": ["above {price}", "بالاتر از {price}", "über {price}", "{price} üstü"],
    "below": ["below {price}", "پایین‌تر از {price}", "unter {price}", "{price} altı"],
    "away": ["{pct} away", "{pct} تا هدف", "noch {pct}", "{pct} kaldı"],
    "over": ["{pct} above the price now", "{pct} بالاتر از قیمت فعلی", "{pct} über dem aktuellen Preis", "şu anki fiyatın {pct} üstünde"],
    "under": ["{pct} below the price now", "{pct} پایین‌تر از قیمت فعلی", "{pct} unter dem aktuellen Preis", "şu anki fiyatın {pct} altında"],
    "moved1u": ["{name} is up {pct} today.", "{name} امروز {pct} گران‌تر شده.", "{name}: heute {pct} im Plus.", "{name} bugün {pct} yükseldi."],
    "moved1d": ["{name} is down {pct} today.", "{name} امروز {pct} ارزان‌تر شده.", "{name}: heute {pct} im Minus.", "{name} bugün {pct} düştü."],
    "moved1z": ["{name} is steady today.", "{name} امروز تغییری نکرده.", "{name}: heute unverändert.", "{name} bugün değişmedi."],
    "moved7u": ["{name} is up {pct} in 7 days.", "{name} در ۷ روز گذشته {pct} گران‌تر شده.", "{name}: in 7 Tagen {pct} im Plus.", "{name} 7 günde {pct} yükseldi."],
    "moved7d": ["{name} is down {pct} in 7 days.", "{name} در ۷ روز گذشته {pct} ارزان‌تر شده.", "{name}: in 7 Tagen {pct} im Minus.", "{name} 7 günde {pct} düştü."],
    "moved7z": ["{name} is steady over 7 days.", "{name} در ۷ روز گذشته تغییری نکرده.", "{name}: seit 7 Tagen unverändert.", "{name} 7 günde değişmedi."],
    "moved30u": ["{name} is up {pct} in 30 days.", "{name} در ۳۰ روز گذشته {pct} گران‌تر شده.", "{name}: in 30 Tagen {pct} im Plus.", "{name} 30 günde {pct} yükseldi."],
    "moved30d": ["{name} is down {pct} in 30 days.", "{name} در ۳۰ روز گذشته {pct} ارزان‌تر شده.", "{name}: in 30 Tagen {pct} im Minus.", "{name} 30 günde {pct} düştü."],
    "moved30z": ["{name} is steady over 30 days.", "{name} در ۳۰ روز گذشته تغییری نکرده.", "{name}: seit 30 Tagen unverändert.", "{name} 30 günde değişmedi."],
    "q1": ["How did gold do today?", "طلا امروز گران شد یا ارزان؟", "Wie lief Gold heute?", "Altın bugün nasıldı?"],
    "q2": ["How much is 100 euros?", "۱۰۰ یورو چند تومان است؟", "Wie viel sind 100 Euro?", "100 euro ne kadar?"],
    "q3": ["How has the dollar moved this month?", "دلار این ماه چقدر تغییر کرده؟", "Wie lief der Dollar diesen Monat?", "Dolar bu ay nasıl değişti?"],
    "a1": ["One gram is {price} toman.", "هر گرم الان {price} تومان است.", "Ein Gramm kostet {price} Toman.", "Bir gram {price} toman."],
    "a2": ["{price} toman at the latest rate.", "با قیمت فعلی، {price} تومان می‌شود.", "{price} Toman zum letzten Kurs.", "Son kurla {price} toman."],
    "a3": ["It is now {price} toman.", "الان {price} تومان است.", "Jetzt {price} Toman.", "Şu an {price} toman."]
  };

  var $ = function (q, el) { return (el || document).querySelector(q); };
  var $$ = function (q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); };
  var t = function (k) { return T[k][L]; };
  var say = function (k, values) { return t(k).replace(/\{(\w+)\}/g, function (_, name) { return values[name]; }); };
  var clamp = function (x, a, b) { return Math.max(a, Math.min(b, x)); };
  var mix = function (a, b, k) { return a + (b - a) * k; };
  var ease = function (x, a, b) { var k = clamp((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
  var plain = [0, 2, 3, 6].reduce(function (all, d) { all[d] = new Intl.NumberFormat(locale, { maximumFractionDigits: d }); return all; }, {});
  var share = new Intl.NumberFormat(locale, { style: 'percent', minimumFractionDigits: 1, maximumFractionDigits: 1 });
  var num = function (v, d) { return plain[d || 0].format(v); };
  var pct = function (v) { return share.format(Math.abs(v) / 100); };
  var date = function (o) { return new Intl.DateTimeFormat(fa ? 'fa-IR' : L ? locale : 'en-GB', o); };
  var dayLong = date({ day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  var dayShort = date({ day: 'numeric', month: 'short', timeZone: 'UTC' });
  var month = date({ month: 'short', year: 'numeric', timeZone: 'UTC' });
  var stampFormat = date({ day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  var tehranFormat = date({ day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Tehran' });
  var clock = date({ hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });

  var data = JSON.parse(store.textContent);
  var history = {};
  Object.keys(data.history).forEach(function (c) {
    var values = data.history[c], last = Date.parse(data.last);
    history[c] = values.map(function (v, i) { return [last - (values.length - 1 - i) * DAY, v]; });
  });
  var codes = Object.keys(ROWS).filter(function (c) { return data.rates[c] && history[c] && history[c].length > 1; });
  var listeners = [], resized = [];
  var changed = {};

  function today() { return Math.floor((Date.parse(data.updatedAt) + 126e5) / DAY) * DAY; }
  function price(c) { return data.rates[c]; }
  function toman(c) { return c === 'btc' ? price(c) * price('usd') : price(c); }
  function change(c, days) {
    var since = today() - ((days || 1) - 1) * DAY;
    var past = history[c].filter(function (p) { return p[0] < since; });
    var base = (past.length ? past[past.length - 1] : history[c][0])[1];
    return (price(c) - base) / base * 100;
  }
  function series(c, days) {
    var now = today(), since = now - days * DAY;
    var points = history[c].filter(function (p) { return p[0] >= since && p[0] < now; });
    return (points.length ? points : history[c].slice(-1)).concat([[now, price(c)]]);
  }
  function late(points, days) { return points[0][0] - today() + days * DAY > 3 * DAY; }
  function name(c) { return ROWS[c][3][L]; }
  var SHORT = { usd: 'دلار', eur: 'یورو', aed: 'درهم', gbp: 'پوند', 'try': 'لیر', gram: 'طلای ۱۸', emami: 'امامی', btc: 'بیت‌کوین', eth: 'اتریوم' };
  function code(c) { return fa ? SHORT[c] : ROWS[c][1]; }
  function sub(c) { return !fa ? ROWS[c][1] : c === 'gram' ? 'هر گرم' : c === 'emami' ? 'هر سکه' : ROWS[c][1]; }
  function fav(c) { return c === 'gram' ? [name(c), t('pergram')] : c === 'emami' ? [name(c), t('goldcoin')] : fa || GLYPHS[c] ? [name(c), ROWS[c][1]] : [ROWS[c][1], name(c)]; }
  function suffix(c) { return c === 'toman' ? t('toman') : c === 'gram' ? (fa ? 'گرم' : 'g') : c === 'emami' ? '' : code(c); }
  function amount(c, v) { return (c === 'btc' ? '$' : '') + num(v === undefined ? price(c) : v); }
  function live(c) { return changed[c] ? '<span class="p-flash">' + amount(c) + '</span>' : amount(c); }
  function unit(c) { return c === 'btc' ? '' : t('toman'); }
  function way(v) { var r = Math.round(v * 10); return r < 0 ? 'd' : r > 0 ? 'u' : 'z'; }
  function delta(v) { var k = way(v); return '<i class="p-d ' + k + '"><bdi>' + { d: '▼ ', u: '▲ ', z: '' }[k] + pct(v) + '</bdi></i>'; }
  function flag(f) { return '<img class="p-fl" src="' + encodeURI(data.flags[f]) + '" alt="" width="128" height="128">'; }
  function icon(c) { return ROWS[c][2] ? flag(ROWS[c][2]) : '<span class="p-fl p-tile">' + (GLYPHS[c] || ICONS.gold) + '</span>'; }
  function stamp(format) { return data.example ? t('example') : say('asof', { time: (format || stampFormat).format(new Date(data.updatedAt)) }); }
  function old(at) { return data.example || Date.now() - Date.parse(at) >= 12e5; }
  function fresh(text) { return '<i class="p-live' + (old(data.updatedAt) ? ' p-old' : '') + '" data-at="' + data.updatedAt + '"></i>' + text; }
  function age() { return '<p class="p-age"><span>' + fresh(stamp()) + '</span></p>'; }
  function brief() { return data.example ? t('example') : (Date.now() - Date.parse(data.updatedAt) < DAY ? clock : stampFormat).format(new Date(data.updatedAt)); }
  function step(v) { return Math.pow(10, Math.max(0, Math.floor(Math.log(v) / Math.LN10) - 2)); }
  function near(c, k) { var s = step(price(c)); return Math.round(price(c) * k / s) * s; }
  function moved(c, days) { return say('moved' + days + way(change(c, days)), { name: name(c), pct: '<bdi>' + pct(change(c, days)) + '</bdi>' }); }
  function pressed(el, on) { el.setAttribute('aria-pressed', on ? 'true' : 'false'); }
  function digits(text) {
    var s = text.replace(/[۰-۹٠-٩]/g, function (c) { return c.charCodeAt(0) & 15; }).replace(/٬/g, '').replace(/٫/g, '.');
    s = L > 1 ? s.replace(/\./g, '').replace(/,/g, '.') : s.replace(/,/g, '');
    return Math.min(1e12, Number(s.replace(/[^\d.]/g, '')) || 0);
  }
  function halfTyped(text) { return (L > 1 ? /,\d{0,3}$/ : /[.٫][\d۰-۹]{0,3}$/).test(text); }
  function pasted(e) {
    var box = e.target, text = e.clipboardData ? e.clipboardData.getData('text').trim() : '';
    if (box.type !== 'text' || box.selectionStart > 0 || box.selectionEnd < box.value.length) return;
    if (!(L > 1 ? /^([0۰]?\.[\d۰-۹]+|[\d۰-۹,]+\.([\d۰-۹]{1,2}|[\d۰-۹]{4,}))$/ : /^([0۰]?,[\d۰-۹]+|[\d۰-۹.]+,([\d۰-۹]{1,2}|[\d۰-۹]{4,}))$/).test(text)) return;
    e.preventDefault();
    box.dataset.typed = '';
    box.value = L > 1 ? text.replace(/,/g, '').replace('.', ',') : text.replace(/\./g, '').replace(',', '.');
    box.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function sign(e) {
    var box = e.target, end = box.selectionStart, point = L > 1 ? /,/ : /[.٫]/, typed = box.dataset.typed, mark = L > 1 ? '.' : ',';
    if (box.value.length < 2) typed = box.dataset.typed = '';
    if (e.inputType === 'insertText' && typed === mark && end === box.value.length && /^[1-9۱-۹][\d۰-۹]{0,2}[.٫,][\d۰-۹]{3}$/.test(box.value)) {
      box.value = box.value.replace(point, '');
      box.dataset.typed = 'group' + mark;
      return;
    }
    if (e.inputType !== 'insertText' || !/^[.,٫]$/.test(e.data)) return;
    var head = box.value.slice(0, end - 1), tail = box.value.slice(end), add = ['.', '٫', ',', ','][L];
    if (!tail && typed && typed !== '٫' && point.test(head) && /^[1-9۱-۹][\d۰-۹]{0,2}[.٫,][\d۰-۹]{3}$/.test(head)) {
      head = head.replace(point, '');
      if (e.data === typed) {
        add = '';
        typed = box.dataset.typed = 'group' + e.data;
      }
    }
    if (point.test(head + tail) || typed === 'group' + e.data) add = '';
    if (add) box.dataset.typed = e.data;
    box.value = head + add + tail;
    box.setSelectionRange(head.length + add.length, head.length + add.length);
  }
  function scale(points, w, h, top, bottom) {
    var values = points.map(function (p) { return p[1]; }), lo = Math.min.apply(0, values), hi = Math.max.apply(0, values), n = values.length;
    var xy = values.map(function (v, i) { return [i / (n - 1) * w, hi === lo ? (top + h - bottom) / 2 : h - bottom - (v - lo) / (hi - lo) * (h - top - bottom)]; });
    return { lo: lo, hi: hi, xy: xy, down: values[n - 1] < values[0], first: values[0], last: values[n - 1], line: 'M' + xy.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join('L') };
  }
  function spark(c, days, area) {
    var s = scale(series(c, days), 300, 70, 5, 5);
    var svg = '<svg class="h-spark ' + (s.down ? 'd' : 'u') + '" viewBox="0 0 300 70" preserveAspectRatio="none" aria-hidden="true">' + '<path d="' + s.line + '"/></svg>';
    return area ? '<span class="h-plot"><i class="sand" style="clip-path:polygon(' + s.xy.concat([[300, 70], [0, 70]]).map(function (p) { return (p[0] / 3).toFixed(1) + '% ' + (p[1] / 0.7).toFixed(1) + '%'; }).join(',') + ')"></i>' + svg + '</span>' : svg;
  }
  function worldMap(selected, pair) {
    var groups = {};
    MAP.split('M').slice(1).forEach(function (s) {
      var at = s.split('h')[0].split(' ').map(Number);
      var hit = REGIONS.filter(function (r) { return (pair || codes).indexOf(r[0]) >= 0 && at[0] >= r[1] && at[0] <= r[2] && at[1] >= r[3] && at[1] <= r[4]; })[0];
      var k = hit ? hit[0] : '';
      groups[k] = (groups[k] || '') + 'M' + s;
    });
    return Object.keys(groups).map(function (k) { return '<path class="m-' + (!k ? 'n' : pair ? (k === pair[0] ? 'from' : 'to') : way(change(k))) + (k && k === selected ? ' sel' : '') + '" d="' + groups[k] + '"/>'; }).join('');
  }
  function route(pair) {
    var ends = pair.map(function (c) { return REGIONS.filter(function (r) { return r[0] === c; })[0]; }).filter(Boolean).map(function (r) { return [(r[1] + r[2]) / 2, (r[3] + r[4]) / 2]; });
    if (ends.length < 2) return '';
    return '<path class="p-arc" d="M' + ends[0] + 'Q' + (ends[0][0] + ends[1][0]) / 2 + ' ' + ((ends[0][1] + ends[1][1]) / 2 - Math.abs(ends[0][0] - ends[1][0]) * 0.36) + ' ' + ends[1] + '"/><circle class="p-go-dot" r="2.4"><animateMotion dur="6s" repeatCount="indefinite" path="M' + ends[0] + 'Q' + (ends[0][0] + ends[1][0]) / 2 + ' ' + ((ends[0][1] + ends[1][1]) / 2 - Math.abs(ends[0][0] - ends[1][0]) * 0.36) + ' ' + ends[1] + '"/></circle>';
  }
  var calendar = new Intl.DateTimeFormat('en-US-u-ca-' + (fa ? 'persian' : 'gregory') + '-nu-latn', { year: 'numeric', month: 'numeric', day: 'numeric', timeZone: 'UTC' });
  function parts(at) { return calendar.formatToParts(at).reduce(function (all, p) { all[p.type] = parseInt(p.value, 10); return all; }, {}); }
  function begins(yearly) {
    var at = today(), p = parts(at);
    while (p.day !== 1 || yearly && p.month !== 1) { at -= p.day === 1 ? DAY : (p.day - 1) * DAY; p = parts(at); }
    return at;
  }
  function since(c, start) {
    var past = history[c].filter(function (p) { return p[0] < start; }), base = past.length ? past[past.length - 1] : history[c][0];
    return base[0] - start > 2 * DAY ? null : (price(c) - base[1]) / base[1] * 100;
  }
  function weekly(start) {
    var points = history.usd.filter(function (p) { return p[0] >= start && p[0] < today(); }).concat([[today(), price('usd')]]), out = [];
    for (var i = 6; i < points.length; i += 7) out.push(points[i][1]);
    if (points.length % 7) out.push(price('usd'));
    var lo = Math.min.apply(0, out), hi = Math.max.apply(0, out);
    return out.map(function (v) { return hi > lo ? (v - lo) / (hi - lo) : 0.5; });
  }
  function dollars(c, days) {
    var usd = {};
    if (c === 'btc') return series(c, days);
    series('usd', days).forEach(function (p) { usd[p[0]] = p[1]; });
    return series(c, days).filter(function (p) { return usd[p[0]]; }).map(function (p) { return [p[0], p[1] / usd[p[0]]]; });
  }
  function cash(v) { return '$' + num(v, v >= 1000 ? 0 : 2); }
  function turn(v) { return '<bdi><i class="p-tri">' + { d: '▼ ', u: '▲ ', z: '' }[way(v)] + '</i>' + pct(v) + '</bdi>'; }
  function noise(i) { var x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); }
  function dots(kind) {
    var out = [], i, j, a, put = function (x, y, o) { out.push('<path opacity="' + (o || 1).toFixed(2) + '" d="M' + x.toFixed(1) + ' ' + y.toFixed(1) + 'h0"/>'); };
    if (kind === 'ring') for (i = 0; i < 26; i++) { a = i / 26 * 6.283; put(35 + 26 * Math.cos(a), 35 + 26 * Math.sin(a), 0.75); if (i % 2) put(35 + 19 * Math.cos(a), 35 + 19 * Math.sin(a), 0.4); }
    if (kind === 'rise') for (i = 0; i < 8; i++) for (j = 0; j < 6; j++) put(4 + i * 9, 60 - j * 9, j <= [0, 1, 0, 2, 2, 3, 4, 5][i] ? 1 : 0.28);
    if (kind === 'weigh') for (i = 0; i < 4; i++) for (j = 0; j <= i; j++) { put(52 - i * 4.2 + j * 8.4, 20 + i * 8); put(18 - i * 4.2 + j * 8.4, 52 - i * 8, 0.45); }
    if (kind === 'week') for (i = 0; i < 7; i++) for (j = 0; j < 5; j++) put(5 + i * 10, 14 + j * 10, 1 - i * 0.11);
    if (kind === 'page') for (i = 0; i < 6; i++) for (j = 0; j < 6; j++) put(12 + i * 9, 10 + j * 9 + i * 1.3, i > 3 && j === 5 ? 0.25 : 0.85);
    if (kind === 'days') for (i = 0; i < 6; i++) for (j = 0; j < 4; j++) put(8 + i * 11, 16 + j * 12, i === 3 && j === 1 ? 1 : 0.4);
    if (kind === 'gather') for (i = -5; i <= 5; i++) for (j = -5; j <= 5; j++) if (Math.abs(i) + Math.abs(j) < 4 || !i || !j) put(35 + i * 6, 35 + j * 6, 1 - (Math.abs(i) + Math.abs(j)) * 0.08);
    if (kind === 'pair') for (i = 0; i < 7; i++) { a = Math.sin(i / 6 * 3.14) * 4; put(4 + i * 10, 22 - a); put(4 + i * 10, 30 - a, 0.8); put(4 + i * 10, 46 + a, 0.5); }
    return '<svg class="p-dots" viewBox="0 0 70 70" aria-hidden="true">' + out.join('') + '</svg>';
  }
  function stipple(g, w, h, colour, density) {
    var state = 99, x, y;
    g.fillStyle = colour;
    for (y = 0; y < h; y += 0.8) for (x = 0; x < w; x += 0.8) {
      state = (Math.imul(state, 1103515245) + 12345) & 0x7fffffff;
      if ((state >> 8) % 4096 / 4096 < density(x, y)) g.fillRect(x, y, 0.8, 0.8);
    }
  }
  var grainTile;
  function grains(g) {
    if (!grainTile) {
      grainTile = document.createElement('canvas');
      grainTile.width = grainTile.height = 256;
      stipple(grainTile.getContext('2d'), 256, 256, 'rgb(224,255,244)', function () { return 0.62; });
    }
    return g.createPattern(grainTile, 'repeat');
  }
  function under(xy, x) {
    for (var i = 1; i < xy.length; i++) if (x <= xy[i][0]) return mix(xy[i - 1][1], xy[i][1], (x - xy[i - 1][0]) / (xy[i][0] - xy[i - 1][0] || 1));
    return Infinity;
  }
  function pen(g, xy, colour, width) {
    g.beginPath();
    xy.forEach(function (p) { g.lineTo(p[0], p[1]); });
    g.lineCap = g.lineJoin = 'round';
    g.lineWidth = width;
    g.strokeStyle = colour;
    g.stroke();
  }
  function disk(g, x, y, r, colour) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = colour; g.fill(); }
  function shape(g, colour, xy) { g.beginPath(); xy.forEach(function (p) { g.lineTo(p[0], p[1]); }); g.closePath(); g.fillStyle = colour; g.fill(); }
  function fitted(points, width, top, bottom) {
    return scale(points, width, bottom, top, 0).xy;
  }
  var SCENES = {
    sand: function (g, w, h, xy) { stipple(g, w, h, 'rgb(224,255,244)', function (x, y) { return y < under(xy, x) ? 0 : 0.62 * Math.pow(1 - y / h, 0.9); }); },
    route: function (g, w, h, d) {
      if (fa) { g.translate(w, 0); g.scale(-1, 1); }
      var xy = fitted(d.points, w * 0.62, h - (d.up ? 68 : 82), h - (d.up ? 38 : 68)), now = xy[xy.length - 1], to = [w * 0.9, d.up ? 46 : Math.min(h - 40, now[1] + 30)], k, floor = g.createLinearGradient(0, h - 58, 0, h - 32);
      stipple(g, now[0], h, 'rgb(255,236,220)', function (x, y) { var top = under(xy, x); return y < top ? 0 : 0.78 * Math.pow(1 - clamp((y - top) / 76, 0, 1), 1.4) * (0.35 + x / w); });
      floor.addColorStop(0, 'rgba(112,26,16,0)');
      floor.addColorStop(1, 'rgba(112,26,16,.95)');
      g.fillStyle = floor;
      g.fillRect(0, h - 58, w, 58);
      pen(g, xy, '#fff', 3);
      for (k = 0.13; k < 0.9; k += 0.095) disk(g, mix(now[0], to[0], k), mix(now[1], to[1], Math.pow(k, 1.3)), 1.7, 'rgba(255,255,255,.8)');
      disk(g, now[0], now[1], 11, 'rgba(255,255,255,.25)');
      disk(g, now[0], now[1], 7, '#fff');
      disk(g, now[0], now[1], 3, '#c2412d');
      g.beginPath();
      g.arc(to[0], to[1], 9, 0, 7);
      g.lineWidth = 2.5;
      g.stroke();
      disk(g, to[0], to[1], 3.2, '#fff');
    },
    week: function (g, w, h, d) {
      var ink = d.c === 'btc' ? '58,28,0' : '232,236,255', xy = d.xy;
      stipple(g, w - 26, h, 'rgb(' + ink + ')', function (x, y) { var top = under(xy, x); return y < top ? 0 : 0.7 * Math.pow(1 - clamp((y - top) / 70, 0, 1), 1.3); });
      g.setLineDash([3, 4]);
      pen(g, [[0, xy[0][1]], [w, xy[0][1]]], 'rgba(' + ink + ',.5)', 1.2);
      g.setLineDash([]);
      pen(g, xy, 'rgb(' + ink + ')', 2.6);
    },
    carpet: function (g, w, h, band) {
      var K = w / 60, R = 5.9, top = h - 15 * R, Q = { r: '#9c2033', n: '#20245f', c: '#f7e4bf', g: '#e9a53a', t: '#2b948a' }, i, j;
      for (i = 0; i < 60; i++) for (j = 0; j < 15; j++) {
        var e = Math.min(i, 59 - i, j, 14 - j), dy = Math.abs(j - 7), m = 1.1 + band[Math.min(band.length - 1, Math.floor(clamp(i - 4, 0, 51) * band.length / 52))] * 4.7 - dy;
        g.globalAlpha = 0.84 + 0.16 * noise(i * 3.3 + j * 9.1);
        g.fillStyle = Q[e === 1 ? ((i + j) % 4 < 2 ? 'g' : 'c') : e < 3 ? 'n' : m > 0 ? (m < 1 ? 'c' : m < 2 || (i + dy) % 5 === 0 ? 'g' : 't') : (i + dy * 2) % 7 === 0 ? 'g' : 'r'];
        g.fillRect(i * K + 0.35, top + j * R + 0.35, K - 0.7, R - 0.7);
        g.globalAlpha = 0.25;
        g.fillStyle = '#fff';
        g.fillRect(i * K + 1, top + j * R + 0.8, 1, R - 1.6);
      }
    },
    scale: function (g, w, h, still, at) {
      var tilt = Math.sin(at * 0.9) * 0.025, ends = still.map(function (e) { var y = e[1] - 44; return [e[0] * Math.cos(tilt) - y * Math.sin(tilt), 44 + e[0] * Math.sin(tilt) + y * Math.cos(tilt)]; });
      var brass = function (x) { var b = g.createLinearGradient(x - 20, 0, x + 20, 0); b.addColorStop(0, '#ffe3a0'); b.addColorStop(1, '#b8741a'); return b; };
      g.translate(fa ? 96 : w - 96, 0);
      g.scale(0.66, 0.66);
      pen(g, [[0, 44], [0, 218]], brass(0), 7);
      g.beginPath();
      g.ellipse(0, 220, 40, 8, 0, 0, 7);
      g.fillStyle = brass(0);
      g.fill();
      pen(g, ends, brass(0), 6);
      ends.forEach(function (e, i) {
        var pan = e[1] + 104;
        [-38, 0, 38].forEach(function (d) { pen(g, [e, [e[0] + d, pan]], 'rgba(255,230,170,.85)', 1.8); });
        if (!i) [[-17, -3], [17, -3], [0, -21]].forEach(function (b) {
          var x = e[0] + b[0], y = pan + b[1], gold = g.createLinearGradient(0, y - 17, 0, y);
          ['#ffe9ae', '#f2b33d', '#a8640c'].forEach(function (c, k) { gold.addColorStop(k / 2, c); });
          shape(g, gold, [[x - 11.9, y - 17], [x + 11.9, y - 17], [x + 16.5, y], [x - 16.5, y]]);
        });
        g.beginPath();
        g.moveTo(e[0] - 44, pan);
        g.quadraticCurveTo(e[0], pan + 32, e[0] + 44, pan);
        g.fillStyle = brass(e[0]);
        g.fill();
      });
      disk(g, 0, 44, 8, '#ffeab0');
    },
    city: function (g, w, h, d, at) {
      if (fa) { g.translate(w, 0); g.scale(-1, 1); }
      var b = h - 34, night = '#3a1147', mosque = w - 90, tower = w - 24, hills = [[0, b]], x, i, k, sea = g.createLinearGradient(0, b, 0, h);
      var box = function (x, y, wide, tall) { g.fillRect(x, y, wide, tall); };
      for (x = 0; x <= w; x += 4) hills.push([x, b - 5 - 5 * Math.sin(x / 47 + 1) - 3 * Math.sin(x / 17)]);
      shape(g, night, hills.concat([[w, b]]));
      for (x = 6; x < w - 150; x += 11) { k = 10 + 9 * noise(x); box(x, b - k, 10, k); }
      [[-40, 35], [40, 35], [-29, 29], [29, 29]].forEach(function (m) {
        var at = mosque + m[0], tall = m[1];
        box(at - 1.7, b - tall, 3.4, tall);
        box(at - 3.2, b - tall * 0.62, 6.4, 2);
        box(at - 3, b - tall * 0.82, 6, 1.8);
        shape(g, night, [[at - 1.9, b - tall], [at, b - tall - 11], [at + 1.9, b - tall]]);
      });
      box(mosque - 26, b - 14, 52, 14);
      box(mosque - 15, b - 16, 30, 5);
      [[0, 15, 15], [-19, 12, 7], [19, 12, 7]].forEach(function (d) { g.beginPath(); g.arc(mosque + d[0], b - d[1], d[2], Math.PI, 0); g.fill(); box(mosque + d[0] - 0.8, b - d[1] - d[2] - 6, 1.6, 7); });
      box(tower - 8, b - 34, 16, 34);
      box(tower - 10, b - 37, 20, 4);
      box(tower - 7, b - 43, 14, 7);
      shape(g, night, [[tower - 9, b - 43], [tower, b - 62], [tower + 9, b - 43]]);
      for (i = 0; i < 34; i++) disk(g, 6 + noise(i + 5) * (w - 12), b - 3 - noise(i + 60) * 9, 0.9, 'rgba(255,214,130,' + (0.65 + 0.3 * Math.sin(at * (0.5 + noise(i) * 1.4) + i) * Math.min(at, 1)) + ')');
      sea.addColorStop(0, '#a63f73');
      sea.addColorStop(1, '#3d1250');
      g.fillStyle = sea;
      box(0, b, w, 34);
      for (i = 0; i < 26; i++) { g.fillStyle = 'rgba(255,206,160,' + (0.12 + 0.22 * noise(i + 80)) + ')'; box(noise(i + 31) * w - 10 + 4 * Math.sin(at * 0.8 + i), b + 4 + noise(i + 9) * 28, 8 + 20 * noise(i + 2), 1.2); }
      x = w * 0.19;
      shape(g, '#fff3df', [[x - 17, b + 15], [x + 19, b + 15], [x + 14, b + 21], [x - 13, b + 21]]);
      box(x - 11, b + 10, 21, 4);
      g.fillStyle = '#d9562f';
      box(x - 2, b + 4, 4, 6);
    }
  };
  var MOVES = { scale: 1, city: 1 }, movers = [];
  function seen(c, box) { var a = c.getBoundingClientRect(), b = box.getBoundingClientRect(); return a.width && a.bottom > Math.max(b.top, 0) && a.top < Math.min(b.bottom, window.innerHeight); }
  function emit(source) { listeners.forEach(function (f) { f(source); }); }

  var alerts = [['usd', 1.018, true], ['gram', 1.014, true], ['emami', 1.015, true], ['eur', 0.984, false]].filter(function (a) { return codes.indexOf(a[0]) >= 0; }).map(function (a) {
    return { c: a[0], x: near(a[0], a[1]), on: a[2], up: a[1] > 1 };
  });
  function rule(a) { return say(a.up ? 'above' : 'below', { price: num(a.x) }); }
  function distance(a) {
    var d = (a.x - price(a.c)) / price(a.c) * 100;
    return (a.up ? d <= 0 : d >= 0) ? '<span class="p-hit">' + t('reached') + '</span>' : amount(a.c) + ' · ' + say('away', { pct: '<bdi>' + pct(d) + '</bdi>' });
  }
  function addAlert(c, x) { alerts.push({ c: c, x: x, on: true, up: x > price(c) }); }

  function phone(el) {
    var start = TABS[TABS.indexOf(el.getAttribute('data-start'))];
    var S = { view: start, code: 'usd', period: '1Y', find: '', range: 1, from: 'usd', to: 'usd', amount: 2000, add: false, pick: 'usd', target: null };
    var caption = $('figcaption', el.parentNode);
    var points = [], plot = null, scrolled = false, art = [], drawn = '';

    function disc(c) { return ROWS[c][2] ? icon(c) : '<span class="p-fl p-tile p-coin-' + c + '">' + (GLYPHS[c] || ICONS.ingots) + '</span>'; }
    function row(c, words) {
      words = words || [name(c), c === 'gram' || c === 'emami' ? fav(c)[1] : ROWS[c][1]];
      return '<button type="button" class="p-row" data-open="' + c + '">' + disc(c) + '<span class="p-nm"><b>' + words[0] + '</b><span>' + words[1] + '</span></span><span class="p-pr"><b>' + live(c) + '</b>' + delta(change(c)) + '</span></button>';
    }
    function top(middle, end) { return '<div class="p-top"><span class="p-round p-me" aria-hidden="true">' + ICONS.user + '</span>' + middle + (end || '') + '</div>'; }
    function ask() { return '<a class="p-round p-ask" href="' + PRO + '">' + ICONS.ask + '<span class="sr">' + t('ask') + '</span></a>'; }
    function heading(k) { return '<b class="p-title">' + t(k) + '</b>'; }
    function cells(list, days) { return '<div class="p-mv">' + list.map(function (c) { return '<button type="button" data-open="' + c + '">' + disc(c) + '<b>' + (c === 'gram' ? CATS[1][1][L] : ROWS[c][1]) + '</b>' + delta(change(c, days)) + '</button>'; }).join('') + '</div>'; }
    function segment(key, options) { return '<div class="p-seg">' + options.map(function (o) { return '<button type="button" data-' + key + '="' + o[0] + '" aria-pressed="' + (S[key] === o[0]) + '">' + t(o[1]) + '</button>'; }).join('') + '</div>'; }
    function scene(k, d) { art.push(d); return '<canvas class="p-art" data-scene="' + k + '" data-n="' + (art.length - 1) + '" aria-hidden="true"></canvas>'; }
    function paint(at) {
      $$('.p-art', el).forEach(function (c) {
        if (at !== undefined && (!MOVES[c.dataset.scene] || !seen(c, el))) return;
        var unitWide = el.clientWidth / 440, r = Math.min(3, (window.devicePixelRatio || 1) * 1.6), g = c.getContext('2d'), w = c.clientWidth, h = c.clientHeight, d = art[c.dataset.n];
        if (!w) return;
        c.width = w * r;
        c.height = h * r;
        g.scale(unitWide * r, unitWide * r);
        SCENES[c.dataset.scene](g, w / unitWide, h / unitWide, typeof d === 'function' ? d() : d, at === undefined ? 0 : at);
      });
    }
    movers.push(paint);
    function tiles(list) { return '<div class="p-tools">' + list.map(function (k) { var x = TILES[k], tag = x[2] ? 'button' : 'a'; return '<' + tag + ' class="paint paint-' + x[0] + '" ' + (x[2] ? 'type="button" data-v="' + x[2] + '"' : 'href="' + PRO + '"') + '>' + ICONS[x[3] || k] + dots(x[1]) + '<span>' + t(k) + '</span></' + tag + '>'; }).join('') + '</div>'; }
    function boxes(list) { return '<span class="p-boxes">' + list.map(function (x) { return '<span>' + x[0] + '<b>' + x[1] + '</b></span>'; }).join('') + '</span>'; }
    function strip(list) {
      var s = scale(list, 402, 82, 6, 6), end = s.xy[s.xy.length - 1];
      return '<svg class="p-strip" viewBox="0 0 408 82" aria-hidden="true"><path class="p-lim" d="M0 1H408M0 81H408"/><path d="' + s.line + '"/><circle cx="' + end[0] + '" cy="' + end[1] + '" r="5"/></svg>';
    }
    function coins() {
      return ['btc', 'eth'].filter(function (c) { return codes.indexOf(c) >= 0; }).map(function (c) {
        var p = dollars(c, 7), last = p[p.length - 1][1], v = (last / p[0][1] - 1) * 100, xy = p.length > 1 ? fitted(p, 172, fa ? 130 : 114, 156) : null;
        return '<button type="button" class="p-pic paint p-paint-' + c + '" data-open="' + c + '">' + (xy ? scene('week', { c: c, xy: xy }) + '<i class="p-mark" style="top:calc(' + xy[xy.length - 1][1].toFixed(1) + ' * var(--u))">' + GLYPHS[c] + '</i>' : '') + '<span>' + name(c) + '</span><b><bdi>' + cash(last) + '</bdi></b><small>' + turn(v) + ' ' + t('w1') + '</small></button>';
      }).join('');
    }
    function nearest() {
      return alerts.filter(function (a) { return a.on && (a.up ? a.x > price(a.c) : a.x < price(a.c)); }).sort(function (a, b) { return Math.abs(a.x / price(a.c) - 1) - Math.abs(b.x / price(b.c) - 1); })[0];
    }
    function alertCard() {
      var a = nearest();
      return a ? '<button type="button" class="p-pic p-long paint p-paint-coral" data-v="alerts">' + scene('route', { points: series(a.c, 30), up: a.up }) + '<span>' + say('alertfor', { name: fa ? code(a.c) : name(a.c) }) + '</span><b>' + say('togo', { price: '<bdi>' + amount(a.c, Math.abs(a.x - price(a.c))) + '</bdi>' }) + '</b><small class="p-lead">' + t('now') + ' <bdi>' + amount(a.c) + '</bdi></small><small class="p-tail">' + t('goal') + ' <bdi>' + amount(a.c, a.x) + '</bdi></small></button>' : '';
    }
    function carpet() {
      var start = codes.indexOf('usd') < 0 ? today() : begins(true), v = today() - start < 7 * DAY ? null : since('usd', start);
      return v === null ? '' : '<button type="button" class="p-pic p-long p-rug paint paint-still p-paint-carpet" data-open="usd">' + scene('carpet', weekly(start)) + '<span>' + say('dollarin', { year: new Intl.NumberFormat(locale, { useGrouping: false }).format(parts(today()).year) }) + '</span><b>' + turn(v) + '</b></button>';
    }
    function balance() {
      var ok = codes.indexOf('usd') >= 0 && codes.indexOf('gram') >= 0, start = ok && begins(), usd = ok ? since('usd', start) : null, gold = ok ? since('gram', start) : null;
      if (usd === null || gold === null) return '';
      var a = 0.15 * Math.sign(Math.round(usd * 10) - Math.round(gold * 10)), ends = [-1, 1].map(function (s) { return [s * 84 * Math.cos(a), 44 + s * 84 * Math.sin(a)]; }), both = [[t('dollar'), usd], [CATS[1][1][L], gold]];
      if (gold > usd) both.reverse();
      return '<div class="p-pic p-long paint p-paint-rose">' + scene('scale', ends) + '<i class="p-pan" style="' + (fa ? 'left:calc(' + (96 + ends[1][0] * 0.66) : 'right:calc(' + (96 - ends[1][0] * 0.66)) + ' * var(--u));top:calc(' + (ends[1][1] + 80) * 0.66 + ' * var(--u))">' + flag('us') + '</i><span>' + t('month') + '</span><b>' + both[0][0] + ' ' + turn(both[0][1]) + '</b><small class="p-lead">' + both[1][0] + ' ' + turn(both[1][1]) + '</small></div>';
    }
    function links(list, href, end) { return list.map(function (k) { return '<a class="p-row p-money" href="' + href + '"><span>' + t(k) + '</span>' + end + '</a>'; }).join(''); }
    function title(text) { return '<p>' + text + ICONS.next + '</p>'; }
    function pro() { return '<i class="p-tag">' + t('pro') + '</i>'; }
    function lists() {
      var q = S.find.toLocaleLowerCase(locale);
      return CATS.map(function (cat) {
        var found = codes.filter(function (c) { return ROWS[c][0] === cat[0] && (!q || (ROWS[c][1] + ' ' + ROWS[c][3].join(' ')).toLocaleLowerCase(locale).indexOf(q) >= 0); });
        return (cat[0] === 'crypto' && !q ? '<div class="p-card p-list">' + links(['cars'], BASE + '/features', ICONS.next) + '</div><div class="p-card p-list">' + title(t('worldprices')) + links(['metals', 'energy'], BASE + '/features', ICONS.next) + '</div><div class="p-half">' + coins() + '</div>' : '') + (found.length ? '<div class="p-card p-list">' + title(cat[1][L]) + found.map(function (c) { return row(c); }).join('') + '</div>' : '');
      }).join('') || '<p class="p-age">' + t('nothing') + '</p>';
    }

    var views = {
      prices: function () {
        var c = S.code, size = amount(c).length > 9 ? 44 : amount(c).length > 7 ? 52 : 59;
        return top('<span class="p-grow"></span>', '<button type="button" class="p-round" data-v="alerts" aria-label="' + t('alerts') + '">' + ICONS.bell + '</button>' + ask()) + '<div class="p-hero paint paint-teal paint-still"><button type="button" class="p-cur" data-next="1" aria-label="' + name(c) + ', ' + t('switch') + '">' + disc(c) + '<span>' + name(c) + '</span>' + ICONS.drop + '</button><div class="p-px"><b style="font-size:calc(' + size + ' * var(--u))">' + live(c) + '</b>' + (unit(c) ? '<span>' + unit(c) + '</span>' : '') + '</div><div class="p-line"><span class="p-chip"></span>' + (data.example ? '<span class="p-now">' + t('example') + '</span>' : '') + '</div>'
          + '<div class="p-chart" dir="ltr" tabindex="0" role="img" aria-label="' + name(c) + '"><div class="p-ink">' + scene('sand', function () { return plot.xy; }) + '<svg viewBox="0 0 408 140" aria-hidden="true"><path class="p-ln"/></svg></div><svg viewBox="0 0 408 140" aria-hidden="true"><path class="p-cl" hidden/><circle class="p-ring" r="4"/><circle class="p-halo" r="4.5"/><circle class="p-dot" r="4.5"/></svg><span class="p-ext" dir="auto"></span><div class="p-tip" hidden></div></div><div class="p-days" dir="ltr"><span></span><span></span><span></span></div>'
          + '<div class="p-per">' + Object.keys(PERIODS).map(function (k) { return '<button type="button" data-p="' + k + '" aria-pressed="' + (k === S.period) + '">' + t(k) + '</button>'; }).join('') + '</div></div><button type="button" class="p-brief paint paint-gold" data-v="insights">' + dots('gather') + '<b>' + t('head' + way(change('usd'))) + '</b><span>' + t('brief') + '</span></button><div class="p-card p-list p-fav"><p>' + t('fav') + '<span>' + t('edit') + '</span></p>' + ['usd', 'eur', 'aed', 'gram'].filter(function (x) { return x !== c && codes.indexOf(x) >= 0; }).slice(0, 3).map(function (x) { return row(x); }).join('') + '<button type="button" class="p-row" data-v="markets"><span class="p-fl p-tile p-add">' + ICONS.plus + '</span><span class="p-nm"><b>' + t('addfav') + '</b></span></button><button type="button" class="p-all" data-v="markets">' + t('seeall') + ICONS.next + '</button></div>' + alertCard() + tiles(['setalert', 'invest']);
      },
      markets: function () {
        var money = codes.filter(function (c) { return ROWS[c][0] === 'currencies'; }), up = money.filter(function (c) { return way(change(c)) === 'u'; }).length, down = money.filter(function (c) { return way(change(c)) === 'd'; }).length;
        var best = money.reduce(function (a, c) { return Math.abs(change(c)) > Math.abs(change(a)) ? c : a; });
        return top('<label class="p-search">' + ICONS.find + '<span class="sr">' + t('search') + '</span><input type="search" autocomplete="off" placeholder="' + t('searchbar') + '"></label>', ask())
          + '<svg class="p-map" viewBox="0 0 330 144" aria-hidden="true">' + worldMap() + '</svg><a class="p-sum paint paint-violet" href="' + PRO + '">' + dots('pair') + '<b><span><i class="p-tri">▲ </i>' + num(up) + ' ' + t('up') + '</span><span><i class="p-tri">▼ </i>' + num(down) + ' ' + t('down') + '</span></b><span>' + t('mover') + ' ' + code(best) + ' ' + turn(change(best)) + ' · ' + brief() + '</span></a><div class="p-lists">' + lists() + '</div><div class="p-kit paint p-paint-cyan"><p>' + t('tools') + '</p>' + ['gap', 'coin', 'bank', 'near'].map(function (k) { return '<a href="' + PRO + '">' + ICONS[k] + '<b>' + t(k) + '</b></a>'; }).join('') + '</div>';
      },
      insights: function () {
        var has = function (c) { return codes.indexOf(c) >= 0; }, three = [['usd', t('dollar')], ['eur', name('eur')], ['gram', CATS[1][1][L]]].filter(function (x) { return has(x[0]); });
        return '<i class="p-scenic p-peaks"></i>' + top(heading('insights'), ask()) + '<div class="p-say"><b>' + t('head' + way(change('usd'))) + '</b><span>' + stamp() + '</span></div><button type="button" class="p-panel paint paint-gold" data-open="usd">' + strip(series('usd', 30)) + boxes(three.map(function (x) { return [x[1], turn(change(x[0]))]; })) + '<span class="p-foot">' + ICONS.recap + t('brief') + '</span></button>' + tiles(['verdict', 'recap'])
          + '<div class="p-card p-movers">' + title(t('movers')) + segment('range', [[1, 'tabtoday'], [7, 'tabweek']]) + cells(['usd', 'eur', 'gbp', 'aed', 'gram', 'btc', 'eth', 'try'].filter(has), S.range) + '</div>' + carpet()
          + '<div class="p-card p-list"><p>' + t('news') + pro() + '</p><a class="p-all" href="' + PRO + '">' + t('seeall') + ICONS.next + '</a></div>';
      },
      invest: function () {
        var has = function (c) { return codes.indexOf(c) >= 0; }, week = has('btc') ? series('btc', 7) : [], values = week.map(function (p) { return p[1]; });
        return '<i class="p-scenic p-dunes"></i>' + top(heading('invest'), ask()) + '<div class="p-say"><b>' + t('noidea') + '</b><span>' + t('risk') + '</span></div>'
          + (has('btc') ? '<button type="button" class="p-panel paint paint-indigo" data-open="btc">' + strip(week) + boxes([[t('low'), cash(Math.min.apply(0, values))], [t('now'), cash(price('btc'))], [t('high'), cash(Math.max.apply(0, values))]]) + '<span class="p-foot">' + t('coinweek') + (data.example ? ' · ' + t('example') : '') + '</span></button>' : '') + tiles(['learn', 'dates']) + balance()
          + '<div class="p-card p-list"><p>' + t('markets') + '</p>' + (has('eth') ? '<button type="button" class="p-row" data-open="eth">' + disc('eth') + '<span class="p-nm"><b>' + name('eth') + '</b></span>' + spark('eth', 30) + delta(change('eth')) + '</button>' : '') + links(['metals', 'energy', 'forex'], PRO, pro()) + '</div>';
      },
      convert: function () {
        var from = S.from, to = from === 'toman' ? S.to : 'toman';
        var side = function (c) { return '<span class="p-side">' + (c === 'toman' ? flag('ir') : disc(c)) + '<span>' + (c === 'toman' ? t('tomanname') : fa || ROWS[c][0] !== 'currencies' ? name(c) : code(c)) + '</span></span>'; };
        var pair = S.from === 'toman' ? S.to : S.from;
        return top(heading('convert'), ask()) + '<svg class="p-map" viewBox="0 0 330 144" aria-hidden="true">' + worldMap('', [from, to]) + route([from, to]) + '</svg><div class="p-conv"><label class="p-card p-amt">' + side(from) + '<input type="text" inputmode="decimal" autocomplete="off" dir="ltr" aria-label="' + t('amount') + '" value="' + num(S.amount, 6) + '"></label><button type="button" class="p-swap" data-swap="1" aria-label="' + t('swap') + '">' + ICONS.swap + '</button><div class="p-amt paint paint-teal paint-still">' + side(to) + '<output dir="ltr"></output></div></div><p class="p-age"><bdi>' + num(1) + ' ' + code(pair) + ' = ' + num(toman(pair)) + '</bdi><span>' + fresh(brief()) + '</span></p>'
          + '<div class="p-quick" dir="ltr">' + (from === 'toman' ? [1e6, 5e6, 1e7, 5e7, 1e8] : AMOUNTS[ROWS[from][0]]).map(function (v) { return '<button type="button" data-amount="' + v + '" aria-pressed="' + (S.amount === v) + '">' + num(v, 2) + '</button>'; }).join('') + '</div><div class="p-card p-outs">' + ['usd', 'eur', 'aed', 'gram', 'gbp', 'try'].filter(function (c) { return c !== from && c !== to && codes.indexOf(c) >= 0; }).slice(0, 5).map(function (c) { return '<button type="button" class="p-row" data-from="' + c + '">' + disc(c) + '<span class="p-nm"><b>' + name(c) + '</b>' + (c === 'gram' ? '<span>' + t('pergram') + '</span>' : '') + '</span><span class="p-pr"><b><span data-out="' + c + '"></span> <small>' + suffix(c) + '</small></b></span></button>'; }).join('') + '</div>' + (codes.indexOf('try') >= 0 ? '<button type="button" class="p-pic p-long paint p-paint-dusk" data-trip="5000">' + scene('city') + '<span>' + say('trip', { n: num(5000) }) + '</span><b>' + num(5000 * price('try')) + ' <small>' + t('toman') + '</small></b></button>' : '');
      },
      alerts: function () {
        var sheet = '';
        if (S.add) {
          if (S.target === null) S.target = near(S.pick, 1.02);
          sheet = '<div class="p-dim"><div class="p-sheet"><div class="p-head"><b>' + t('newalert') + '</b><button type="button" class="p-round" data-cancel="1" aria-label="' + t('close') + '">' + ICONS.close + '</button></div><div class="p-filter">' + ['usd', 'eur', 'aed', 'gram'].filter(function (c) { return codes.indexOf(c) >= 0; }).map(function (c) { return '<button type="button" data-pick="' + c + '" aria-pressed="' + (c === S.pick) + '">' + code(c) + '</button>'; }).join('') + '</div><div class="p-new"><p>' + name(S.pick) + '</p><b>' + num(S.target) + '</b><p class="p-far">' + distance({ c: S.pick, x: S.target, up: S.target > price(S.pick) }) + '</p><input type="range" min="' + near(S.pick, 0.9) + '" max="' + near(S.pick, 1.1) + '" step="' + step(price(S.pick)) + '" value="' + S.target + '" aria-label="' + t('target') + '"></div><button type="button" class="p-go" data-save="1">' + t('savealert') + '</button></div></div>';
        }
        var on = alerts.filter(function (a) { return a.on; }).length;
        return '<div class="p-top"><button type="button" class="p-round p-back" data-v="prices" aria-label="' + t('back') + '">' + ICONS.back + '</button></div><div class="p-count"><b>' + num(on) + '</b><span>' + t(on === 1 ? 'active1' : 'active') + '</span></div><button type="button" class="p-go" data-add="1">' + ICONS.plus + t('newalert') + '</button><div class="p-card p-list"><p>' + t('youralerts') + '</p>' + alerts.slice(-6).map(function (a) {
          return '<button type="button" class="p-row p-al" data-flip="' + alerts.indexOf(a) + '" aria-pressed="' + a.on + '">' + disc(a.c) + '<span class="p-nm"><b>' + say(a.up ? 'titleabove' : 'titlebelow', { name: fa ? code(a.c) : name(a.c), price: num(a.x) }) + '</b><span>' + (a.on ? distance(a) : t('paused')) + '</span></span><span class="p-sw"></span></button>';
        }).join('') + '</div>' + age() + sheet;
      }
    };

    function dotAt(i) { $$('.p-dot, .p-halo', el).forEach(function (e) { e.setAttribute('cx', clamp(plot.xy[i][0], 6, 402)); e.setAttribute('cy', plot.xy[i][1]); }); }
    function chart() {
      points = series(S.code, PERIODS[S.period]);
      plot = scale(points, 408, 140, 24, 24);
      var diff = plot.last - plot.first, short = late(points, PERIODS[S.period]), f = S.period === '1Y' && !short ? month : dayShort, n = points.length;
      $('.p-ln', el).setAttribute('d', plot.line);
      $('.p-chip', el).innerHTML = '<bdi>' + (diff < 0 ? '▼ ' : '▲ ') + pct(diff / plot.first * 100) + '</bdi> · <bdi dir="ltr">' + (diff < 0 ? '−' : '+') + amount(S.code, Math.abs(diff)) + '</bdi> ' + (short ? say('since', { date: dayShort.format(points[0][0]) }) : t(SPANS[S.period]));
      $$('.p-days span', el).forEach(function (e, i) { e.textContent = i === 2 ? t('now') : f.format(points[Math.round(i / 2 * (n - 1))][0]); });
      var top = plot.xy[points.map(function (p) { return p[1]; }).lastIndexOf(plot.hi)], ring = $('.p-ring', el), note = $('.p-ext', el);
      ring.setAttribute('cx', clamp(top[0], 6, 402));
      ring.setAttribute('cy', top[1]);
      note.innerHTML = t('high') + ' <bdi dir="ltr">' + amount(S.code, plot.hi) + '</bdi>';
      note.style.left = clamp(top[0] / 4.08, 20, 80) + '%';
      dotAt(n - 1);
    }
    function scrub(i) {
      var tip = $('.p-tip', el), guide = $('.p-cl', el), x = plot.xy[i][0];
      dotAt(i);
      guide.toggleAttribute('hidden', false);
      guide.setAttribute('d', 'M' + x + ' 18V140');
      tip.hidden = false;
      tip.style.left = clamp(x / 4.08, 26, 74) + '%';
      $('.p-ext', el).hidden = true;
      $('.p-ink', el).style.setProperty('--hold', x / 4.08 + '%');
      tip.textContent = amount(S.code, points[i][1]) + ' · ' + dayShort.format(points[i][0]);
    }
    function unscrub() {
      if (!plot || !$('.p-chart', el) || $('.p-tip', el).hidden) return;
      $('.p-tip', el).hidden = true;
      $('.p-cl', el).toggleAttribute('hidden', true);
      $('.p-ext', el).hidden = false;
      $('.p-ink', el).style.removeProperty('--hold');
      dotAt(points.length - 1);
    }
    function convert() {
      var value = S.from === 'toman' ? S.amount : S.amount * toman(S.from);
      var short = function (v) { return num(v, v >= 100 || !v ? 0 : v >= 1 ? 2 : 6); };
      var out = $('output', el), text = short(S.from === 'toman' ? value / toman(S.to) : value);
      out.textContent = text;
      [[out, text], [$('.p-amt input', el), $('.p-amt input', el).value]].forEach(function (x) { x[0].style.fontSize = 'calc(' + (x[1].length > 13 ? 36 : x[1].length > 11 ? 46 : 58) + ' * var(--u))'; });
      $$('[data-out]', el).forEach(function (e) { e.textContent = short(value / toman(e.getAttribute('data-out'))); });
    }
    function render(keep) {
      var quick = keep && $('.p-quick', el), along = quick ? quick.scrollLeft : 0;
      plot = null;
      art = [];
      el.setAttribute('data-view', S.view);
      el.innerHTML = '<div class="p-status" aria-hidden="true" dir="ltr"><span>9:41</span><span>' + ICONS.sig + ICONS.wifi + ICONS.batt + '</span></div><div class="p-v p-' + S.view + '-v">' + views[S.view]() + '</div><div class="p-tabs">' + TABS.map(function (k) { return '<button type="button" data-v="' + k + '" aria-pressed="' + (k === S.view) + '">' + ICONS[k] + '<span class="sr">' + t(k) + '</span></button>'; }).join('') + '</div>';
      if (!keep && scrolled) el.scrollTop = 0;
      caption.textContent = S.view === 'prices' ? name(S.code) : t(S.view);
      var look = [S.view, S.code, S.period].join();
      el.classList.toggle('p-in', look !== drawn);
      drawn = look;
      if (S.view === 'prices') chart();
      if (S.view === 'convert') { convert(); $('.p-quick', el).scrollLeft = along; }
      paint();
      if (S.view === 'markets' && S.find) $('input', el).value = S.find;
    }

    el.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      var d = b.dataset, focused = document.activeElement === b, keep = d.range || d.next || d.p || d.flip || d.amount;
      if (d.v) { S.view = d.v; S.add = false; }
      else if (d.open) { S.code = d.open; S.view = 'prices'; }
      else if (d.p) S.period = d.p;
      else if (d.next) S.code = codes[(codes.indexOf(S.code) + 1) % codes.length];
      else if (d.range) S.range = Number(d.range);
      else if (d.amount) S.amount = Number(d.amount);
      else if (d.from) { S.from = S.to = d.from; S.amount = ['gram', 'emami', 'btc', 'eth'].indexOf(d.from) >= 0 ? 1 : 100; }
      else if (d.trip) { S.from = S.to = 'try'; S.amount = Number(d.trip); }
      else if (d.swap) { if (S.from === 'toman') { S.from = S.to; S.amount = 100; } else { S.to = S.from; S.from = 'toman'; S.amount = 1e7; } }
      else if (d.flip) alerts[d.flip].on = !alerts[d.flip].on;
      else if (d.add) { S.add = true; S.pick = 'usd'; S.target = null; }
      else if (d.cancel) S.add = false;
      else if (d.pick) { S.pick = d.pick; S.target = null; }
      else if (d.save) { addAlert(S.pick, S.target); S.add = false; }
      else return;
      render(keep);
      if (focused) {
        var key = Object.keys(d)[0], next = $('[data-' + key + '="' + d[key] + '"]', el) || (d.add ? $('.p-sheet button', el) : $('.p-go', el) || $('button.p-round, a.p-round', el));
        if (next) next.focus({ preventScroll: true });
      }
      if (d.flip || d.save) emit(el);
    });
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && S.add) { S.add = false; render(); $('.p-go', el).focus({ preventScroll: true }); return; }
      if (!e.target.matches('.p-chart') || !/^Arrow(Left|Right)$/.test(e.key)) return;
      e.preventDefault();
      S.at = clamp((S.at === undefined ? points.length - 1 : S.at) + (e.key === 'ArrowRight' ? 1 : -1), 0, points.length - 1);
      scrub(S.at);
    });
    el.addEventListener('focusout', function () { S.at = undefined; unscrub(); });
    el.addEventListener('input', function (e) {
      var x = e.target;
      if (x.type === 'search') { S.find = x.value.trim(); $('.p-lists', el).innerHTML = lists(); paint(); return; }
      if (x.type === 'range') { S.target = Number(x.value); $('.p-new > b', el).textContent = num(S.target); $('.p-far', el).innerHTML = distance({ c: S.pick, x: S.target, up: S.target > price(S.pick) }); return; }
      sign(e);
      if (x.selectionStart === x.value.length && !halfTyped(x.value)) x.value = x.value ? num(digits(x.value), 3) : '';
      S.amount = digits(x.value);
      $$('[data-amount]', el).forEach(function (b) { pressed(b, Number(b.dataset.amount) === S.amount); });
      convert();
    });
    el.addEventListener('focusout', function (e) {
      var x = e.target;
      if (x.type !== 'text') return;
      x.dataset.typed = '';
      if (!x.value) return;
      x.value = num(digits(x.value), 6);
      convert();
    });
    function track(e) {
      var box = e.target.closest('.p-chart');
      if (!box || !plot) { unscrub(); return; }
      var r = box.getBoundingClientRect();
      scrub(Math.round(clamp((e.clientX - r.left) / r.width, 0, 1) * (points.length - 1)));
    }
    el.addEventListener('pointermove', function (e) { if (!resting(e)) track(e); });
    window.addEventListener('scroll', unscrub, { passive: true });
    el.addEventListener('pointerdown', track);
    el.addEventListener('scroll', function () { scrolled = el.scrollTop > 0; }, { passive: true });
    el.addEventListener('click', function () { el.classList.add('on'); });
    el.addEventListener('pointerleave', unscrub);
    document.addEventListener('pointerdown', function (e) { if (!el.contains(e.target)) el.classList.remove('on'); });
    listeners.push(function (source) {
      if (source === el || (source && S.view !== 'alerts' && S.view !== 'prices')) return;
      if (!source && el.contains(document.activeElement)) return;
      render(true);
    });
    render();
    resized.push(paint);
  }

  function resting(e) { return e.pointerType === 'mouse' && e.movementX === 0 && e.movementY === 0; }
  function css(k) { return getComputedStyle(body).getPropertyValue(k).trim(); }
  function fit(canvas) {
    var g = canvas.getContext('2d'), r = Math.min(2, window.devicePixelRatio || 1), w = canvas.clientWidth, h = canvas.clientHeight;
    canvas.width = w * r;
    canvas.height = h * r;
    g.setTransform(r, 0, 0, r, 0, 0);
    return { g: g, w: w, h: h };
  }
  var lineColours = [], bandColours = [];
  function spline(points) {
    var out = [], steps = 70;
    for (var i = 0; i <= steps; i++) {
      var u = i / steps * (points.length - 1), k = Math.min(points.length - 2, Math.floor(u)), s = u - k;
      var at = function (j) { return points[clamp(j, 0, points.length - 1)]; };
      out.push([0, 1].map(function (d) {
        var a = at(k - 1)[d], b = at(k)[d], c = at(k + 1)[d], e = at(k + 2)[d];
        return 0.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - e) * s * s + (3 * b - a - 3 * c + e) * s * s * s);
      }));
    }
    return out;
  }
  function lines(g, points, width, upto) {
    bandColours.forEach(function (colour, j) {
      var m = Math.max(2, Math.floor(points.length * clamp(upto * 1.25 - j * 0.06, 0, 1))), y = j - 2.5, i;
      g.beginPath();
      for (i = 0; i < m; i++) g.lineTo(points[i][0], points[i][1] + y * width);
      for (i = m; i--;) g.lineTo(points[i][0], points[i][1] + (y + 1) * width + 1);
      g.closePath();
      g.fillStyle = colour;
      g.fill();
    });
  }

  var hero = $('.h-hero'), stage = $('.h-stage'), intro = $('.h-intro'), introBox = $('.h-in'), headline = $('.h-line'), phones = $$('.h-ph');
  var captions = phones.map(function (p) { return $('figcaption', p); });
  var FAN = [[-0.98, 0.05, -13, 0.8], [-0.55, 0.02, -7, 0.9], [0, 0, 0, 1], [0.55, 0.02, 7, 0.9], [0.98, 0.05, 13, 0.8]];
  var stageArt, small, big, end, position = 0, goal = 0, started = 0, frame = 0;
  function layout() {
    stageArt = fit($('#hLines'));
    small = stageArt.w <= 760;
    big = small ? Math.min(stageArt.w * 0.5, (stageArt.h - 400) / 2) : Math.min(stageArt.w * 0.245, stageArt.h * 0.395);
    end = small ? Math.min(stageArt.w * 0.74, (stageArt.h - 230) / 2.08) : Math.min(stageArt.w * 0.165, (stageArt.h - 270) / 2.08);
    stage.style.setProperty('--pw', big + 'px');
    stage.style.setProperty('--sb', end / big);
  }
  function curve() { return small ? [[-0.1, 0.93], [0.12, 0.95], [0.34, 0.8], [0.5, 0.86], [0.68, 0.66], [0.84, 0.72], [1.12, 0.44]] : [[-0.08, 0.9], [0.16, 0.93], [0.36, 0.84], [0.52, 0.9], [0.68, 0.55], [0.82, 0.62], [1.1, 0.12]]; }
  function band(w, k) { return small ? 19 : mix(34, 40, k) * w / 1440; }
  function draw(p) {
    if (!small) p *= 0.7;
    var W = stageArt.w, H = stageArt.h, s = fa ? -1 : 1, tall = big * 2.0717, arrive = calm.matches ? 1 : ease((performance.now() - started) / 1100, 0, 1);
    var cx = small ? W / 2 : s > 0 ? W * 0.72 : W * 0.28, cy = small ? H - tall * 0.45 : H * 0.56, endY = small ? H * 0.56 : H * 0.58, rail = small ? mix(0, 4, ease(p, 0.42, 0.97)) : 2;
    phones.forEach(function (e, i) {
      var a = FAN[i], k = ease(p, 0.06 + Math.abs(i - 2) * 0.03, small ? 0.36 : 0.62), open = mix(0.12, 1, arrive), spread = small ? 0.62 : 0.7;
      var x0 = cx + s * a[0] * big * spread * open, y0 = cy + a[1] * tall + (1 - arrive) * H * 0.12, x1 = W / 2 + s * (i - rail) * end * (small ? 1.1 : 1.17), arc = k * (1 - k) * 4 * (i - 2) * (i - 2) * H * 0.012;
      e.style.transform = 'translate(' + (mix(x0, x1, k) - big / 2) + 'px,' + (mix(y0, endY, k) - tall / 2 + arc) + 'px) rotate(' + s * a[2] * open * (1 - k) + 'deg) scale(' + mix(a[3], end / big, k) + ')';
      e.style.zIndex = 5 - Math.abs(i - 2);
      e.inert = i !== 2 && k < 0.95 || small && k >= 0.95 && Math.abs(i - rail) > 0.6;
      captions[i].style.opacity = ease(p, small ? 0.32 : 0.56, small ? 0.42 : 0.7);
    });
    var gone = ease(p, 0.04, 0.24), shown = ease(p, 0.3, 0.5), k = ease(p, 0.05, 0.75);
    intro.style.opacity = 1 - gone;
    intro.style.visibility = gone >= 1 ? 'hidden' : 'visible';
    introBox.style.transform = 'translateY(' + -gone * 70 + 'px)';
    headline.style.opacity = shown;
    headline.style.visibility = shown ? 'visible' : 'hidden';
    var from = curve();
    var to = [[-0.1, 0.66], [0.12, 0.52], [0.32, 0.7], [0.5, 0.5], [0.68, 0.66], [0.86, 0.46], [1.1, 0.6]];
    stageArt.g.clearRect(0, 0, W, H);
    lines(stageArt.g, spline(from.map(function (a, i) { var x = mix(a[0], to[i][0], k); return [(s > 0 ? x : 1 - x) * W, mix(a[1], to[i][1], k) * H]; })), band(W, k), arrive);
  }
  var moveOn = false, moveFrame = 0, moveLast = 0, moveFrom = 0;
  function move(now) {
    if (!moveFrom) moveFrom = now;
    if (now - moveLast > 40) { moveLast = now; movers.forEach(function (f) { f((now - moveFrom) / 1000); }); }
    moveFrame = moveOn && !calm.matches ? requestAnimationFrame(move) : 0;
  }
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) {
    moveOn = e[e.length - 1].isIntersecting;
    if (moveOn && !moveFrame && !calm.matches) moveFrame = requestAnimationFrame(move);
  }).observe(hero);
  if (calm.addEventListener) calm.addEventListener('change', function () {
    if (calm.matches) return;
    if (moveOn && !moveFrame) moveFrame = requestAnimationFrame(move);
    if (ringOn && !ringFrame) ringFrame = requestAnimationFrame(spin);
  });
  function target() { return clamp((window.scrollY - hero.offsetTop) / Math.max(1, hero.offsetHeight - window.innerHeight), 0, 1); }
  function tick() {
    var last = position;
    position = goal;
    draw(position);
    frame = position !== last || performance.now() - started < 1200 ? requestAnimationFrame(tick) : 0;
  }
  function wake() { if (!frame) frame = requestAnimationFrame(tick); }
  function closing() {
    var a = fit($('#hLinesEnd'));
    var tall = stageArt.h * (small ? 0.6 : 0.62), base = a.h - (small ? 190 : 210);
    lines(a.g, spline(curve().map(function (p) { return [(fa ? 1 - p[0] : p[0]) * a.w, base + (p[1] - 0.93) * tall]; })), band(a.w, 0), 1);
  }

  var chartBox = $('#hChart'), chartArt, chartCode = 'usd', chartDays = 365, chartAt = -1;
  function drawChart() {
    if (!chartArt) return;
    var g = chartArt.g, w = chartArt.w, h = chartArt.h, points = series(chartCode, chartDays), n = points.length, s = scale(points, w, h, h * 0.1, h * 0.08), i = chartAt < 0 ? n - 1 : Math.min(chartAt, n - 1);
    var colour = '#fff', parts = [[0, i, 1], [i, n - 1, 0.3]].filter(function (part) { return part[1] > part[0]; }), fade = g.createLinearGradient(0, 0, 0, h);
    fade.addColorStop(0, '#000');
    fade.addColorStop(1, 'rgba(0,0,0,.1)');
    g.clearRect(0, 0, w, h);
    parts.forEach(function (part) {
      g.beginPath();
      s.xy.slice(part[0], part[1] + 1).concat([[s.xy[part[1]][0], h], [s.xy[part[0]][0], h]]).forEach(function (p) { g.lineTo(p[0], p[1]); });
      g.globalAlpha = part[2];
      g.fillStyle = grains(g);
      g.fill();
    });
    g.globalAlpha = 1;
    g.globalCompositeOperation = 'destination-in';
    g.fillStyle = fade;
    g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = 'source-over';
    g.save();
    g.setLineDash([3, 5]);
    g.strokeStyle = colour;
    g.globalAlpha = 0.2;
    [0.2, 0.5, 0.8].forEach(function (f) { g.beginPath(); g.moveTo(0, h * f); g.lineTo(w, h * f); g.stroke(); });
    g.restore();
    parts.forEach(function (part) {
      var path = new Path2D('M' + s.xy.slice(part[0], part[1] + 1).map(function (p) { return p.join(' '); }).join('L'));
      g.globalAlpha = part[2];
      g.strokeStyle = colour;
      g.lineWidth = 3;
      g.lineJoin = 'round';
      g.stroke(path);
      g.globalAlpha = 1;
    });
    if (chartAt >= 0) { g.fillStyle = colour; g.globalAlpha = 0.5; g.fillRect(s.xy[i][0], 0, 1, h); g.globalAlpha = 1; }
    if (chartAt >= 0) {
      g.beginPath();
      g.arc(s.xy[i][0], s.xy[i][1], 7, 0, 7);
      g.fillStyle = colour;
      g.fill();
      g.lineWidth = 4;
      g.strokeStyle = '#0f766e';
      g.stroke();
    }
    $('#hChartPrice').textContent = (chartCode === 'btc' ? '$' : '') + num(points[i][1]);
    $('#hChartDay').textContent = dayLong.format(points[i][0]);
  }
  function scrubChart(e) {
    if (!chartArt) return;
    var r = chartBox.getBoundingClientRect();
    chartAt = Math.round(clamp((e.clientX - r.left) / chartArt.w, 0, 1) * (series(chartCode, chartDays).length - 1));
    drawChart();
  }
  function leaveChart() { chartAt = -1; drawChart(); }
  chartBox.addEventListener('pointermove', function (e) { if (!resting(e)) scrubChart(e); });
  chartBox.addEventListener('pointerdown', scrubChart);
  chartBox.addEventListener('pointerleave', leaveChart);
  chartBox.addEventListener('blur', leaveChart);
  window.addEventListener('scroll', function () { if (chartAt >= 0) leaveChart(); }, { passive: true });
  chartBox.addEventListener('keydown', function (e) {
    if (!/^Arrow(Left|Right)$/.test(e.key)) return;
    var n = series(chartCode, chartDays).length;
    e.preventDefault();
    chartAt = clamp((chartAt < 0 ? n - 1 : chartAt) + (e.key === 'ArrowRight' ? 1 : -1), 0, n - 1);
    drawChart();
    $('#hChartSay').textContent = $('#hChartPrice').textContent + ', ' + $('#hChartDay').textContent;
  });

  var theme = 'lines';
  function drawTheme() {
    var a = fit($('#hTheme')), g = a.g, w = a.w, h = a.h, i, j, x, y;
    g.strokeStyle = g.fillStyle = css('--ink');
    if (theme === 'noir') {
      var seed = 7, random = function () { return (seed = seed * 16807 % 2147483647) / 2147483647; };
      for (i = 0; i < w * h * 0.0022; i++) {
        y = random() * h;
        g.globalAlpha = [0.16, 0.3, 0.5][Math.floor(random() * 3)] * (1 - y / h * 0.8);
        g.beginPath();
        g.arc(random() * w, y, [1, 1.4, 1.9][Math.floor(random() * 3)], 0, 7);
        g.fill();
      }
    }
    if (theme === 'lines') {
      lineColours.forEach(function (colour, k) {
        g.globalAlpha = 0.4;
        g.strokeStyle = colour;
        g.lineWidth = 3;
        g.beginPath();
        for (x = 0; x <= w; x += 6) g.lineTo(x, h * 0.3 + k * 26 + Math.sin(x * 0.012) * 26 + Math.sin(x * 0.03) * 12);
        g.stroke();
      });
    }
    if (theme === 'tiles') {
      var z = 66;
      g.lineWidth = 1.3;
      for (x = 0; x <= w + z; x += z) for (y = 0; y <= h; y += z) {
        g.globalAlpha = 0.3 * Math.max(0, 1 - y / h * 0.95);
        g.beginPath();
        for (j = 0; j <= 16; j++) { var q = j * Math.PI / 8, r = j % 2 ? z * 0.36 : z * 0.5; g.lineTo(x + Math.cos(q) * r, y + Math.sin(q) * r); }
        g.stroke();
      }
    }
  }

  var RING = [
    [107, 100, 72, 34, -40, 0.28, 5, 0],
    [104.2, 103.6, 77.9, 42.6, -29.3, 0.35, 8, 1.2],
    [98, 105, 74.6, 50.5, -18.6, 0.42, 6, 2.4],
    [93.4, 103.3, 67.3, 57, -7.9, 0.48, 9, 0.8],
    [94.1, 99.5, 67.4, 61.6, 2.9, 0.53, 7, 2],
    [99.6, 96.1, 74.7, 63.8, 13.6, 0.57, 5, 0.4],
    [105.3, 95.1, 77.8, 63.5, 24.3, 0.59, 8, 1.6],
    [106.8, 97.1, 71.8, 60.7, 35, 0.6, 6, 0],
    [102.8, 101, 66.1, 55.7, 45.7, 0.59, 9, 1.2],
    [96.5, 104.2, 69.6, 48.8, 56.4, 0.57, 7, 2.4],
    [93.1, 104.8, 76.8, 40.7, 67.1, 0.53, 5, 0.8],
    [95.1, 102.5, 76.5, 36, 77.9, 0.48, 8, 2],
    [101.1, 98.5, 69.2, 44.5, 88.6, 0.42, 6, 0.4],
    [106.2, 95.5, 66.2, 52.2, 99.3, 0.35, 9, 1.6],
    [106.7, 101.3, 74.6, 36.9, -36.4, 0.3, 6, 0.4],
    [102.3, 104.4, 77.8, 45.4, -25.7, 0.37, 9, 1.6],
    [96.1, 104.7, 71.9, 52.9, -15, 0.44, 7, 0],
    [93, 102.1, 66.1, 58.8, -4.3, 0.5, 5, 1.2],
    [95.6, 98.2, 69.5, 62.6, 6.4, 0.54, 8, 2.4],
    [101.7, 95.4, 76.8, 64, 17.1, 0.58, 6, 0.8],
    [106.5, 95.4, 76.6, 62.9, 27.9, 0.6, 9, 2],
    [106, 98.3, 69.3, 59.3, 38.6, 0.6, 7, 0.4],
    [100.7, 102.3, 66.2, 53.6, 49.3, 0.59, 5, 1.6],
    [94.9, 104.8, 72.2, 46.2, 60, 0.56, 8, 0],
    [93.1, 104.3, 77.9, 37.8, 70.7, 0.51, 6, 1.2],
    [96.9, 101.2, 74.4, 38.9, 81.4, 0.46, 9, 2.4],
    [103.2, 97.3, 67.1, 47.2, 92.1, 0.4, 7, 0.8],
    [106.9, 95.1, 67.5, 54.4, 102.9, 0.33, 5, 2],
    [105.7, 102.6, 76.7, 39.8, -32.9, 0.33, 7, 0.8],
    [100.1, 104.9, 76.7, 48, -22.1, 0.4, 5, 2],
    [94.5, 104.2, 69.3, 55.1, -11.4, 0.46, 8, 0.4],
    [93.3, 100.9, 66.2, 60.3, -0.7, 0.51, 6, 1.6],
    [97.5, 97, 72.1, 63.3, 10, 0.56, 9, 0],
    [103.7, 95, 77.9, 63.9, 20.7, 0.59, 7, 1.2],
    [107, 96.1, 74.5, 61.9, 31.4, 0.6, 5, 2.4],
    [104.6, 99.6, 67.2, 57.6, 42.1, 0.6, 8, 0.8],
    [98.6, 103.4, 67.4, 51.3, 52.9, 0.58, 6, 2],
    [93.7, 105, 74.8, 43.5, 63.6, 0.54, 9, 0.4],
    [93.8, 103.5, 77.8, 34.9, 74.3, 0.5, 7, 1.6],
    [99, 99.9, 71.7, 41.8, 85, 0.44, 5, 0],
    [104.9, 96.3, 66.1, 49.8, 95.7, 0.37, 8, 1.2],
    [106.9, 95, 69.7, 56.4, 106.4, 0.3, 6, 2.4]
  ];
  var RING_PERIODS = [22, -30, 38];
  var RING_COLOURS = { startFrom: [242, 179, 61], startTo: [254, 240, 138], endFrom: [253, 224, 71], endTo: [232, 155, 28], middle: [242, 179, 61], glow: [250, 204, 21] };
  var ringBox = $('#hRing'), ringArt, ringOn = false, ringFrame = 0;
  function rgb(c, a) { return 'rgba(' + c.map(Math.round).join(',') + ',' + (a === undefined ? 1 : a) + ')'; }
  function wave(time, period) { return 0.5 - 0.5 * Math.cos(2 * Math.PI * time / period); }
  function drawRing(time) {
    var g = ringArt.g, C = RING_COLOURS, blend = function (a, b, k) { return a.map(function (v, i) { return mix(v, b[i], k); }); }, phase = wave(time, 9);
    g.save();
    g.clearRect(0, 0, ringArt.w, ringArt.h);
    g.scale(ringArt.w / 200, ringArt.w / 200);
    var glow = g.createRadialGradient(100, 100, 0, 100, 100, 96);
    glow.addColorStop(0, rgb(C.glow, 0.22));
    glow.addColorStop(0.7, rgb(C.middle, 0.06));
    glow.addColorStop(1, rgb(C.middle, 0));
    g.fillStyle = glow;
    g.beginPath();
    g.arc(100, 100, 100, 0, 7);
    g.fill();
    g.lineWidth = 0.9;
    RING.forEach(function (o, i) {
      var minor = o[3] * (1 - 0.28 * wave(time - o[7], o[6])), turn = o[4] * Math.PI / 180 + 2 * Math.PI * time / RING_PERIODS[Math.floor(i / 14)];
      var cos = Math.cos(turn), sin = Math.sin(turn), dx = o[0] - 100, dy = o[1] - 100;
      var local = function (x, y) { return [100 + (x - 100) * cos + (y - 100) * sin, 100 - (x - 100) * sin + (y - 100) * cos]; }, a = local(20, 30), b = local(180, 170);
      var line = g.createLinearGradient(a[0], a[1], b[0], b[1]);
      line.addColorStop(0, rgb(blend(C.startFrom, C.startTo, phase)));
      line.addColorStop(0.5, rgb(C.middle));
      line.addColorStop(1, rgb(blend(C.endFrom, C.endTo, phase)));
      g.save();
      g.globalAlpha = o[5];
      g.translate(100, 100);
      g.rotate(turn);
      g.translate(-100, -100);
      g.strokeStyle = line;
      g.beginPath();
      g.ellipse(100 + dx, 100 + dy, o[2], minor, 0, 0, 2 * Math.PI);
      g.stroke();
      g.restore();
    });
    g.restore();
  }
  function spin(now) {
    drawRing(calm.matches ? 0 : now / 1000);
    ringFrame = ringOn && !calm.matches ? requestAnimationFrame(spin) : 0;
  }

  var market = 'usd', lineCode = 'usd', lineDays = 1, alertCode = 'usd', alertAt = null, question = 0, convertCode = 'usd', flipped = false, watchPeriod = '1M', macCode = 'usd', macPeriod = '1M';
  var amountBox = $('#hAmount'), tomanLabel = $('#hTo').textContent;
  function pick(id, key, value) { $$('#' + id + ' button').forEach(function (b) { pressed(b, b.dataset[key] === String(value)); }); }
  function answers() {
    return [[t('q1'), moved('gram', 1) + ' ' + say('a1', { price: amount('gram') })], [t('q2'), say('a2', { price: num(100 * price('eur')) })], [t('q3'), moved('usd', 30) + ' ' + say('a3', { price: amount('usd') })]];
  }
  function drawAlert() {
    var p = price(alertCode), slider = $('#hAlertAt');
    if (alertAt === null) alertAt = near(alertCode, 1.02);
    slider.min = near(alertCode, 0.9);
    slider.max = near(alertCode, 1.1);
    slider.step = step(p);
    alertAt = clamp(alertAt, Number(slider.min), Number(slider.max));
    slider.value = alertAt;
    slider.setAttribute('aria-label', t('target'));
    slider.setAttribute('aria-valuetext', num(alertAt));
    $('#hAlertPrice').textContent = num(alertAt);
    $('#hAlertFar').innerHTML = say(alertAt < p ? 'under' : 'over', { pct: '<bdi>' + pct((alertAt - p) / p * 100) + '</bdi>' });
    pick('hAlertPick', 'alert', alertCode);
  }
  function convertCard() {
    var v = digits(amountBox.value), p = price(convertCode);
    $('#hOut').textContent = flipped ? num(v / p, v < p ? 6 : 2) : num(v * p);
    var sides = [icon(convertCode) + name(convertCode), flag('ir') + tomanLabel];
    put('#hFrom', sides[flipped ? 1 : 0]);
    put('#hTo', sides[flipped ? 0 : 1]);
  }
  function widgetRow(c) { return '<li>' + icon(c) + '<b>' + code(c) + '</b><span>' + live(c) + '</span>' + delta(change(c)) + '</li>'; }
  function put(id, html) { var e = $(id); if (e.lastHtml !== html) { e.lastHtml = html; e.innerHTML = html; } }
  function cards() {
    var time = clock.format(new Date(data.updatedAt)), first = codes.slice(0, 3).concat(codes.indexOf('gram') >= 0 ? ['gram'] : []);
    $('#hMapArt').innerHTML = worldMap(market) + REGIONS.filter(function (r) { return codes.indexOf(r[0]) >= 0; }).map(function (r) { return '<rect data-market="' + r[0] + '" x="' + (r[1] - 3) + '" y="' + (r[3] - 3) + '" width="' + (r[2] - r[1] + 6) + '" height="' + (r[4] - r[3] + 6) + '"/>'; }).join('');
    $('#hUp').textContent = num(codes.filter(function (c) { return ROWS[c][0] === 'currencies' && way(change(c)) === 'u'; }).length);
    $('#hDown').textContent = num(codes.filter(function (c) { return ROWS[c][0] === 'currencies' && way(change(c)) === 'd'; }).length);
    $('#hMarket').innerHTML = '<div>' + icon(market) + '<span><small>' + name(market) + '</small><b>' + live(market) + '</b> <small class="h-i">' + unit(market) + '</small><br>' + delta(change(market)) + '</span></div>' + spark(market, 30, true);
    $$('.h-chips button').forEach(function (b) { var c = b.dataset.rate || b.dataset.chart || b.dataset.brief || b.dataset.alert; if (c && ROWS[c] && !$('.p-fl', b)) b.insertAdjacentHTML('afterbegin', icon(c)); });
    $('#hMarkets').innerHTML = codes.map(function (c) { return '<button type="button" data-market="' + c + '" aria-pressed="' + (c === market) + '">' + icon(c) + '<span>' + name(c) + '</span></button>'; }).join('');
    $('#hAlerts').innerHTML = alerts.map(function (a, i) { return [a, i]; }).slice(-2).reverse().map(function (x) { return '<li>' + icon(x[0].c) + '<span class="h-n">' + name(x[0].c) + '<small>' + rule(x[0]) + '</small></span><button type="button" class="h-sw" data-alertflip="' + x[1] + '" role="switch" aria-checked="' + x[0].on + '" aria-label="' + name(x[0].c) + ', ' + rule(x[0]) + '"></button></li>'; }).join('');
    $$('[data-star]').forEach(function (e) { e.parentNode.hidden = codes.indexOf(e.dataset.star) < 0; });
    $$('[data-price]').filter(function (e) { return codes.indexOf(e.dataset.price) >= 0; }).forEach(function (e) { e.innerHTML = live(e.dataset.price); });
    $$('[data-change]').filter(function (e) { return codes.indexOf(e.dataset.change) >= 0; }).forEach(function (e) { e.innerHTML = delta(change(e.dataset.change)); });
    $$('.h-src').forEach(function (e) { e.textContent = stamp(tehranFormat) + (data.example ? '' : ' (' + t('tehran') + ')'); });
    put('#hBrief', moved(lineCode, lineDays));
    $('#hBriefLine').innerHTML = spark(lineCode, Math.max(30, lineDays), true);
    put('#hAnswer', answers()[question][1]);
    $$('#hAsk button').forEach(function (b, i) { b.textContent = answers()[i][0]; pressed(b, i === question); });
    pick('hBriefPick', 'brief', lineCode);
    pick('hBriefDays', 'days', lineDays);
    pick('hChartPick', 'chart', chartCode);
    var small = $('#hWidgetSmall'), medium = $('#hWidgetMedium');
    if (small) small.innerHTML = '<span class="h-wh">' + icon('usd') + '<small>' + sub('usd') + '</small></span><b>' + name('usd') + '</b><strong>' + live('usd') + '</strong>' + delta(change('usd')) + '<small>' + say('asof', { time: time }) + '</small>';
    if (medium) medium.innerHTML = '<p><b>' + t('brand') + '</b><small>' + say('asof', { time: time }) + '</small></p><ul>' + first.map(widgetRow).join('') + '</ul>';
    $('#hWatchFav').innerHTML = '<p>' + time + '<br>' + t('fav') + '</p>' + codes.slice(0, 3).map(function (c) { return '<div>' + icon(c) + '<b>' + code(c) + '</b>' + delta(change(c)) + '<strong>' + live(c) + '</strong></div>'; }).join('');
    $('#hWatchGold').innerHTML = '<p>' + time + '<br>' + name('gram') + '</p><strong>' + live('gram') + '</strong><small>' + t('toman') + '</small>' + delta(change('gram')) + spark('gram', 30);
    var w = series('usd', PERIODS[watchPeriod]);
    $('#hWatchMain').innerHTML = '<p>' + time + '<br>' + flag('us') + code('usd') + '</p><strong>' + live('usd') + ' <small>' + t('toman') + '</small></strong>' + delta((w[w.length - 1][1] - w[0][1]) / w[0][1] * 100) + spark('usd', PERIODS[watchPeriod]) + '<span class="h-wper">' + ['1W', '1M', '1Y'].map(function (k) { return '<button type="button" data-watch="' + k + '" aria-pressed="' + (k === watchPeriod) + '">' + t(k) + '</button>'; }).join('') + '</span>';
    var m = series(macCode, PERIODS[macPeriod]), f = macPeriod === '1Y' && !late(m, 365) ? month : dayShort;
    $('#hMac').innerHTML = '<aside aria-hidden="true"><span class="h-dots"><i></i><i></i><i></i></span>' + ['prices', 'markets', 'insights', 'invest', 'convert'].map(function (k, i) { return '<span' + (i ? '' : ' class="on"') + '>' + ICONS[k] + t(k) + '</span>'; }).join('') + '</aside><div><p class="h-mt"><b>' + t('prices') + '</b><small>' + stamp() + '</small></p><p class="h-mp">' + icon(macCode) + '<b>' + name(macCode) + '</b>' + delta(change(macCode)) + '</p><strong>' + live(macCode) + ' <small>' + unit(macCode) + '</small></strong>' + spark(macCode, PERIODS[macPeriod], true) + '<span class="h-mdays" dir="ltr"><span>' + f.format(m[0][0]) + '</span><span>' + f.format(m[m.length - 1][0]) + '</span></span><span class="h-mper">' + Object.keys(PERIODS).map(function (k) { return '<button type="button" data-mac="' + k + '" aria-pressed="' + (k === macPeriod) + '">' + t(k) + '</button>'; }).join('') + '</span><span class="h-mfav">' + ['usd', 'eur', 'aed', 'gram', 'btc'].filter(function (c) { return c !== macCode && codes.indexOf(c) >= 0; }).slice(0, 4).map(function (c) { return '<button type="button" data-macopen="' + c + '"><span>' + icon(c) + code(c) + '</span><b>' + live(c) + '</b>' + delta(change(c)) + '</button>'; }).join('') + '</span></div>';
    drawAlert();
    convertCard();
    if (chartArt) drawChart();
  }

  var HOOKS = {
    market: function (v) { market = v; },
    chart: function (v) { chartCode = v; chartAt = -1; },
    per: function (v, b) { chartDays = Number(v); chartAt = -1; $$('[data-per]').forEach(function (x) { pressed(x, x === b); }); },
    brief: function (v) { lineCode = v; },
    days: function (v) { lineDays = Number(v); },
    alert: function (v) { alertCode = codes[codes.indexOf(v)]; alertAt = null; },
    alertadd: function () { addAlert(alertCode, alertAt); emit(body); },
    alertflip: function (v) { alerts[v].on = !alerts[v].on; emit(body); },
    ask: function (v) { question = Number(v); },
    rate: function (v, b) { convertCode = v; flipped = false; amountBox.dataset.typed = ''; amountBox.value = num(Number(b.dataset.amt)); $$('[data-rate]').forEach(function (x) { pressed(x, x === b); }); },
    flip: function () { amountBox.dataset.typed = ''; amountBox.value = $('#hOut').textContent; flipped = !flipped; },
    theme: function (v, b) { theme = v; $$('[data-theme-art]').forEach(function (x) { pressed(x, x === b); }); drawTheme(); },
    watch: function (v) { watchPeriod = v; },
    mac: function (v) { macPeriod = v; },
    macopen: function (v) { macCode = v; },
    star: function (v, b) { pressed(b, b.getAttribute('aria-pressed') !== 'true'); }
  };
  $('.hm').addEventListener('click', function (e) {
    if (e.target.closest('.live')) return;
    var b = e.target.closest('button, rect');
    if (!b) return;
    var key = b.hasAttribute('data-theme-art') ? 'theme' : Object.keys(b.dataset).filter(function (k) { return HOOKS[k]; })[0];
    if (!key) return;
    var value = key === 'theme' ? b.getAttribute('data-theme-art') : b.dataset[key], rail = $('#hMarkets'), x = rail.scrollLeft, focused = document.activeElement === b;
    HOOKS[key](value, b);
    cards();
    rail.scrollLeft = x;
    var next = !b.isConnected && $('button[data-' + key + '="' + value + '"]');
    if (focused && next) next.focus({ preventScroll: true });
    if (key === 'ask' && !calm.matches) $('#hAnswer').animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'ease-out' });
  });
  $('#hAlertAt').addEventListener('input', function (e) { alertAt = Number(e.target.value); drawAlert(); });
  function capped() { return Math.min(digits(amountBox.value), flipped ? 1e12 : 1e6); }
  amountBox.addEventListener('input', function (e) {
    sign(e);
    if (digits(amountBox.value) > capped() || amountBox.selectionStart === amountBox.value.length && !halfTyped(amountBox.value)) amountBox.value = amountBox.value ? num(capped(), 3) : '';
    convertCard();
  });
  document.addEventListener('paste', pasted);
  amountBox.addEventListener('blur', function () {
    amountBox.dataset.typed = '';
    if (amountBox.value) amountBox.value = num(capped(), 6);
    convertCard();
  });
  listeners.push(function () {
    var active = document.activeElement, key = active && !active.closest('.live') && active.closest('.hm') && Object.keys(active.dataset || {}).filter(function (k) { return HOOKS[k]; })[0], value = key && active.dataset[key];
    cards();
    if (key && !active.isConnected) { var next = $('button[data-' + key + '="' + value + '"]'); if (next) next.focus({ preventScroll: true }); }
  });

  function front() {
    lineColours = [css('--l1'), css('--l2'), css('--l3')];
    bandColours = ['--b1', '--b2', '--b3', '--b4', '--l3'].map(css);
    layout();
    draw(position);
  }
  function back() {
    closing();
    drawTheme();
    chartArt = fit(chartBox);
    drawChart();
    ringArt = fit(ringBox);
    drawRing(0);
  }
  function art() {
    front();
    back();
  }
  function pull() {
    if (document.hidden) return;
    $$('.p-live').forEach(function (e) { e.classList.toggle('p-old', old(e.dataset.at)); });
    fetch('/live/rates.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (next) {
      if (!next || !next.rates || !(Date.parse(next.updatedAt) > Date.parse(data.updatedAt)) || Date.parse(next.updatedAt) > Date.now() + 6e5 || !codes.every(function (c) { return typeof next.rates[c] === 'number' && next.rates[c] > 0; })) return;
      changed = {};
      var day = today(), later = Math.floor((Date.parse(next.updatedAt) + 126e5) / DAY) * DAY;
      if (later > day) codes.forEach(function (c) { history[c].push([day, price(c)]); });
      codes.forEach(function (c) {
        var v = next.rates[c];
        if (v !== data.rates[c]) changed[c] = true;
        data.rates[c] = v;
      });
      data.updatedAt = next.updatedAt;
      emit();
      changed = {};
    }).catch(function () {});
  }

  var offset = window.scrollY;
  position = goal = target();
  front();
  $$('.h-ph .live').forEach(phone);
  amountBox.value = num(100);
  body.classList.add('h-on');
  started = performance.now();
  wake();
  window.addEventListener('scroll', function () { goal = target(); if (goal !== position) wake(); }, { passive: true });
  var lastWidth = window.innerWidth, lastHeight = window.innerHeight;
  window.addEventListener('resize', function () {
    if (window.innerWidth === lastWidth && Math.abs(window.innerHeight - lastHeight) < 120) return;
    lastWidth = window.innerWidth;
    lastHeight = window.innerHeight;
    goal = target();
    art();
    resized.forEach(function (f) { f(); });
    wake();
  });
  new MutationObserver(art).observe(root, { attributes: true, attributeFilter: ['data-theme'] });
  var dark = window.matchMedia('(prefers-color-scheme: dark)');
  if (dark.addEventListener) dark.addEventListener('change', art);
  var entry = performance.getEntriesByType('navigation')[0];
  var chores = [function () { resized.forEach(function (f) { f(); }); }, cards, function () {
    back();
    new IntersectionObserver(function (e) { ringOn = e[e.length - 1].isIntersecting; if (ringOn && !ringFrame) ringFrame = requestAnimationFrame(spin); }).observe(ringBox);
  }, function () {
    if (data.example) return;
    pull();
    setInterval(pull, 60000);
    document.addEventListener('visibilitychange', pull);
  }];
  if (location.hash || offset || !entry || entry.type !== 'navigate') chores.forEach(function (f) { f(); });
  else (function next() { requestAnimationFrame(function () { setTimeout(function () { chores.shift()(); if (chores.length) next(); }, 0); }); })();
})();
