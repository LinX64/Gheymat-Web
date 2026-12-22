import datetime
import html
import json
import math
import re

import rates
from rates import FA_DIGITS, LANGS, spans

ICONS = {"prices": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><path d=\"M4 3a1 1 0 0 1 1 1v14h15a1 1 0 0 1 0 2H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z\"/><path d=\"M7 16v-3l4-5 3 3 5-6v11z\"/></svg>", "markets": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><rect x=\"3\" y=\"11\" width=\"5\" height=\"10\" rx=\"1.5\"/><rect x=\"9.5\" y=\"3\" width=\"5\" height=\"18\" rx=\"1.5\"/><rect x=\"16\" y=\"8\" width=\"5\" height=\"13\" rx=\"1.5\"/></svg>", "insights": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><path d=\"m12 2.5 2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.3l-5.8 3.1 1.1-6.5-4.7-4.6 6.5-.9z\"/></svg>", "convert": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"currentColor\"><path d=\"M15 3l6 5-6 5v-3H4V6h11z\"/><path d=\"M9 11l-6 5 6 5v-3h11v-4H9z\"/></svg>", "sig": "<svg width=\"19\" height=\"12\" viewBox=\"0 0 19 12\" fill=\"currentColor\"><rect x=\"0\" y=\"8\" width=\"3.4\" height=\"4\" rx=\"1\"></rect><rect x=\"5.2\" y=\"5.5\" width=\"3.4\" height=\"6.5\" rx=\"1\"></rect><rect x=\"10.4\" y=\"2.8\" width=\"3.4\" height=\"9.2\" rx=\"1\"></rect><rect x=\"15.6\" y=\"0\" width=\"3.4\" height=\"12\" rx=\"1\"></rect></svg>", "wifi": "<svg width=\"17\" height=\"12\" viewBox=\"0 0 17 12\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\"><path d=\"M1.5 4.2a10 10 0 0 1 14 0\"></path><path d=\"M4 7a6.5 6.5 0 0 1 9 0\"></path><circle cx=\"8.5\" cy=\"10\" r=\"1\" fill=\"currentColor\"></circle></svg>", "batt": "<svg width=\"27\" height=\"13\" viewBox=\"0 0 27 13\"><rect x=\"0.5\" y=\"0.5\" width=\"23\" height=\"12\" rx=\"3.5\" fill=\"none\" stroke=\"currentColor\" stroke-opacity=\".4\"></rect><rect x=\"2\" y=\"2\" width=\"20\" height=\"9\" rx=\"2.2\" fill=\"currentColor\"></rect><path d=\"M25 4.5v4a2 2 0 0 0 0-4z\" fill=\"currentColor\" fill-opacity=\".4\"></path></svg>", "user": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"12\" cy=\"8\" r=\"4\"/><path d=\"M5 21a7 7 0 0 1 14 0\"/></svg>", "bell": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9\"/><path d=\"M10.3 21a1.94 1.94 0 0 0 3.4 0\"/></svg>", "ask": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z\"/><path d=\"M20 3v4\"/><path d=\"M22 5h-4\"/><path d=\"M4 17v2\"/><path d=\"M5 18H3\"/></svg>", "gold": "<svg width=\"22\" height=\"22\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M6 3h12l4 6-10 13L2 9Z\"></path><path d=\"M11 3 8 9l4 13 4-13-3-6\"></path><path d=\"M2 9h20\"></path></svg>", "plus": "<svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\"><path d=\"M5 12h14\"></path><path d=\"M12 5v14\"></path></svg>", "chev": "<svg width=\"16\" height=\"16\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"var(--ter)\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m9 18 6-6-6-6\"></path></svg>", "brief": "<svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"var(--gold)\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z\"></path><path d=\"M20 3v4\"></path><path d=\"M22 5h-4\"></path><path d=\"M4 17v2\"></path><path d=\"M5 18H3\"></path></svg>", "crown": "<svg width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M11.562 3.266a.5.5 0 0 1 .876 0L15.39 8.87a1 1 0 0 0 1.516.294L21.183 5.5a.5.5 0 0 1 .798.519l-2.834 10.246a1 1 0 0 1-.956.734H5.81a1 1 0 0 1-.957-.734L2.02 6.02a.5.5 0 0 1 .798-.519l4.276 3.664a1 1 0 0 0 1.516-.294z\"></path><path d=\"M5 21h14\"></path></svg>", "chev2": "<svg width=\"16\" height=\"16\" viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"var(--ter)\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"m9 18 6-6-6-6\"></path></svg>", "pulse": "<svg viewBox=\"0 0 24 24\" aria-hidden=\"true\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\"><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3 2\"/></svg>"}
MAP = "M98 2h0M102 2h0M106 2h0M110 2h0M114 2h0M118 2h0M122 2h0M126 2h0M130 2h0M134 2h0M138 2h0M102 6h0M106 6h0M110 6h0M114 6h0M118 6h0M122 6h0M126 6h0M130 6h0M134 6h0M138 6h0M234 6h0M238 6h0M242 6h0M246 6h0M250 6h0M254 6h0M258 6h0M262 6h0M266 6h0M270 6h0M274 6h0M278 6h0M14 10h0M18 10h0M22 10h0M110 10h0M114 10h0M118 10h0M122 10h0M126 10h0M130 10h0M134 10h0M138 10h0M182 10h0M186 10h0M6 14h0M10 14h0M14 14h0M18 14h0M22 14h0M26 14h0M110 14h0M114 14h0M118 14h0M122 14h0M126 14h0M130 14h0M174 14h0M178 14h0M182 14h0M186 14h0M6 18h0M10 18h0M14 18h0M18 18h0M22 18h0M26 18h0M110 18h0M114 18h0M118 18h0M122 18h0M166 18h0M170 18h0M174 18h0M178 18h0M182 18h0M186 18h0M170 22h0M174 22h0M178 22h0M182 22h0M186 22h0M170 26h0M174 26h0M178 26h0M182 26h0M186 26h0M178 30h0M182 30h0M186 30h0M190 30h0M194 30h0M198 30h0M202 30h0M206 30h0M210 30h0M214 30h0M218 30h0M222 30h0M226 30h0M230 30h0M234 30h0M238 30h0M242 30h0M246 30h0M250 30h0M254 30h0M258 30h0M262 30h0M266 30h0M270 30h0M274 30h0M278 30h0M282 30h0M286 30h0M290 30h0M98 34h0M102 34h0M178 34h0M182 34h0M186 34h0M190 34h0M194 34h0M198 34h0M202 34h0M206 34h0M210 34h0M214 34h0M218 34h0M222 34h0M226 34h0M230 34h0M286 34h0M178 38h0M182 38h0M186 38h0M190 38h0M194 38h0M198 38h0M202 38h0M206 38h0M210 38h0M214 38h0M218 38h0M222 38h0M226 38h0M230 38h0M286 38h0M182 42h0M206 42h0M210 42h0M214 42h0M218 42h0M222 42h0M226 42h0M230 42h0M290 42h0M158 46h0M162 46h0M166 46h0M194 46h0M198 46h0M222 46h0M226 46h0M230 46h0M286 46h0M290 46h0M154 50h0M158 50h0M162 50h0M166 50h0M170 50h0M174 50h0M178 50h0M194 50h0M198 50h0M222 50h0M226 50h0M230 50h0M150 54h0M154 54h0M158 54h0M162 54h0M166 54h0M170 54h0M174 54h0M178 54h0M182 54h0M186 54h0M190 54h0M194 54h0M198 54h0M222 54h0M226 54h0M230 54h0M62 58h0M66 58h0M150 58h0M154 58h0M158 58h0M162 58h0M166 58h0M170 58h0M174 58h0M178 58h0M182 58h0M186 58h0M190 58h0M198 58h0M202 58h0M206 58h0M222 58h0M66 62h0M70 62h0M78 62h0M146 62h0M150 62h0M154 62h0M158 62h0M162 62h0M166 62h0M170 62h0M174 62h0M178 62h0M182 62h0M186 62h0M190 62h0M194 62h0M198 62h0M202 62h0M206 62h0M210 62h0M70 66h0M74 66h0M78 66h0M146 66h0M150 66h0M154 66h0M158 66h0M162 66h0M166 66h0M170 66h0M174 66h0M178 66h0M182 66h0M186 66h0M190 66h0M194 66h0M202 66h0M206 66h0M250 66h0M254 66h0M258 66h0M262 66h0M78 70h0M146 70h0M150 70h0M154 70h0M158 70h0M162 70h0M166 70h0M170 70h0M174 70h0M178 70h0M182 70h0M186 70h0M190 70h0M194 70h0M198 70h0M250 70h0M254 70h0M258 70h0M90 74h0M94 74h0M98 74h0M102 74h0M150 74h0M154 74h0M158 74h0M162 74h0M166 74h0M170 74h0M174 74h0M178 74h0M182 74h0M186 74h0M190 74h0M194 74h0M198 74h0M202 74h0M90 78h0M94 78h0M98 78h0M102 78h0M106 78h0M154 78h0M158 78h0M162 78h0M166 78h0M170 78h0M174 78h0M178 78h0M182 78h0M186 78h0M190 78h0M194 78h0M198 78h0M202 78h0M90 82h0M170 82h0M174 82h0M178 82h0M182 82h0M186 82h0M190 82h0M194 82h0M198 82h0M86 86h0M90 86h0M174 86h0M178 86h0M182 86h0M186 86h0M190 86h0M194 86h0M198 86h0M86 90h0M90 90h0M174 90h0M178 90h0M182 90h0M186 90h0M190 90h0M194 90h0M198 90h0M90 94h0M174 94h0M178 94h0M182 94h0M186 94h0M190 94h0M194 94h0M174 98h0M178 98h0M182 98h0M186 98h0M190 98h0M194 98h0M174 102h0M178 102h0M182 102h0M186 102h0M190 102h0M194 102h0M174 106h0M178 106h0M182 106h0M186 106h0M190 106h0M194 106h0M178 110h0M182 110h0M186 110h0M190 110h0M178 114h0M182 114h0M186 114h0M94 118h0M98 118h0M102 118h0M106 118h0M110 118h0M178 118h0M182 118h0M94 122h0M98 122h0M102 122h0M106 122h0M94 126h0M98 126h0M94 130h0M98 130h0M94 134h0M98 134h0M202 46h0M206 46h0M210 46h0M214 46h0M218 46h0M202 50h0M206 50h0M210 50h0M214 50h0M218 50h0M202 54h0M206 54h0M210 54h0M214 54h0M218 54h0M34 10h0M38 10h0M42 10h0M46 10h0M50 10h0M54 10h0M58 10h0M62 10h0M66 10h0M70 10h0M74 10h0M78 10h0M82 10h0M106 10h0M30 14h0M34 14h0M38 14h0M42 14h0M46 14h0M50 14h0M54 14h0M58 14h0M62 14h0M66 14h0M70 14h0M74 14h0M78 14h0M82 14h0M86 14h0M90 14h0M30 18h0M34 18h0M38 18h0M42 18h0M46 18h0M50 18h0M54 18h0M58 18h0M62 18h0M66 18h0M70 18h0M74 18h0M78 18h0M82 18h0M86 18h0M90 18h0M94 18h0M98 18h0M30 22h0M34 22h0M38 22h0M42 22h0M46 22h0M50 22h0M54 22h0M58 22h0M62 22h0M66 22h0M70 22h0M74 22h0M78 22h0M82 22h0M86 22h0M90 22h0M94 22h0M98 22h0M102 22h0M38 26h0M42 26h0M46 26h0M50 26h0M54 26h0M58 26h0M62 26h0M66 26h0M70 26h0M74 26h0M78 26h0M82 26h0M86 26h0M90 26h0M94 26h0M98 26h0M102 26h0M106 26h0M42 30h0M46 30h0M50 30h0M54 30h0M58 30h0M62 30h0M66 30h0M70 30h0M74 30h0M78 30h0M82 30h0M86 30h0M90 30h0M94 30h0M98 30h0M102 30h0M106 30h0M166 30h0M170 30h0M174 30h0M46 34h0M50 34h0M54 34h0M58 34h0M62 34h0M66 34h0M70 34h0M74 34h0M78 34h0M82 34h0M86 34h0M90 34h0M94 34h0M158 34h0M162 34h0M166 34h0M170 34h0M174 34h0M234 34h0M238 34h0M242 34h0M246 34h0M250 34h0M254 34h0M258 34h0M262 34h0M266 34h0M270 34h0M274 34h0M278 34h0M282 34h0M46 38h0M50 38h0M54 38h0M58 38h0M62 38h0M66 38h0M70 38h0M74 38h0M78 38h0M82 38h0M86 38h0M90 38h0M94 38h0M158 38h0M162 38h0M166 38h0M234 38h0M238 38h0M242 38h0M246 38h0M250 38h0M254 38h0M258 38h0M262 38h0M266 38h0M270 38h0M274 38h0M278 38h0M282 38h0M46 42h0M50 42h0M54 42h0M58 42h0M62 42h0M66 42h0M70 42h0M74 42h0M78 42h0M82 42h0M86 42h0M90 42h0M154 42h0M158 42h0M174 42h0M234 42h0M238 42h0M242 42h0M246 42h0M250 42h0M254 42h0M258 42h0M262 42h0M266 42h0M270 42h0M278 42h0M50 46h0M54 46h0M58 46h0M62 46h0M66 46h0M70 46h0M74 46h0M78 46h0M82 46h0M86 46h0M90 46h0M234 46h0M238 46h0M242 46h0M246 46h0M250 46h0M254 46h0M258 46h0M262 46h0M266 46h0M270 46h0M278 46h0M54 50h0M58 50h0M62 50h0M66 50h0M70 50h0M74 50h0M78 50h0M82 50h0M86 50h0M234 50h0M238 50h0M242 50h0M246 50h0M250 50h0M254 50h0M258 50h0M262 50h0M266 50h0M270 50h0M58 54h0M62 54h0M66 54h0M70 54h0M74 54h0M234 54h0M238 54h0M242 54h0M246 54h0M250 54h0M254 54h0M258 54h0M262 54h0M266 54h0M270 54h0M210 58h0M226 58h0M230 58h0M234 58h0M238 58h0M242 58h0M246 58h0M250 58h0M254 58h0M258 58h0M262 58h0M266 58h0M270 58h0M226 62h0M230 62h0M234 62h0M238 62h0M246 62h0M250 62h0M254 62h0M258 62h0M262 62h0M230 66h0M234 66h0M234 70h0M218 10h0M222 10h0M226 10h0M230 10h0M234 10h0M238 10h0M242 10h0M246 10h0M250 10h0M254 10h0M258 10h0M262 10h0M266 10h0M270 10h0M274 10h0M278 10h0M282 10h0M286 10h0M290 10h0M294 10h0M298 10h0M302 10h0M306 10h0M310 10h0M314 10h0M190 14h0M194 14h0M198 14h0M202 14h0M206 14h0M210 14h0M214 14h0M218 14h0M222 14h0M226 14h0M230 14h0M234 14h0M238 14h0M242 14h0M246 14h0M250 14h0M254 14h0M258 14h0M262 14h0M266 14h0M270 14h0M274 14h0M278 14h0M282 14h0M286 14h0M290 14h0M294 14h0M298 14h0M302 14h0M306 14h0M310 14h0M314 14h0M318 14h0M322 14h0M326 14h0M190 18h0M194 18h0M198 18h0M202 18h0M206 18h0M210 18h0M214 18h0M218 18h0M222 18h0M226 18h0M230 18h0M234 18h0M238 18h0M242 18h0M246 18h0M250 18h0M254 18h0M258 18h0M262 18h0M266 18h0M270 18h0M274 18h0M278 18h0M282 18h0M286 18h0M290 18h0M294 18h0M298 18h0M302 18h0M306 18h0M310 18h0M314 18h0M318 18h0M190 22h0M194 22h0M198 22h0M202 22h0M206 22h0M210 22h0M214 22h0M218 22h0M222 22h0M226 22h0M230 22h0M234 22h0M238 22h0M242 22h0M246 22h0M250 22h0M254 22h0M258 22h0M262 22h0M266 22h0M270 22h0M274 22h0M278 22h0M282 22h0M286 22h0M290 22h0M294 22h0M298 22h0M302 22h0M306 22h0M310 22h0M158 26h0M190 26h0M194 26h0M198 26h0M202 26h0M206 26h0M210 26h0M214 26h0M218 26h0M222 26h0M226 26h0M230 26h0M234 26h0M238 26h0M242 26h0M246 26h0M250 26h0M254 26h0M258 26h0M262 26h0M266 26h0M270 26h0M274 26h0M278 26h0M282 26h0M286 26h0M290 26h0M294 26h0M298 26h0M158 30h0M186 42h0M190 42h0M194 42h0M198 42h0M202 42h0M94 82h0M98 82h0M102 82h0M106 82h0M110 82h0M94 86h0M98 86h0M102 86h0M106 86h0M110 86h0M114 86h0M118 86h0M94 90h0M98 90h0M102 90h0M106 90h0M110 90h0M114 90h0M118 90h0M122 90h0M126 90h0M94 94h0M98 94h0M102 94h0M106 94h0M110 94h0M114 94h0M118 94h0M122 94h0M94 98h0M98 98h0M102 98h0M106 98h0M110 98h0M114 98h0M118 98h0M122 98h0M282 98h0M286 98h0M290 98h0M98 102h0M102 102h0M106 102h0M110 102h0M114 102h0M118 102h0M278 102h0M282 102h0M286 102h0M290 102h0M294 102h0M98 106h0M102 106h0M106 106h0M110 106h0M114 106h0M118 106h0M270 106h0M274 106h0M278 106h0M282 106h0M286 106h0M290 106h0M294 106h0M298 106h0M94 110h0M98 110h0M102 110h0M106 110h0M110 110h0M114 110h0M270 110h0M274 110h0M278 110h0M282 110h0M286 110h0M290 110h0M294 110h0M298 110h0M302 110h0M94 114h0M98 114h0M102 114h0M106 114h0M110 114h0M270 114h0M274 114h0M278 114h0M282 114h0M286 114h0M290 114h0M294 114h0M298 114h0M302 114h0M270 118h0M286 118h0M290 118h0M294 118h0M298 118h0M294 122h0M298 122h0"
REGIONS = (("usd", 28, 92, 34, 54), ("eur", 148, 180, 30, 50), ("gbp", 138, 148, 24, 36), ("try", 180, 198, 40, 50), ("aed", 202, 212, 58, 66))
ROWS = {
    "usd": ("currencies", "USD", "us", ("US dollar", "دلار آمریکا", "US-Dollar", "ABD doları")),
    "eur": ("currencies", "EUR", "eu", ("Euro", "یورو", "Euro", "Euro")),
    "aed": ("currencies", "AED", "ae", ("UAE dirham", "درهم امارات", "VAE-Dirham", "BAE dirhemi")),
    "gbp": ("currencies", "GBP", "gb", ("British pound", "پوند انگلیس", "Britisches Pfund", "İngiliz sterlini")),
    "try": ("currencies", "TRY", "tr", ("Turkish lira", "لیر ترکیه", "Türkische Lira", "Türk lirası")),
    "gram": ("gold", "18K", None, ("Gold 18k", "طلای ۱۸ عیار", "Gold 18 Karat", "18 ayar altın")),
    "emami": ("coins", "EMAMI", None, ("Emami coin", "سکه امامی", "Emami-Münze", "Emami sikkesi")),
    "btc": ("crypto", "BTC", None, ("Bitcoin", "بیت‌کوین", "Bitcoin", "Bitcoin")),
    "eth": ("crypto", "ETH", None, ("Ethereum", "اتریوم", "Ethereum", "Ethereum")),
}
GLYPHS = {"btc": "₿", "eth": "Ξ"}
CATEGORIES = (("currencies", ("Currencies", "ارزها", "Währungen", "Dövizler")), ("gold", ("Gold", "طلا", "Gold", "Altın")), ("coins", ("Coins", "سکه", "Münzen", "Sikkeler")), ("crypto", ("Crypto", "رمزارز", "Krypto", "Kripto")))
T = {
    "ask": ("Ask", "بپرس", "Fragen", "Sor"),
    "toman": ("toman", "تومان", "Toman", "toman"),
    "today": ("today", "امروز", "heute", "bugün"),
    "1W": ("1W", "۱ هفته", "1W", "1H"),
    "1M": ("1M", "۱ ماه", "1M", "1A"),
    "3M": ("3M", "۳ ماه", "3M", "3A"),
    "1Y": ("1Y", "۱ سال", "1J", "1Y"),
    "w1": ("this week", "این هفته", "diese Woche", "bu hafta"),
    "m1": ("this month", "این ماه", "diesen Monat", "bu ay"),
    "m3": ("past 3 months", "۳ ماه اخیر", "3 Monate", "3 ay"),
    "y1": ("past year", "یک سال اخیر", "1 Jahr", "1 yıl"),
    "high": ("High", "بالاترین", "Hoch", "En yüksek"),
    "low": ("Low", "پایین‌ترین", "Tief", "En düşük"),
    "example": ("Example data", "داده نمونه", "Beispieldaten", "Örnek veri"),
    "fav": ("Favourites", "علاقه‌مندی‌ها", "Favoriten", "Favoriler"),
    "edit": ("Edit", "ویرایش", "Bearbeiten", "Düzenle"),
    "pergram": ("Per gram", "هر گرم", "Je Gramm", "Gram başına"),
    "addfav": ("Add favourite", "افزودن علاقه‌مندی", "Favorit hinzufügen", "Favori ekle"),
    "seeall": ("See all", "دیدن همه", "Alle ansehen", "Tümünü gör"),
    "brief": ("Today's AI brief", "خلاصهٔ هوش مصنوعی امروز", "KI-Zusammenfassung von heute", "Bugünün yapay zekâ özeti"),
    "hidden": ("what moved it and what to watch", "چی تکونش داد و چی رو باید دید", "was ihn bewegt hat und worauf es ankommt", "neyin oynattığı ve neye bakılacağı"),
    "money": ("My money and next week", "پول من و هفتهٔ بعد", "Mein Geld und nächste Woche", "Param ve gelecek hafta"),
    "search": ("Search markets", "جستجوی بازارها", "Märkte suchen", "Piyasalarda ara"),
    "world": ("Today around the world", "امروز در جهان", "Heute rund um die Welt", "Bugün dünyada"),
    "map": ("Market map", "نقشهٔ بازار", "Marktkarte", "Piyasa haritası"),
    "up": ("up", "مثبت", "im Plus", "yükselen"),
    "down": ("down", "منفی", "im Minus", "düşen"),
    "mover": ("Top mover", "بیشترین تغییر", "Größte Bewegung", "En çok oynayan"),
    "all": ("All", "همه", "Alle", "Tümü"),
    "insights": ("Insights", "تحلیل", "Analysen", "Analizler"),
    "movers": ("Movers", "بیشترین تغییرها", "Bewegungen", "Hareketliler"),
    "tabtoday": ("Today", "امروز", "Heute", "Bugün"),
    "tabweek": ("This week", "این هفته", "Diese Woche", "Bu hafta"),
    "news": ("News moving prices", "خبرهای اثرگذار بر قیمت", "Nachrichten, die Preise bewegen", "Fiyatları oynatan haberler"),
    "nextweek": ("Next-week estimate", "برآورد هفتهٔ بعد", "Prognose für nächste Woche", "Gelecek hafta tahmini"),
    "convert": ("Convert", "تبدیل", "Umrechnen", "Çevir"),
    "swap": ("Swap", "جابه‌جا کردن", "Tauschen", "Yer değiştir"),
    "tomanname": ("Toman", "تومان", "Toman", "Toman"),
    "add": ("Add a price", "افزودن قیمت", "Preis hinzufügen", "Fiyat ekle"),
    "prices": ("Prices", "قیمت‌ها", "Preise", "Fiyatlar"),
    "markets": ("Markets", "بازارها", "Märkte", "Piyasalar"),
    "chart": ("US dollar price chart", "نمودار قیمت دلار آمریکا", "Preisdiagramm US-Dollar", "ABD doları grafiği"),
}
HEADLINES = {
    "up": ("Dollar is up today", "دلار امروز بالا رفته", "Der Dollar steigt heute", "Dolar bugün yükselişte"),
    "down": ("Dollar is down today", "دلار امروز پایین آمده", "Der Dollar fällt heute", "Dolar bugün düşüşte"),
    "steady": ("Dollar is steady today", "دلار امروز ثابت مانده", "Der Dollar ist heute stabil", "Dolar bugün sabit"),
}


