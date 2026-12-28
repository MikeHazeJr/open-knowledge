// Development build only. Leave the shared build and contracts untouched.
import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import Ajv from 'ajv/dist/2020.js';
import standalone from 'ajv/dist/standalone/index.js';
import addFormats from 'ajv-formats';
import { build } from 'esbuild';

process.chdir(fileURLToPath(new URL('.', import.meta.url)));
mkdirSync('dist', { recursive: true });
const schema = JSON.parse(readFileSync('../schemas/learner.schema.json', 'utf8'));
const ajv = new Ajv({ strict: true, ownProperties: true, code: { source: true } });
addFormats(ajv);
ajv.addSchema(schema);
writeFileSync('dist/learner.cjs', standalone(ajv, {
  learner: schema.$id, target: schema.$id + '#/$defs/target', instant: schema.$id + '#/$defs/instant',
}));
// Only generated inspection copies go here. The M1 editions helper always
// writes to a fresh directory, never to the inputs or the author's workspace.
execFileSync('python3', ['-m', 'studio.fixture'], { cwd: '..' });
for (const file of ['index.html', 'style.css', 'interval.svg', 'roots.svg']) copyFileSync(file, 'dist/preview/' + file);
await build({
  entryPoints: ['preview.mjs'], bundle: true, format: 'iife', target: 'es2022',
  outfile: 'dist/preview/studio.js', legalComments: 'inline',
});
// Retain the MIT notices with the generated local preview. Test tooling and
// source packages stay outside the preview and the repository.
const notices = ['ajv/LICENSE', 'fast-deep-equal/LICENSE', 'esbuild/LICENSE.md'].map(path =>
  path.split('/')[0] + '\n\n' + readFileSync('node_modules/' + path, 'utf8'));
writeFileSync('dist/preview/third-party-notices.txt', notices.join('\n\n'));

// The reviewed host can embed one local bundle without runtime imports,
// remote assets, globals on window or an eval permission. Scope the styles
// and inline the two original illustrations in Studio's shadow tree.
const css = await build({
  entryPoints: ['style.css'], bundle: true, write: false, loader: { '.svg': 'dataurl' },
});
await build({
  stdin: {
    contents: `import {readerStudio} from './reader.mjs';
      import {mountActivity} from '../activities/index.mjs';
      export const options = () => readerStudio({mountActivity, style: ${JSON.stringify(css.outputFiles[0].text)}});`,
    resolveDir: process.cwd(),
  },
  bundle: true, format: 'iife', globalName: 'StudioGuest', target: 'es2022',
  outfile: 'dist/guest.js', minify: true, legalComments: 'inline',
});
