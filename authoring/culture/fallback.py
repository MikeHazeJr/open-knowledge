"""Native disclosures for the private shelf when JavaScript is absent or blocked."""

from html import escape


def _work(row, lang, ui, observed):
    """Use the interactive view's exact, already pinned edition and evidence."""
    ed, note, evidence = row["edition"], row["note"], row["evidence"]
    pt = lang == "pt-BR"
    title = escape(row["label"][lang].split(" — ")[0])
    form = ui["singleScore" if row["kind"] == "score" else row["kind"]]
    edition = ui["object" if row["kind"] == "print" else "edition"]
    name_lang = "pt" if row["kind"] == "stories" else lang
    catalog_lang = "pt" if row["kind"] == "stories" else "en"
    route = escape(f'{lang}/{row["work"]}/{ed["id"]}')
    topic = row["topics"][lang]
    excerpt = "".join(escape(run) if isinstance(run, str) else f'<mark>{escape(run["term"])}</mark>'
                      for run in topic["text"])

    def pair(key, text, language=lang):
        return f'<div><dt>{ui[key]}</dt><dd lang="{language}">{escape(text)}</dd></div>'

    def external(key, url):
        return (f'<a href="{escape(url)}" target="_blank" rel="noreferrer noopener" '
                f'aria-label="{ui[key]} · {title}" aria-describedby="{route}-away">{ui[key]}</a>')

    return f"""<details>
<summary id="{route}"><strong lang="{name_lang}">{title}</strong>
<span>{escape(row['creator'])} · {form} · {ui[ed['language']]}</span></summary>
<h3>{edition}</h3><p>{escape(note['issueBR'] if pt else ed['issue'])}</p>
<dl>{pair('original', ed['title'], catalog_lang)}{pair('source', ui[ed['language']])}
{pair('institution', ed['institution'], 'en')}
{pair('code', ed['identifier'])}{pair('ids', row['work'] + ' · ' + ed['id'])}</dl>
<h3>{ui['rights']}</h3><p class="blocked">{ui['limits']}</p>
<dl class="territories">{pair('us', ui['pending'])}{pair('br', ui['pending'])}
{pair('elsewhere', ui['other'])}</dl>
<p>{escape(note['limitsBR'] if pt else evidence['limits'])}</p>
<p class="check">{ui['indexed' if evidence['access'] == 'indexed-record' else 'captured']}</p>
<dl>{pair('stamp', observed)}{pair('locate', note['locatorBR'] if pt else evidence['locator'])}
{pair('credit', ed['credit'], 'en')}{pair('alternative', row['alternativeNeeded'][lang])}</dl>
<small id="{route}-away">{ui['tab']} · {ui['network']}</small>
<div class="links">{external('view', ed['url'])}{external('record', evidence['record'])}
{external('policy', evidence['policy'])}</div>
<div class="related"><span class="tag">{ui['concept']}</span>
<h3 id="{route}/{escape(row['connection']['target'])}" tabindex="-1">{escape(topic['name'])}</h3>
<p>{escape(row['connection']['why'][lang])}</p>
<h4>{escape(topic['title'])}</h4><p>{excerpt}</p>
<small>{ui['revision']} {topic['sourceRevision']} · {ui['version']} {topic['revision']}</small></div>
<a class="back" href="#{route}">{ui['backWork']}</a></details>"""


def static_shelf(data, labels):
    """Render real content before enhancement. No second catalog or script dependency."""
    sections = []
    for lang, other, switch in (("en", "pt-BR", "Português do Brasil"), ("pt-BR", "en", "English")):
        ui = {key: escape(value) for key, value in labels[lang].items()}
        works = "".join(_work(row, lang, ui, data["observed"]) for row in data["works"])
        sections.append(f"""<section lang="{lang}" aria-labelledby="{lang}">
<div class="plain-heading"><h2 id="{lang}" tabindex="-1">{ui['name']}</h2>
<a lang="{other}" href="#{other}">{switch}</a></div>
<p class="private">{ui['private']}</p><p>{ui['notice']}</p><small>{ui['draft']}</small>
{works}</section>""")
    return '<main class="wrap plain"><h1 class="brand">Open Knowledge</h1>' + "".join(sections) + "</main>"