def sample():
    base = {"usd": (265200, 0.9, 191000), "eur": (294800, 0.5, 236000), "aed": (72200, 0.6, 52000), "gbp": (341600, -0.3, 270000), "try": (7520, -0.8, 7900), "gram": (26136940, 0.4, 15400000), "emami": (261000000, 0.7, 160000000), "btc": (98400, 0.7, 61000), "eth": (600379000, 1.6, 420000000)}
    end = datetime.date(2026, 12, 15)
    data = {"updatedAt": "2026-12-15T12:00:00Z", "rates": {}, "history": {}}
    for code, (price, change, start) in base.items():
        points = []
        for i in range(364, 0, -1):
            f = 1 - i / 364
            points.append([(end - datetime.timedelta(days=i)).isoformat(), round(start * (price / start) ** f * (1 + 0.025 * math.sin(i / 7) * (1 - f) + 0.008 * math.sin(i / 2.3)))])
        points[-1][1] = round(price / (1 + change / 100))
        data["rates"][code] = {"buy": None, "sell": price, "price": None}
        data["history"][code] = points
    return data


def value(data, code):
    row = data["rates"][code]
    return row["sell"] if row.get("sell") is not None else row["price"]


def today(data):
    utc = datetime.datetime.strptime(data["updatedAt"], "%Y-%m-%dT%H:%M:%SZ")
    return utc + datetime.timedelta(hours=3, minutes=30)


