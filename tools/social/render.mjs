import { chromium } from 'playwright-core'
import { spawn, execFileSync } from 'node:child_process'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const OUT = 'dist-social'
mkdirSync(OUT, { recursive: true })
const all = JSON.parse(readFileSync('tools/social/scenes.json'))
const posts = process.env.ONLY ? all.filter((p) => p.id === process.env.ONLY) : all
process.on('unhandledRejection', (e) => { console.log(e); process.exit(1) })
const browser = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] })
const open = async (height) => {
  const page = await browser.newPage({ viewport: { width: 1080, height } })
  page.on('pageerror', (e) => { console.error(e); process.exit(1) })
  await page.goto(pathToFileURL('tools/social/post.html').href)
  await page.evaluate(() => document.fonts.load('900 90px Vaz').then(() => document.fonts.load('600 40px Lex')).then(() => document.fonts.ready))
  return page
}
const reel = await open(1920)
const card = await open(1350)
const shot = (page, t) => page.evaluate((x) => draw(x), t).then(() => page.screenshot({ type: 'jpeg', quality: 93 }))
for (const post of posts) {
  if (post.kind === 'reel') {
    const length = await reel.evaluate((p) => boot(p), post)
    writeFileSync(`${OUT}/story-${post.id}.jpg`, await shot(reel, 1.6))
    let t = 0
    for (const [i, beat] of post.beats.entries()) {
      const d = beat.d || 2.6
      writeFileSync(`${OUT}/check-${post.id}-${i}.jpg`, await shot(reel, t + d * 0.85))
      t += d
    }
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '30', '-i', '-', '-i', `tools/social/music-${all.indexOf(post) % 3}.m4a`,
      '-map', '0:v', '-map', '1:a', '-af', `apad,afade=t=out:st=${length - 1}:d=1`, '-t', String(length), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', `${OUT}/reel-${post.id}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] })
    const done = new Promise((r) => ff.on('close', r))
    for (let f = 0; f < Math.round(length * 30); f++) if (!ff.stdin.write(await shot(reel, f / 30))) await new Promise((r) => ff.stdin.once('drain', r))
    ff.stdin.end()
    if (await done) process.exit(1)
    console.log(post.id, length.toFixed(1), execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration,size', '-of', 'csv=p=0', `${OUT}/reel-${post.id}.mp4`]).toString().trim())
  } else {
    for (const [i, slide] of post.slides.entries()) {
      for (const [page, kind] of [[card, 'post'], [reel, 'story']]) {
        if (kind === 'story' && i) continue
        await page.evaluate((p) => boot(p), { beats: [{ ...slide, d: 1 }], dots: kind === 'post' && post.slides.length > 1 ? i + 1 : 0 })
        writeFileSync(`${OUT}/${kind}-${post.id}${kind === 'post' && post.slides.length > 1 ? `-${i + 1}` : ''}.jpg`, await shot(page, 0.95))
      }
    }
    console.log(post.id, post.slides.length)
  }
}
await browser.close()
