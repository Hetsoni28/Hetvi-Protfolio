import fs from 'fs'; import { build } from 'esbuild'; import { page } from './src/page.mjs'
// node build.mjs            -> the page for the preview
// node build.mjs final URL  -> with the resume file and the picture for shared links
const [, , mode, base] = process.argv, o = mode === 'final' ? { pdf: 'Hetvi-Prajapati-Resume.pdf', base } : {}, out = process.env.OUT || 'dist'
await build({ entryPoints: ['src/main.js'], bundle: true, minify: true, format: 'esm', outfile: out + '/app.js', loader: { '.json': 'json' }, target: 'es2021' })
const font = ['font/anek-latin.woff2', '/home/claude/gh/gf/node_modules/@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2'].find(f => fs.existsSync(f)), f = fs.readFileSync(font).toString('base64')
fs.writeFileSync(out + '/style.css', `@font-face{font-family:Anek;src:url(data:font/woff2;base64,${f}) format("woff2");font-weight:100 800;font-stretch:75% 125%;font-display:swap}` + fs.readFileSync('src/style.css', 'utf8')); fs.writeFileSync(out + '/index.html', page(o)); console.log('built', out)