def change(data, code, days=1):
    since = (today(data).date() - datetime.timedelta(days=days - 1)).isoformat()
    previous = [p for d, p in data["history"][code] if d < since]
    base = previous[-1] if previous else data["history"][code][0][1]
    return (value(data, code) - base) / base * 100


def amount(number, code):
    sign = "$" if rates.HERO[code] == "usd" else ""
    return spans([sign + rates.number(number, lang if lang == "fa" else "en") for lang in LANGS])


def percent(number, code=""):
    text = "%.1f%%" % abs(number)
    return spans([text.translate(FA_DIGITS).replace("%", "٪") + " " + code if lang == "fa" else text + " " + code for lang in LANGS])


def way(number):
    return "d" if round(number, 1) < 0 else "u" if round(number, 1) > 0 else "z"


def delta(number, code=""):
    return '<i class="p-d %s">%s %s</i>' % (way(number), {"d": "▼", "u": "▲", "z": "•"}[way(number)], percent(number, code))


def t(key):
    return spans(T[key])


def name(code):
    return spans(ROWS[code][3])


def icon(code):
    flag = ROWS[code][2]
    if flag:
        return '<img class="p-fl" src="img/flags/%s.png" alt="" width="128" height="128" loading="lazy">' % flag
    return '<span class="p-fl p-tile">%s</span>' % (GLYPHS.get(code) or ICONS["gold"])


