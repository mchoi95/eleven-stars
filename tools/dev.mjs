import esbuild from 'esbuild'
const prod = process.argv.includes('prod')
await esbuild.build({ entryPoints: ['src/main.js'], bundle: true, outfile: 'public/game.js', format: 'esm', minify: prod, sourcemap: false, loader: { '.json': 'json' }, target: ['es2022', 'safari16'], define: { __DEV__: prod ? 'false' : 'true' }, logLevel: 'warning' })
