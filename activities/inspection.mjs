// Shared, offline inspection shell. Only fixed, import-free modules and
// local styles enter the hashed elements. A catalog never supplies code.
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { gzipSync } from 'node:zlib'
import { html } from './html.mjs'
import { languageFor } from './strings.mjs'

const asset = path => readFileSync(new URL(path, import.meta.url), 'utf8')
const hash = value => createHash('sha256').update(value).digest('base64')
export const editions = {
  en: ['index.html', 'English', 'ltr'],
  'pt-BR': ['pt-BR.html', 'Português do Brasil', 'ltr'],
  ar: ['ar.html', 'العربية', 'rtl'],
}
export const paired = { en: 'pt-BR', 'pt-BR': 'en' }

export function inspection(styles, controllers, bind) {
  const style = styles.map(asset).join('').replace(/^ +/gm, '')
  const script = [...controllers.map(asset), 'const attachLab = ' + bind, asset('preview-controls.mjs')]
    .join('\n').replace(/^ +/gm, '')
  if (/<\/script/i.test(script) || /<\/style/i.test(style)) throw new Error('Unexpected embedded closing tag')
  return function shell(locale, title, body, interactive, alternate = '') {
    const other = paired[locale]
    const companion = other && alternate
      ? html`<template data-edition="${other}">${gzipSync(alternate, { level: 9 }).toString('base64')}</template>` : ''
    const { lang } = languageFor(locale)
    const rules = "default-src 'none'; base-uri 'none'; form-action 'none'; style-src 'sha256-" + hash(style) + "'"
      + (interactive ? "; script-src 'sha256-" + hash(script) + "'" : '')
    const start = html`<!doctype html>
<html lang="${locale}" dir="${editions[locale][2]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="${rules}">
<title lang="${lang}">Open Knowledge · ${title}</title>`
    return String(start) + '<style>' + style + '</style></head><body>' + String(body) + companion
      + (interactive ? '<script type="module">' + script + '</script>' : '') + '</body></html>\n'
  }
}