def stamp(data, real):
    if not real:
        return t("example")
    moment = today(data)
    clock = "%02d:%02d" % (moment.hour, moment.minute)
    values = ["%s، %s" % (" ".join(rates.date(moment, lang).split()[:2]), clock.translate(FA_DIGITS)) if lang == "fa" else "%s, %s" % (" ".join(rates.date(moment, lang).split()[:2]), clock) for lang in LANGS]
    return '<time datetime="%s">%s (%s)</time>' % (data["updatedAt"], spans(values), spans(rates.LABELS["tehran"]))


def round_button(key, symbol):
    return '<span class="p-round">%s<span class="sr">%s</span></span>' % (ICONS[symbol], t(key))


def top(middle, bell=False):
    ask = '<span class="p-ask">%s<span>%s</span></span>' % (ICONS["ask"], t("ask"))
    return '<div class="p-top"><span class="p-round">%s</span>%s%s%s</div>' % (ICONS["user"], middle, '<span class="p-round">%s</span>' % ICONS["bell"] if bell else "", ask)


def title(key):
    return '<b class="p-title">%s</b>' % t(key)


def line(code, number, moved, sub=None, extra=""):
    return '<div class="p-row"%s>%s<span class="p-nm"><b>%s</b><span>%s</span></span><span class="p-pr"><b>%s</b>%s</span></div>' % (extra, icon(code), sub[0] if sub else name(code), sub[1] if sub else ROWS[code][1], amount(number, code), delta(moved))


def action(symbol, label, extra=""):
    return '<span class="p-row p-action%s"><span class="p-fl p-dash">%s</span><span>%s</span></span>' % (extra, ICONS[symbol], t(label))


def prices(data, real):
    moved = change(data, "usd")
    headline = HEADLINES["up" if round(moved, 1) > 0 else "down" if round(moved, 1) < 0 else "steady"]
    chips = "".join('<button type="button" data-p="%s" aria-pressed="%s">%s</button>' % (k, "true" if k == "1M" else "false", t(k)) for k in ("1W", "1M", "3M", "1Y"))
    words = "".join('<span class="pl" data-p="%s"%s>%s</span>' % (k, "" if k == "1M" else " hidden", t(w)) for k, w in (("1W", "w1"), ("1M", "m1"), ("3M", "m3"), ("1Y", "y1")))
    favourites = [line(code, value(data, code), change(data, code), (ROWS[code][1] if code != "gram" else name(code), name(code) if code != "gram" else t("pergram"))) for code in ("eur", "aed", "gram") if code in data["rates"]]
    return (top('<span class="p-grow"></span>', True)
            + '<div class="p-cur"><img class="p-fl" src="img/flags/us.png" alt="" width="128" height="128"><span>%s</span></div>' % name("usd")
            + '<div class="p-px"><b id="hcPx">%s</b><span>%s</span></div>' % (spans([rates.number(value(data, "usd"), lang if lang == "fa" else "en") for lang in LANGS]), t("toman"))
            + '<div class="p-line"><span class="p-chip"><bdi id="hcPct"></bdi> · <bdi id="hcAbs"></bdi> %s</span></div><p class="p-age">%s%s</p>' % (words, ICONS["pulse"], stamp(data, real))
            + '<div class="p-chart" id="hcCh" tabindex="0" role="group" aria-labelledby="hcCap hcSay" dir="ltr"><svg viewBox="0 0 440 200" aria-hidden="true"><defs><linearGradient id="hcg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="currentColor" stop-opacity=".6"/><stop offset=".55" stop-color="currentColor" stop-opacity=".22"/><stop offset=".93" stop-color="currentColor" stop-opacity="0"/></linearGradient></defs><path class="p-grid" d="M0 126H440M0 98H440M0 70H440"/><path id="hcAr" fill="url(#hcg)"/><path class="p-ln" id="hcLn" pathLength="1"/><path class="p-cl" id="hcCl" hidden/><circle class="p-pulse-dot" id="hcPulse" r="4"/><circle class="p-dot" id="hcDot" r="4"/></svg>'
            + "".join('<span class="p-mark" id="hc%s"><i></i><span>%s <b></b></span></span>' % (k.title(), t(k)) for k in ("high", "low"))
            + '<div class="p-tip" id="hcTip" hidden></div></div><div class="p-days" id="hcAx" dir="ltr" aria-hidden="true"><span></span><span></span><span></span></div>'
            + '<div class="p-per" role="group" aria-labelledby="hcCap">%s</div>' % chips
            + '<div class="p-card p-fav"><div class="p-head"><b>%s</b><span>%s</span></div>%s%s<button type="button" class="p-see" data-go="markets">%s %s %s</button></div>' % (t("fav"), t("edit"), "".join(favourites), action("plus", "addfav"), t("seeall"), spans([rates.number(len(data["rates"]), lang if lang == "fa" else "en") for lang in LANGS]), ICONS["chev"])
            + '<div class="p-card"><a class="p-brief" href="/pro">%s<span class="p-nm"><b>%s</b><span>%s <em>%s</em></span></span><i class="p-tag">Pro</i></a><a class="p-row p-money" href="/pro"><span class="p-fl p-tile">%s</span><span>%s</span>%s</a></div>' % (ICONS["brief"], t("brief"), spans(headline), t("hidden"), ICONS["crown"], t("money"), ICONS["chev2"]))


def world(data, real):
    moves = {code: change(data, code) for code in data["rates"]}
    groups = {"n": [], "u": [], "d": [], "z": []}
    for segment in MAP.split("M")[1:]:
        x, y = (float(v) for v in segment.split("h")[0].split()[:2])
        code = next((c for c, x1, x2, y1, y2 in REGIONS if x1 <= x <= x2 and y1 <= y <= y2 and c in moves), None)
        groups[way(moves[code]) if code else "n"].append("M" + segment)
    paths = "".join('<path class="m-%s" d="%s"/>' % (k, "".join(v)) for k, v in groups.items() if v)
    rising = sum(1 for v in moves.values() if way(v) == "u")
    best = max(moves, key=lambda c: abs(moves[c]))
    count = lambda n: spans([rates.number(n, lang if lang == "fa" else "en") for lang in LANGS])
    stat = lambda cls, number, label: '<span class="%s"><b>%s</b><span>%s</span></span>' % (cls, number, label)
    return ('<div class="p-card p-world"><div class="p-head"><b>%s</b><span>%s ›</span></div><p class="p-age">%s%s</p><svg class="p-map" viewBox="0 0 330 144" aria-hidden="true">%s</svg><div class="p-stats">%s%s%s</div></div>'
            % (t("world"), t("map"), ICONS["pulse"], stamp(data, real), paths, stat("u", count(rising), t("up")), stat("d", count(sum(1 for v in moves.values() if way(v) == "d")), t("down")), stat(way(moves[best]), "<bdi>%s</bdi> <bdi>%s%s</bdi>" % (ROWS[best][1], "−" if way(moves[best]) == "d" else "+", percent(moves[best])), t("mover"))))


def markets(data, real):
    present = [(key, label, [c for c in data["rates"] if ROWS[c][0] == key]) for key, label in CATEGORIES]
    present = [p for p in present if p[2]]
    order = list(ROWS)
    chips = '<button type="button" data-cat="" aria-pressed="true">%s</button>' % t("all") + "".join('<button type="button" data-cat="%s" aria-pressed="false">%s</button>' % (k, spans(label)) for k, label, _ in present)
    cards = "".join('<div class="p-card p-list" data-cat="%s"><p>%s</p>%s</div>' % (k, spans(label), "".join(line(c, value(data, c), change(data, c)) for c in sorted(codes, key=order.index))) for k, label, codes in present)
    search = '<label class="p-search"><span class="sr">%s</span><input id="hcFind" type="search" autocomplete="off"><span class="p-ph" aria-hidden="true">%s</span></label>' % (t("search"), t("search"))
    return top(search) + world(data, real) + '<div class="p-filter" id="hcFilter">%s</div>' % chips + cards


def movers(data, days):
    codes = sorted(data["rates"], key=lambda c: -abs(change(data, c, days)))[:8]
    return "".join('<span>%s<b>%s</b>%s</span>' % (icon(c), name(c) if c == "gram" else ROWS[c][1], delta(change(data, c, days))) for c in codes)


def insights(data, real):
    moved = change(data, "usd")
    headline = HEADLINES["up" if round(moved, 1) > 0 else "down" if round(moved, 1) < 0 else "steady"]
    others = "".join(delta(change(data, c), ROWS[c][1]) for c in ("gram", "eur") if c in data["rates"])
    return (top(title("insights"))
            + '<div class="p-gold"><div class="p-head"><span>%s</span><em>AI</em></div><b>%s</b><div>%s</div></div><p class="p-age">%s%s</p>' % (t("brief"), spans(headline), others, ICONS["pulse"], stamp(data, real))
            + '<div class="p-card p-movers"><p>%s ›</p><div class="p-seg"><button type="button" data-range="1" aria-pressed="true">%s</button><button type="button" data-range="7" aria-pressed="false">%s</button></div><div class="p-mv" data-range="1">%s</div><div class="p-mv" data-range="7" hidden>%s</div></div>' % (t("movers"), t("tabtoday"), t("tabweek"), movers(data, 1), movers(data, 7))
            + '<div class="p-card"><a class="p-row p-money" href="/pro"><span>%s</span><i class="p-tag">Pro</i></a><a class="p-row p-money" href="/pro"><span>%s</span><i class="p-tag">Pro</i></a></div>' % (t("news"), t("nextweek")))


def convert(data, real):
    usd = value(data, "usd")
    toman = '<span class="p-unit">%s</span>' % t("toman")
    head = lambda flag, label: '<span class="p-side"><img class="p-fl" src="img/flags/%s.png" alt="" width="128" height="128" loading="lazy"><span>%s</span></span>' % (flag, label)
    rows = "".join('<div class="p-row" data-rate="%s">%s<span class="p-nm"><b>%s</b>%s</span><span class="p-pr"><b></b></span></div>' % (value(data, c), icon(c), name(c), "<span>%s</span>" % t("pergram") if c == "gram" else "") for c in ("eur", "aed", "gram") if c in data["rates"])
    return (top(title("convert"))
            + '<div class="p-conv" id="hcConv" data-usd="%s"><label class="p-card p-amt">%s<span class="p-val"><input id="hcAmt" type="text" inputmode="decimal" autocomplete="off" dir="ltr" value="100000000"><span class="p-unit" data-u="toman">%s</span><span class="p-unit" data-u="usd" hidden>USD</span></span></label>' % (usd, '<span class="p-from" data-u="toman">%s</span><span class="p-from" data-u="usd" hidden>%s</span>' % (head("ir", t("tomanname")), head("us", "USD")), t("toman"))
            + '<button type="button" class="p-swap" id="hcSwap">⇅<span class="sr">%s</span></button>' % t("swap")
            + '<div class="p-card p-amt">%s<span class="p-val"><output id="hcOutput" dir="ltr"></output><span class="p-unit" data-u="toman">USD</span><span class="p-unit" data-u="usd" hidden>%s</span></span></div></div>' % ('<span class="p-from" data-u="toman">%s</span><span class="p-from" data-u="usd" hidden>%s</span>' % (head("us", "USD"), head("ir", t("tomanname"))), t("toman"))
            + '<p class="p-age p-rate"><bdi>1 USD = %s</bdi> %s · %s%s</p>' % (spans([rates.number(usd, lang if lang == "fa" else "en") for lang in LANGS]), t("toman"), ICONS["pulse"], stamp(data, real))
            + '<div class="p-quick" dir="ltr">%s</div>' % "".join('<button type="button" data-v="%d">%s</button>' % (v, spans([rates.number(v, lang if lang == "fa" else "en") for lang in LANGS])) for v in (1000000, 5000000, 10000000, 50000000, 100000000, 500000000))
            + '<div class="p-card p-outs">%s</div>' % rows
            + '<div class="p-card">%s</div>' % action("plus", "add"))


def status():
    return '<div class="p-status" aria-hidden="true" dir="ltr"><span>9:41</span><span>%s%s%s</span></div>' % (ICONS["sig"], ICONS["wifi"], ICONS["batt"])


def tab_bar(current):
    return "".join('<button type="button" data-v="%s" aria-pressed="%s">%s<span>%s</span></button>' % (key, "true" if key == current else "false", ICONS[key], t(key)) for key in ("prices", "markets", "insights", "convert"))


def side(data, key):
    real = data is not None
    data = data or sample()
    view = {"markets": markets, "insights": insights}[key](data, real)
    screen = '<div class="live" aria-hidden="true" inert>%s<div class="p-v p-%s-v">%s</div><div class="p-tabs">%s</div><span class="p-home"></span></div>' % (status(), key, view, tab_bar(key))
    return re.sub(r' id="[^"]*"', "", screen)


def watch(data):
    data = data or sample()
    moved = change(data, "usd", 30)
    values = [p for _, p in data["history"]["usd"][-30:]] + [value(data, "usd")]
    low, span = min(values), (max(values) - min(values)) or 1
    line = " ".join("%.1f,%.1f" % (i * 260 / (len(values) - 1), 66 - (v - low) * 60 / span) for i, v in enumerate(values))
    moment = today(data)
    clock = "%02d:%02d" % (moment.hour, moment.minute)
    price = spans([rates.number(value(data, "usd"), lang if lang == "fa" else "en") for lang in LANGS])
    return ('<span class="wcase"><span class="sr">%s</span><span class="wface" aria-hidden="true" dir="ltr"><span class="w-top"><bdi>%s</bdi><span><img class="w-fl" src="img/flags/us.png" alt="" width="128" height="128">USD</span></span><span class="w-px"><b>%s</b>%s</span><span class="w-chg">%s</span><svg viewBox="0 0 260 72"><polyline points="%s"/></svg><span class="w-per"><span><bdi>%s</bdi></span><span class="on"><bdi>%s</bdi></span><span><bdi>%s</bdi></span></span></span></span>'
            % (spans(("Gheymat AI on Apple Watch", "قیمت روی اپل واچ", "Gheymat AI auf der Apple Watch", "Apple Watch'ta Gheymat AI")), spans([clock.translate(FA_DIGITS) if lang == "fa" else clock for lang in LANGS]), price, t("toman"), delta(moved), line, t("1W"), t("1M"), t("1Y")))


def card(data):
    real = data is not None
    data = data or sample()
    now = today(data).date().isoformat()
    series = [[d, p] for d, p in data["history"]["usd"] if d < now] + [[now, value(data, "usd")]]
    views = (("prices", prices), ("markets", markets), ("insights", insights), ("convert", convert))
    body = "".join('<div class="p-v p-%s-v" data-v="%s"%s>%s</div>' % (key, key, "" if key == "prices" else " hidden", make(data, real)) for key, make in views)
    return ('<div class="live" id="hc" tabindex="0" role="region" aria-label="Scrollable prices screen preview" data-series="%s">%s%s<div class="p-tabs">%s</div><span class="p-home" aria-hidden="true"></span><span class="sr" id="hcCap">%s</span><span class="sr" id="hcSay" aria-live="polite"></span></div>'
            % (html.escape(json.dumps(series, separators=(",", ":"))), status(), body, tab_bar("prices"), t("chart")))
