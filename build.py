#!/usr/bin/env python3
"""Generate epubtoaudiobook.online static pages. One keyword per page, unique copy."""
import json, os, html

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://epubtoaudiobook.online"
NAV = [("EPUB", "/epub-to-audiobook/"), ("Ebook", "/ebook-to-audiobook/"), ("PDF", "/pdf-to-audiobook/"),
       ("Text", "/text-to-audiobook/"), ("Maker", "/audiobook-maker/"),
       ("Generator", "/ai-audiobook-generator/"), ("MP3", "/epub-to-mp3/"),
       ("TXT", "/txt-to-audiobook/"), ("Book", "/book-to-audiobook/"),
       ("PDF Audio", "/pdf-to-audio/"), ("Cleanup", "/pronunciation-dictionary/"), ("KDP Royalty", "/kdp-royalty-calculator/"),
       ("Pricing", "/pricing/")]

VOICES = [("af_heart", "Heart — warm American female (default)"),
          ("af_bella", "Bella — bright American female"),
          ("af_nicole", "Nicole — soft American female"),
          ("am_michael", "Michael — American male"),
          ("am_fenrir", "Fenrir — deep American male"),
          ("bf_emma", "Emma — British female"),
          ("bm_george", "George — British male"),
          ("bf_isabella", "Isabella — British female")]

def tool_box(accept_hint):
    opts = "".join(f'<option value="{v}">{html.escape(n)}</option>' for v, n in VOICES)
    return f"""
<section class="tool" id="tool">
  <div class="drop" id="drop">
    <p style="font-size:19px;color:var(--ink)"><strong>Drop your {accept_hint} here</strong></p>
    <p>EPUB, PDF or TXT · start free, no sign-in · Pro removes the character cap</p>
    <button class="btn" id="browse" type="button">Choose file</button>
    <input type="file" id="file" accept=".epub,.pdf,.txt,.md" hidden>
    <p class="small">or <a href="#" id="paste-toggle" onclick="return false">paste text</a> ·
    <a href="#" id="sample" onclick="return false">try a sample chapter</a></p>
  </div>
  <div id="paste-box" style="display:none;margin-top:14px">
    <textarea id="paste-text" placeholder="Paste your text here. Start lines with “Chapter 1”, “Chapter 2”… to split chapters automatically."></textarea>
    <div class="row"><button class="btn small" id="paste-use" type="button">Use this text</button></div>
  </div>
  <div class="row">
    <label>Voice <select id="voice">{opts}</select></label>
    <label>Speed <input type="range" id="speed" min="0.8" max="1.3" step="0.05" value="1">
    <span id="speed-val">1.00×</span></label>
  </div>
  <div class="chapters" id="chapters">
    <p id="book-meta" class="small"></p>
    <div id="chapter-list"></div>
  </div>
  <div class="row">
    <button class="btn" id="generate" type="button">Generate audiobook</button>
    <button class="btn ghost" id="m4b" type="button" disabled>Export M4B with chapters</button>
  </div>
  <div class="progress" id="progress"><div class="bar"><i id="bar-fill"></i></div></div>
  <p class="status" id="status">Free plan: standard speed, up to 150,000 characters per conversion. Pro removes the cap for whole books.</p>
</section>
<div class="trust"><span>✓ Start free — no account</span><span>✓ Real chapters, WAV + M4B</span><span>✓ 4 core voices free · all 8 voices with Pro</span><span>✓ Pro: no character cap</span></div>
<script>document.getElementById('speed').addEventListener('input',e=>document.getElementById('speed-val').textContent=(+e.target.value).toFixed(2)+'×');</script>
"""

def faq_html(faqs):
    items = "".join(f"<details><summary>{html.escape(q)}</summary><p>{a}</p></details>" for q, a in faqs)
    return f"<h2>Frequently asked questions</h2>{items}"

def page(slug, title, desc, h1, lede, accept, body, faqs, schema_type="WebApplication", tool_html=None):
    url = DOMAIN + ("/" if slug == "" else f"/{slug}/")
    nav = "".join(f'<a href="{u}">{n}</a>' for n, u in NAV)
    schema = {
        "@context": "https://schema.org", "@type": schema_type,
        "name": title, "url": url, "description": desc,
        "applicationCategory": "MultimediaApplication", "operatingSystem": "Any (web browser)",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    faq_schema = {"@context": "https://schema.org", "@type": "FAQPage",
                  "mainEntity": [{"@type": "Question", "name": q,
                                  "acceptedAnswer": {"@type": "Answer", "text": a.replace("<strong>", "").replace("</strong>", "")}}
                                 for q, a in faqs]}
    doc = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:type" content="website">
<link rel="stylesheet" href="/assets/style.css?v=20261231">
<script type="application/ld+json">{json.dumps(schema)}</script>
<script type="application/ld+json">{json.dumps(faq_schema)}</script>
</head><body>
<header><div class="wrap nav">
<a class="logo" href="/">EPUB<span>to</span>Audiobook</a>
<span class="badge" id="plan-badge">Free · no sign-in</span>
<nav>{nav}</nav><span id="auth-slot"></span>
</div></header>
<main class="wrap">
<h1>{h1}</h1>
<p class="lede">{lede}</p>
{tool_html if tool_html is not None else tool_box(accept)}
{body}
{faq_html(faqs)}
</main>
<footer><div class="wrap cols">
<div><strong>EPUBtoAudiobook</strong><p class="small">Turn books you own into audiobooks<br>you can listen to anywhere.</p></div>
<div><strong>Tools</strong>{''.join(f'<a href="{u}">{n}</a>' for n,u in NAV)}</div>
<div><strong>Company &amp; Support</strong><a href="/pricing/">Pricing</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a><p>Support email: <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--></p></div>
</div><div class="wrap small">Only convert books you own or have the right to use. DRM-protected files are not supported and we do not remove DRM.</div></footer>
<script src="/assets/app.js?v=20261231" defer></script><script src="/assets/account.js?v=20261231" defer></script>
</body></html>"""
    path = os.path.join(ROOT, slug, "index.html") if slug else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(doc)
    return url

PRICING_CARDS = """
<div class="price-grid">
<div class="price"><h3>Free</h3><div class="amt">$0 USD</div><p class="small">start listening today</p>
<ul><li>Up to 150,000 characters per conversion</li><li>Standard generation speed</li><li>4 core voices, speed control</li><li>One book at a time, chapter by chapter</li><li>Chapter WAV + basic M4B export</li><li>Personal use</li></ul>
<a class="btn" href="#tool">Start converting</a></div>
<div class="price"><h3>Pro Monthly</h3><div class="amt">$4.99 USD per month</div><p class="small">whole books, no character cap</p>
<ul><li>Everything in Free, without the character cap</li><li>All 8 voices unlocked</li><li>Chapter WAV + M4B export</li><li>Commercial use included</li></ul>
<button class="btn" data-buy="monthly">Upgrade to Pro</button></div>
<div class="price best"><span class="tag">Best value</span><h3>Pro Yearly</h3><div class="amt">$39 USD per year</div><p class="small">about $3.25/month · two months free</p>
<ul><li>Everything in Pro Monthly</li><li>Two months free versus monthly</li><li>Best price for weekly converters</li></ul>
<button class="btn" data-buy="yearly">Upgrade to Pro Yearly</button></div>
</div>
<p data-pay-note><strong>Subscription terms:</strong> Pro Monthly costs $4.99 USD per month and Pro Yearly costs $39 USD per year. Your subscription auto-renews at the same price at the end of each billing period until you cancel. To cancel, email <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--> with subject "Cancel Pro" at least 24 hours before renewal; access continues to the end of the paid period and no further charge is made. 14-day full refund. Secure checkout by Waffo.</p>
<p><strong>Questions or support?</strong> Contact us at <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--> — we reply by email.</p>
<h2>Compare plans</h2>
<table><tr><th></th><th>Free</th><th>Pro</th></tr>
<tr><td>Characters per conversion</td><td>150,000</td><td>No cap — whole books</td></tr>
<tr><td>Speed</td><td>Standard</td><td>Standard</td></tr>
<tr><td>Voices</td><td>4 core voices</td><td>All 8 voices</td></tr>
<tr><td>Export</td><td>Chapter WAV + M4B</td><td>Chapter WAV + M4B</td></tr>
<tr><td>Use</td><td>Personal</td><td>Commercial use included</td></tr></table>
"""

urls = []

# ---------------- Home: ai audiobook hub ----------------
urls.append(page("", "AI Audiobook — Turn EPUB, PDF & Ebooks into Audiobooks",
    "Turn an EPUB, PDF, TXT or ebook you own into an AI audiobook with real chapters. Start free; Pro ($4.99/mo) removes the character cap with WAV and M4B export.",
    "AI Audiobook",
    "Turn a book you own into an AI audiobook and listen anywhere. Start free with no account — upgrade to Pro when you want a whole novel converted without the character cap. Comparing generator plans and limits? See the <a href=\"/ai-audiobook-generator/\">AI audiobook generator</a> page.",
    "book",
    """
<h2>What an AI audiobook is — and what it is not</h2>
<p>An <strong>AI audiobook</strong> is a book you already own, read aloud by a natural synthetic voice and saved as real audio files you keep. It is not a subscription catalogue and it is not a stream you lose when a plan ends: you bring the EPUB, PDF or text file, choose a voice, and download chapter audio for your phone, car or audiobook player. That makes an AI audiobook the practical answer for the books commercial audio never reaches — backlist novels, indie releases, out-of-print favourites, course readers, a friend's self-published memoir, and the long read that has sat on your shelf for a year. A great human narrator still wins on drama and character acting; nobody should pretend otherwise. But for finishing a backlog on walks, drives and chores, a clear, consistent AI audiobook that exists tonight beats a perfect production that may never be recorded.</p>
<p>Expect honest limits, too. Dialogue will not get a different actor per character, an invented fantasy name may be pronounced the way it looks rather than the way the author intended, and tables, equations and footnotes are prose-hostile in any audio format. What you do get is steady pacing, clean chapter breaks, speed control, and files that are yours to keep and replay offline.</p>
<h2>How to make an AI audiobook from a book you own</h2>
<h3>1. Start from the cleanest source file</h3>
<p>Source quality decides listening quality. A DRM-free EPUB is the best starting point because the file already knows where chapters begin and what is front matter to skip, so the <a href="/epub-to-audiobook/">EPUB to audiobook converter</a> can title each track correctly. A text-based PDF works well for reports and course packs through the <a href="/pdf-to-audiobook/">PDF to audiobook page</a>, while a plain-text edition belongs on the <a href="/txt-to-audiobook/">TXT to audiobook page</a>, where “Chapter 1”, “Chapter 2” lines become chapter titles. If you only need audio files rather than a chaptered book, the <a href="/epub-to-mp3/">EPUB to MP3 guide</a> explains the WAV and M4B files you receive and how to use them in any player, and <a href="/pdf-to-audio/">PDF to audio</a> covers shorter documents that were never books at all.</p>
<h3>2. Check the chapter list before you generate</h3>
<p>Drop the file into the tool above and read the chapter list before spending any generation time. Uncheck covers, copyright pages and tables of contents you do not want read aloud, rename a chapter whose heading came through as “Chapter 12 (continued)”, and make sure a prologue has not been merged into chapter one. Two minutes of tidying here is the difference between an AI audiobook that feels produced and one that opens with three minutes of publishing furniture. For PDFs with running headers and page numbers baked into every page, run the text through the <a href="/pronunciation-dictionary/">text cleanup and pronunciation page</a> first: it strips repeated headers, page numbers and footnote markers and lets you respell names the voice would otherwise mangle.</p>
<h3>3. Preview a voice, then generate chapter by chapter</h3>
<p>Use the sample chapter to hear a voice against real prose before committing to a whole novel — a voice that suits a business book can feel wrong for a gothic romance. Four core voices are included on Free; Pro unlocks all 8 voices, including British options that suit British spelling and settings. Generation runs chapter by chapter and finished chapters download immediately, so you can start listening to chapter one while the rest of your AI audiobook is still being made. Keep the speed at 1.00× for the first chapter; most listeners settle between 1.05× and 1.25× once they know the narrator, and you can regenerate a chapter rather than living with a pace you dislike.</p>
<h2>Free to start, Pro when the book is long</h2>
<p>The Free plan converts up to 150,000 characters at a time at standard speed — plenty for articles, papers and the first chapters of a novel. When you want the whole book in one conversion, <strong>Pro</strong> removes the character cap and unlocks all 8 voices and commercial use. No credits to count, no per-character meter — one flat price.</p>
<div class="grid">
<div class="card"><h3>Whole books with Pro</h3><p>Free converts up to 150,000 characters at a time; Pro removes the cap so the entire AI audiobook converts in one go.</p></div>
<div class="card"><h3>Real chapters, real files</h3><p>Chapters are detected from the book structure, renamed if you like, then exported as individual WAV files or one M4B with chapter markers for Apple Books and VLC.</p></div>
<div class="card"><h3>Natural voices, more with Pro</h3><p>Four core voices free, all 8 voices with Pro. Preview with the sample chapter before committing to a whole book.</p></div>
</div>
<h2>Which format should you start from?</h2>
<table><tr><th>Source</th><th>Best for</th><th>Watch out for</th></tr>
<tr><td><a href="/epub-to-audiobook/">EPUB</a></td><td>Novels and ebooks — cleanest chapters for an EPUB to audiobook conversion</td><td>Must be DRM-free</td></tr>
<tr><td><a href="/ebook-to-audiobook/">Ebook</a></td><td>Any DRM-free ebook you own</td><td>Kindle AZW/KFX not supported</td></tr>
<tr><td><a href="/pdf-to-audiobook/">PDF</a></td><td>Reports, papers, course packs</td><td>Scanned PDFs need OCR first</td></tr>
<tr><td><a href="/text-to-audiobook/">Plain text</a></td><td>Articles, drafts, pasted chapters</td><td>Add “Chapter N” lines for splitting</td></tr>
<tr><td><a href="/txt-to-audiobook/">TXT file</a></td><td>Whole text editions, public-domain books</td><td>Chapter headings must be on their own lines</td></tr>
<tr><td><a href="/epub-to-mp3/">EPUB to MP3</a></td><td>Listeners who want plain audio files</td><td>You receive WAV chapters and M4B, playable everywhere</td></tr>
<tr><td><a href="/pdf-to-audio/">PDF to audio</a></td><td>Short documents, papers, handouts</td><td>Scanned pages need OCR before conversion</td></tr></table>
<h2>How long will your AI audiobook be?</h2>
<p>Length is easy to estimate before you convert: roughly 850 characters of English prose become one minute of narration at 1.00× speed. That means the Free limit of 150,000 characters per conversion is about three hours of listening — a novella, a long report, or the first third of most novels. A typical 300-page novel runs 450,000 to 550,000 characters, which becomes an AI audiobook of roughly nine to eleven hours, and a doorstop fantasy at 900,000 characters lands near eighteen hours. Pro removes the character cap, so the whole book converts in one run instead of three or four Free-sized pieces that you must stitch together yourself. If you listen at 1.25×, divide those runtimes by 1.25: the eleven-hour novel becomes a working week of commutes, which is exactly why chapter markers matter more than raw speed.</p>
<h3>Chapter WAV files or one M4B?</h3>
<p>Every conversion gives you a WAV file per chapter plus an M4B export of the whole book with chapter markers. Choose WAV chapters when you want maximum compatibility, easy trimming, or one file per commute; choose M4B when your player — Apple Books, VLC and most dedicated audiobook apps — can show a chapter list, remember your position and resume mid-sentence. Many listeners download both: the M4B for the phone, the WAV chapters as an archive they can re-encode later. Either way the files are downloads, not streams, so an AI audiobook you make today still plays on a plane, in a tunnel, or after you cancel Pro.</p>
<h2>Who an AI audiobook actually helps</h2>
<h3>Readers finishing a backlog</h3>
<p>Most owned books never get a commercial audio edition, and the ones that do may sit behind a separate purchase or a regional catalogue. Turning a book you already own into an AI audiobook turns dead shelf time into listening time, especially for series fiction where only the first volume was ever recorded.</p>
<h3>Authors proof-listening their own manuscript</h3>
<p>Hearing your own prose read back exposes repeated words, sagging dialogue and sentences that run out of breath long before a reader complains. Indie authors use an AI audiobook draft to proof a near-final manuscript, and if you publish through Amazon, pair it with the <a href="/kdp-royalty-calculator/">KDP royalty calculator</a> to sanity-check what a finished edition needs to earn before you budget for human narration. Pro includes commercial use, so an AI audiobook you generate on Pro can be sold or given to your readers; Free is for personal use.</p>
<h3>Students and professionals with long documents</h3>
<p>Course readers, standards, white papers and reports are rarely recorded by anyone. Making an AI audiobook from them, chapter by chapter, lets you revise on a walk and arrive at the seminar having actually finished the reading, instead of skimming the PDF at midnight.</p>
<h2>Getting names and tricky text right</h2>
<p>Unusual names are the most common complaint about any AI audiobook, and they are fixable before you generate. The <a href="/pronunciation-dictionary/">pronunciation and cleanup page</a> lets you respell a name the way it should sound — “Saoirse” as “SEER-sha”, a place name, a technical term — preview the cleaned text, and paste it into the converter. A <em>saved</em> pronunciation dictionary that applies automatically inside the main converter is a <strong>planned feature (coming soon)</strong>, not a current Free or Pro entitlement, so today the respelling step is manual and per book. The same honesty applies to the rest of the roadmap: whole-book cloud conversion, batch library conversion, more languages and project history are planned features listed in the <a href="/terms/">Terms</a>, and none of them is part of what Pro includes today. Buy Pro for what it does now — no character cap, all 8 voices, commercial use — not for a roadmap.</p>
<h2>Rights, DRM and books you may convert</h2>
<p>Only convert books you own or have the right to use. DRM-free EPUBs from publishers who sell them that way, public-domain titles from Project Gutenberg and Standard Ebooks, your own manuscripts and documents you wrote all convert cleanly. Kindle AZW/KFX files, Apple Books and Kobo DRM titles cannot be opened, and we do not remove DRM; if a store book matters to you, check whether the publisher also includes a DRM-free EPUB before you plan an AI audiobook around it. Keeping that boundary clear protects your library and keeps the tool available for the books it is meant for.</p>
<h2>Pricing</h2>""" + PRICING_CARDS,
    [("What does the Free plan include?",
      "Up to 150,000 characters per conversion at standard speed, 4 core voices, chapter WAV downloads and basic M4B export — no account needed. Pro removes the character cap and unlocks all 8 voices."),
     ("Why upgrade to Pro?",
      "Today Pro removes the character cap for a whole-book AI audiobook, unlocks all 8 voices and includes commercial use."),
     ("What audio format do I get?",
      "Each chapter downloads as a WAV file, and you can export the whole book as a single M4B with chapter markers that Apple Books, VLC and most audiobook players understand."),
     ("Can I convert a Kindle book?",
      "Only if you have a DRM-free EPUB of it. We do not remove DRM, and Kindle AZW/KFX files are not supported. Public-domain books from Project Gutenberg work perfectly."),
     ("How long does a novel take?",
      "Roughly 850 characters become one minute of audio. On the Free plan generation runs at standard speed, chapter by chapter, and finished chapters download immediately. Pro removes the character cap for the whole book."),
     ("How many hours is a typical AI audiobook?",
      "A 300-page novel of about 500,000 characters becomes roughly ten hours of narration at 1.00\u00d7 speed. The Free limit of 150,000 characters per conversion covers about three hours at a time; Pro removes the cap so a whole novel converts in one run."),
     ("Can I sell an AI audiobook I make here?",
      "Yes, on Pro: commercial use is included, so authors can sell or distribute an AI audiobook of their own book. The Free plan is for personal use. You must own the rights to the text you convert either way."),
     ("Why does the voice mispronounce a name?",
      "Unusual and invented names are read the way they look. Respelling the name phonetically on the pronunciation and cleanup page fixes it for that book today; a saved pronunciation dictionary inside the converter is a planned feature (coming soon), not a current entitlement."),
     ("WAV chapters or M4B \u2014 which should I download?",
      "Download WAV chapters for maximum compatibility and one file per chapter, or the M4B for a single file with chapter markers that Apple Books, VLC and most audiobook players understand. Both are included on Free and Pro."),
     ("What is planned but not included yet?",
      "Whole-book cloud conversion, batch library conversion, more languages, project history and a saved pronunciation dictionary are planned features (coming soon) listed in the Terms. They are not part of the current Pro entitlement; Pro today removes the character cap, unlocks all 8 voices and includes commercial use.")]))

# ---------------- EPUB ----------------
urls.append(page("epub-to-audiobook", "EPUB to Audiobook — Converter with Real Chapters",
    "Convert a DRM-free EPUB to an audiobook. Automatic chapters, natural voices, WAV per chapter and M4B export. Start free; Pro removes the character cap for whole books.",
    "EPUB to Audiobook",
    "The cleanest way to listen to an ebook: chapters come straight from the EPUB structure, and chapters come ready to listen to.",
    "EPUB",
    """
<h2>How EPUB conversion works here</h2>
<p>An EPUB is a zip of XHTML files with a spine that lists them in reading order. The converter walks the spine, strips navigation and styling, and treats each document as a chapter — using its first heading as the chapter title. Cover, copyright and table-of-contents pages are skipped automatically because they contain almost no prose. You can rename chapters, uncheck front matter you don't want read aloud, and only then spend generation time.</p>
<h2>Getting a DRM-free EPUB</h2>
<div class="grid">
<div class="card"><h3>Project Gutenberg</h3><p>70,000+ public-domain books with clean EPUBs — ideal first test, and the chapter structure is usually excellent.</p></div>
<div class="card"><h3>Direct from publishers</h3><p>Many indie publishers and stores like Smashwords and Leanpub sell DRM-free EPUBs you can convert for personal listening.</p></div>
<div class="card"><h3>Your own writing</h3><p>Export your manuscript to EPUB from Word, Scrivener or Calibre and hear it read back — a ruthless proofreading trick.</p></div>
</div>
<h2>EPUB vs PDF for audiobooks</h2>
<p>If you have both, choose the EPUB. PDF text extraction has to guess at columns, headers and hyphenation, while an EPUB already knows where paragraphs and chapters begin. PDFs are the right source for papers and reports — see the <a href="/pdf-to-audiobook/">PDF to audiobook</a> page for cleanup tips. If your file is plain text, the <a href="/text-to-audiobook/">text converter</a> splits on “Chapter N” headings.</p>
<h2>Listening tips</h2>
<p>Generate chapter by chapter rather than all at once for very long books: finished chapters are downloadable immediately, and if you close the tab you only lose the chapter in progress. The M4B export bundles everything with chapter markers once you have the full set. A speed of 1.1× suits most narration without sounding rushed.</p>
""",
    [("Which EPUBs work?",
      "Any DRM-free EPUB 2 or EPUB 3 file. If the converter finds no readable chapters, the file is probably DRM-protected — we cannot and will not strip DRM."),
     ("Are chapters detected automatically?",
      "Yes, from the EPUB spine and each file's first heading. You can rename or uncheck any chapter before generating."),
     ("Is there a file-size or length limit?",
      "Free converts up to 150,000 characters per conversion — generate in chapter batches, or let Pro remove the cap for the whole book."),
     ("Can I listen on my phone?",
      "Yes — export the M4B and open it in Apple Books, or copy the chapter WAVs to any player. The M4B carries chapter markers, so skipping works like a commercial audiobook."),
     ("What voice should I pick for a novel?",
      "Heart (warm American female) is the default for fiction. George suits British settings; Fenrir's deeper register works for thrillers. Use the sample chapter to compare before a long run.")]))

# ---------------- PDF ----------------
urls.append(page("pdf-to-audiobook", "PDF to Audiobook — Listen to PDFs as Audiobooks",
    "Turn a PDF into an audiobook: text extraction, chapter splitting, natural voices, WAV and M4B export. Start free; Pro removes the character cap.",
    "PDF to Audiobook",
    "Reports, papers and course packs are easier to finish by ear. Extract the text, split it into chapters, and listen on the go.",
    "PDF",
    """
<h2>What makes PDF narration hard</h2>
<p>A PDF stores glyphs at coordinates, not paragraphs. Naïve extraction reads page numbers aloud, breaks hyphenated words in half, and interleaves two-column layouts. This converter rebuilds lines from glyph positions, drops bare page numbers, rejoins hyphenated words, and then splits on “Chapter / Part / Section N” headings — falling back to even parts for documents without headings. It is not magic: dense tables and equations will still sound like what they are, so uncheck appendices you don't need.</p>
<h2>Before you convert: a 2-minute cleanup checklist</h2>
<div class="grid">
<div class="card"><h3>1. Check it's a text PDF</h3><p>Try selecting a sentence in your PDF reader. If you can't, it's a scan — run OCR (your scanner app or Adobe Acrobat) before converting.</p></div>
<div class="card"><h3>2. Prefer the EPUB if one exists</h3><p>For books, <a href="/epub-to-audiobook/">EPUB conversion</a> gives cleaner chapters than any PDF extraction.</p></div>
<div class="card"><h3>3. Split huge documents</h3><p>A 600-page textbook narrates fine, but generate the chapters you need this week first and download them as they finish.</p></div>
</div>
<h2>Good uses</h2>
<p>Academic papers on a walk, compliance manuals at 1.2×, a thesis draft read back to catch clumsy sentences, and long reports you would otherwise skim. Generate the chapters you need first, or let Pro remove the cap for the whole document.</p>
""",
    [("My PDF produced no text. Why?",
      "It is almost certainly a scanned-image PDF with no embedded text layer. Run OCR first, then convert the OCR'd PDF here."),
     ("Will headers, footers and page numbers be read aloud?",
      "Bare page numbers are removed automatically. Repeated running headers can still slip through; they are short, and most listeners tune them out at speed."),
     ("How are chapters decided in a PDF?",
      "Lines starting with Chapter, Part, Book or Section plus a number start a new chapter. Without headings, the document is split into roughly equal parts at paragraph breaks."),
     ("Is a long PDF going to crash my tab?",
      "Text extraction is page-by-page and light. Narration is the heavy part — generate a few chapters at a time and download as you go."),
     ("Can I convert a password-protected PDF?",
      "No. Remove the password in your PDF reader first if you have the right to do so.")]))

# ---------------- Text ----------------
urls.append(page("text-to-audiobook", "Text to Audiobook — Paste Text, Get Chaptered Audio",
    "Paste any text and turn it into a chaptered audiobook. Automatic chapter splitting, natural voices, WAV and M4B download. Start free.",
    "Text to Audiobook",
    "Articles, drafts, fan fiction, lecture notes — paste the text, mark chapters with “Chapter 1” lines, and listen instead of reading.",
    "text file",
    """
<h2>Formatting text for clean chapters</h2>
<p>The splitter looks for lines that start with <strong>Chapter</strong>, <strong>Part</strong>, <strong>Book</strong> or <strong>Section</strong> followed by a number (Arabic or Roman). Everything before the first heading becomes an opening chapter. No headings at all? Long text is divided into roughly 9,000-character parts at paragraph breaks — about ten minutes of audio each, a comfortable listening chunk. Short pastes stay as a single track.</p>
<h2>What people paste here</h2>
<div class="grid">
<div class="card"><h3>Your own drafts</h3><p>Hearing a chapter read aloud exposes repeated words, missing transitions and dialogue that doesn't sound like speech.</p></div>
<div class="card"><h3>Long articles</h3><p>Copy the article body, paste, generate — a podcast episode for your commute, with no app needed.</p></div>
<div class="card"><h3>Study material</h3><p>Lecture notes and revision summaries narrated at 1.15×, replayed until they stick.</p></div>
</div>
<h2>Text vs EPUB vs PDF</h2>
<p>Pasted text gives you total control over what gets read — no front matter, no footnotes, no page furniture. If the source is a whole ebook, <a href="/epub-to-audiobook/">EPUB conversion</a> saves the copy-pasting and keeps real chapter titles. For documents, start from the <a href="/pdf-to-audiobook/">PDF page</a>.</p>
""",
    [("How much text can I paste?",
      "The Free plan converts up to 150,000 characters at a time. Pro removes the cap for whole books."),
     ("How do I control chapter breaks?",
      "Put “Chapter 1”, “Chapter 2” (etc.) on their own lines. Those lines become chapter titles and are read aloud at the start of each track."),
     ("Can I upload a .txt or .md file instead?",
      "Yes — drop it on the box above. Markdown files work; formatting symbols are mostly ignored by the voice."),
     ("Does pasted text leave my device?",
      "Conversion happens on your device today."),
     ("What if the voice mispronounces names?",
      "Respell the name phonetically in the pasted text (for example “Hermione” → “Her-my-oh-nee”).")]))

# ---------------- Maker ----------------
urls.append(page("audiobook-maker", "Audiobook Maker — Make an Audiobook from Your Book",
    "Make a complete audiobook from your EPUB, PDF or text: chapters, voices, WAV downloads and M4B export with markers. Start free; Pro removes the character cap.",
    "Audiobook Maker",
    "For authors and readers alike: turn a finished manuscript or a favorite ebook into a chaptered audiobook you can keep, share with beta readers, or sell later.",
    "manuscript",
    """
<h2>Making an audiobook, step by step</h2>
<div class="grid">
<div class="card"><h3>1. Load the book</h3><p>EPUB gives the cleanest chapters; PDF and pasted text work too. Front matter is detected and can be unchecked.</p></div>
<div class="card"><h3>2. Cast the voice</h3><p>4 core voices free, all 8 voices with Pro. Test with the sample, then generate one real chapter before committing to the whole book.</p></div>
<div class="card"><h3>3. Generate &amp; export</h3><p>Download chapter WAVs as they finish, or bundle everything into one M4B with chapter markers for audiobook apps.</p></div>
</div>
<h2>For authors: what this is and isn't</h2>
<p>An AI-narrated edition made here is perfect for beta readers, accessibility copies, and testing whether your book works in audio before paying a narrator. It is not a substitute for a professional production if you plan to sell on Audible — ACX currently requires human narration disclosure and has strict audio specs. For direct sales from your own site, many indie authors do ship AI narration with clear labeling; check each store's current policy first.</p>
<h2>Quality checklist before a long run</h2>
<p>Listen to one full chapter, not just the first minute. Check dialogue-heavy pages, numbers and dates, and any invented names — respell names phonetically in the source if needed. Pick a speed your listeners can follow (1.0× is roughly 150 words per minute). Then generate the rest in batches and keep the chapter WAVs as your masters.</p>
""",
    [("Can I sell an audiobook made here?",
      "You own the audio you generate from text you have rights to. Store policies differ — Audible/ACX restricts AI narration, while direct sales are generally your call with honest labeling. Check current rules before listing."),
     ("How long does making a full audiobook take?",
      "Generation runs at standard speed, chapter by chapter. Pro removes the character cap."),
     ("What format do audiobook apps want?",
      "M4B with chapter markers — exactly what the export button produces. Chapter WAVs are your lossless masters."),
     ("Can different characters have different voices?",
      "Each conversion uses one narrator voice for the whole book, on both Free and Pro."),
     ("My manuscript is in Word. What do I do?",
      "Export it to EPUB (Word, Scrivener and Calibre all can) for clean chapters, or paste the text with “Chapter N” headings.")]))

# ---------------- Generator ----------------
urls.append(page("ai-audiobook-generator", "AI Audiobook Generator — Whole Books with Pro",
    "An AI audiobook generator for whole EPUB, PDF and text books: start free, or let Pro remove the cap for the entire book. WAV + M4B export.",
    "AI Audiobook Generator",
    "Most generators meter every character. Here the Free plan is generous and Pro is one flat price for whole books — no credits to count.",
    "book",
    """
<h2>How the generator works</h2>
<p>Load a book, check the chapters, pick a voice, generate. The Free plan converts up to 150,000 characters at a time at standard speed — enough for long articles and a good run of chapters. Pro removes the character cap and unlocks all 8 voices today.</p>
<table><tr><th></th><th>Free</th><th>Pro</th></tr>
<tr><td>Per conversion</td><td>150,000 characters</td><td>Whole books, no cap</td></tr>
<tr><td>Speed</td><td>Standard, chapter by chapter</td><td>Standard, chapter by chapter</td></tr>
<tr><td>Voices</td><td>4 core voices</td><td>All 8 voices</td></tr>
<tr><td>Output</td><td>Chapter WAV + M4B</td><td>Chapter WAV + M4B</td></tr></table>
<h2>When Pro is worth paying for</h2>
<p>If you convert books weekly and want no character cap, all 8 voices and commercial use today Pro ($4.99/month or $39/year) is the whole-book option — one flat price, no credits to count. Compare starting formats on the <a href="/epub-to-audiobook/">EPUB</a>, <a href="/pdf-to-audiobook/">PDF</a> and <a href="/text-to-audiobook/">text</a> pages.</p>
""",
    [("What are the Free plan limits?",
      "150,000 characters per conversion, standard speed, 4 core voices, one book at a time. Pro removes the cap for whole books."),
     ("How natural are the voices?",
      "Far better than classic robotic TTS — natural pacing and intonation in American and British voices. Preview with the sample chapter."),
     ("Can I convert a whole novel?",
      "Yes — on Free in chapter batches of up to 150,000 characters, or with Pro, which removes the cap."),
     ("Which languages are supported?",
      "Free voices are English (American and British). Pro unlocks all 8 voices."),
     ("Is my book used to train anything?",
      "No. Your books are never used to train models.")]))

# ---------------- EPUB to audio ----------------
urls.append(page("epub-to-audio", "EPUB to Audio — Convert Ebooks to Audio Files",
    "Convert EPUB to audio files: chapter WAV downloads or one M4B. Start free; Pro removes the character cap.",
    "EPUB to Audio",
    "Just need the audio files? Convert an EPUB chapter by chapter and download WAV tracks — or one M4B for your audiobook app.",
    "EPUB",
    """
<h2>WAV chapters or a single M4B?</h2>
<p>Chapter WAVs are lossless masters: easy to rename, reorder, trim, or drop into any player or editor. The M4B export compresses everything into one AAC file with chapter markers — far smaller, and it remembers your position in Apple Books and similar apps. Generate once, export both ways; the M4B button unlocks as soon as at least one chapter exists.</p>
<h2>From ebook to earbuds in four steps</h2>
<div class="grid">
<div class="card"><h3>Drop the EPUB</h3><p>Chapters are read from the book's spine; cover and contents pages are skipped.</p></div>
<div class="card"><h3>Pick a voice</h3><p>Natural voices with speed control. The sample chapter takes seconds to preview.</p></div>
<div class="card"><h3>Generate</h3><p>Chapters generate one by one; Pro removes the character cap.</p></div>
<div class="card"><h3>Export</h3><p>Keep WAV masters, or bundle an M4B with markers for your phone.</p></div>
</div>
<p>Want the full audiobook treatment — casting advice, author notes, store formats? See the <a href="/audiobook-maker/">audiobook maker</a> page, or start from <a href="/pdf-to-audiobook/">PDF</a> if that's your source format.</p>
""",
    [("Do I get MP3 files?",
      "You get lossless chapter WAVs and an M4B (AAC) bundle. WAV converts to MP3 in any audio tool, and M4B is the native audiobook format — both beat MP3 for this job."),
     ("How big are the files?",
      "WAV runs about 2.9 MB per minute. The M4B at 64 kbps is roughly 0.5 MB per minute — a 10-hour book is about 300 MB."),
     ("Can I convert only part of a book?",
      "Yes — uncheck chapters you don't want before generating. Only checked chapters are narrated."),
     ("Does conversion work on a phone?",
      "Conversion is heavy for mobile CPUs; a laptop is recommended."),
     ("Is the audio mine to keep?",
      "Yes — keep, copy and back up the audio you generate from your book.")]))

# ---------------- Ebook ----------------
urls.append(page("ebook-to-audiobook", "Ebook to Audiobook — Listen to Ebooks You Own",
    "Turn a DRM-free ebook into an audiobook with real chapters, natural voices, WAV downloads and M4B export. Start free; Pro removes the character cap for whole books.",
    "Ebook to Audiobook",
    "Your ebook library, read aloud: drop in a DRM-free ebook you own and get a chaptered audiobook for walks, drives and chores.",
    "ebook",
    """
<h2>Which ebooks can become audiobooks here?</h2>
<p>The converter reads <strong>EPUB</strong> ebooks natively — chapters, headings and reading order come straight from the file — and also accepts PDF and plain-text editions of a book. What it cannot open is a DRM-locked store file: Kindle AZW/KFX, Apple Books and Kobo DRM titles stay locked, and we do not remove DRM. If your ebook came DRM-free, it converts; if it only exists inside a store app, check whether the publisher also sells or includes a DRM-free EPUB.</p>
<table><tr><th>Ebook source</th><th>Converts?</th><th>Notes</th></tr>
<tr><td>Project Gutenberg / Standard Ebooks</td><td>Yes</td><td>Clean EPUBs, excellent chapter structure — best first test</td></tr>
<tr><td>Smashwords, Leanpub, publisher-direct</td><td>Yes</td><td>Usually sold DRM-free in EPUB</td></tr>
<tr><td>Your own manuscript export</td><td>Yes</td><td>Word, Scrivener and Calibre all export EPUB</td></tr>
<tr><td>Kindle AZW/KFX, Apple Books, Kobo DRM</td><td>No</td><td>DRM-protected; we do not strip DRM</td></tr>
<tr><td>PDF edition of the book</td><td>Yes</td><td>Works, but chapters are guessed — see <a href="/pdf-to-audiobook/">PDF to audiobook</a></td></tr></table>
<h2>Why an ebook makes a better audiobook than a PDF</h2>
<p>An ebook already knows its own structure: where chapters start, which text is a heading, and what is front matter to skip. That is why the <a href="/epub-to-audiobook/">EPUB converter</a> produces clean, titled chapters while PDF extraction has to reconstruct paragraphs from glyph positions. If you own both formats of the same book, always start from the ebook.</p>
<h2>Building a listening library from your ebooks</h2>
<div class="grid">
<div class="card"><h3>Finish the backlog</h3><p>The novels you bought and never opened become commute listening — generate a few chapters at a time on Free, or the whole book with Pro.</p></div>
<div class="card"><h3>Re-read by ear</h3><p>Favorites narrated at 1.1× are a different experience: dialogue lands harder, and long descriptive passages stop being skippable.</p></div>
<div class="card"><h3>Keep the files</h3><p>Export one M4B with chapter markers for Apple Books, or keep chapter WAVs as masters. The audio is yours to back up.</p></div>
</div>
<p>Want the generator view — Free limits versus Pro whole-book conversion? Compare on the <a href="/ai-audiobook-generator/">AI audiobook generator</a> page, or start from <a href="/text-to-audiobook/">pasted text</a> if your ebook is a draft.</p>
""",
    [("What ebook formats are supported?",
      "EPUB ebooks convert natively with real chapters; PDF and plain-text editions also work. Kindle AZW/KFX and other DRM-protected store files are not supported, and we do not remove DRM."),
     ("Can I convert an ebook I bought on Kindle?",
      "Only if you also have a DRM-free EPUB of it — some publishers include one, and public-domain titles are free on Project Gutenberg. We cannot unlock Kindle files."),
     ("Is converting my ebook legal?",
      "Converting a book you own for your own listening is the intended use. Only convert books you own or have the right to use, and do not redistribute the audio."),
     ("How long does a whole ebook take?",
      "Free converts up to 150,000 characters per conversion at standard speed, chapter by chapter. Pro removes the character cap for the whole book."),
     ("Where do I listen to the finished audiobook?",
      "Export the M4B and open it in Apple Books or VLC — chapter markers and position memory work like a commercial audiobook. Chapter WAVs play anywhere.")]))

# ---------------- Cluster batch 2026-12-30 ----------------
urls.append(page("epub-to-mp3", "EPUB to MP3 — Convert an Ebook to Audio Files (WAV + M4B)",
    "Convert an EPUB to audio files for any player: chapter WAV downloads and one M4B with markers, convertible to MP3 in any audio tool. Start free; Pro removes the cap.",
    "EPUB to MP3",
    "Searching for EPUB to MP3 usually means: audio files I can play anywhere. You get chapter WAVs and a single M4B here — and this page explains honestly how that relates to MP3.",
    "EPUB",
    """
<h2>Straight answer: WAV and M4B, not native MP3</h2>
<p>The converter above narrates your EPUB chapter by chapter and exports <strong>lossless WAV per chapter</strong> plus <strong>one M4B</strong> (AAC with chapter markers) for audiobook apps. It does not emit .mp3 files directly. For most listeners that is better, not worse: M4B remembers your position and carries chapters, and WAV is a master you can convert losslessly to anything.</p>
<p>If a specific player or car stereo truly only accepts MP3, convert the chapter WAVs with any audio tool — Audacity, ffmpeg (<code>ffmpeg -i chapter.wav chapter.mp3</code>), or your music app's convert function. Speech compresses beautifully: 64 kbps mono MP3 sounds clean and makes a 10-hour book roughly 290 MB. Keep the WAVs if storage allows; they are your masters.</p>
<h2>Which export for which player?</h2>
<table><tr><th>Player</th><th>Best export</th><th>Why</th></tr>
<tr><td>Apple Books, VLC, audiobook apps</td><td>M4B</td><td>Chapter markers and position memory</td></tr>
<tr><td>Car stereo, old MP3 player</td><td>WAV → MP3 (64 kbps mono)</td><td>Universal compatibility, small files</td></tr>
<tr><td>Editing or re-narrating later</td><td>Chapter WAVs</td><td>Lossless masters, easy to trim and reorder</td></tr>
<tr><td>Sharing with a beta reader</td><td>M4B</td><td>One file, chapters intact</td></tr></table>
<p>New to the format side? The <a href="/epub-to-audio/">EPUB to audio</a> page compares WAV and M4B in depth, and <a href="/epub-to-audiobook/">EPUB to audiobook</a> covers chapter detection and getting a DRM-free EPUB.</p>
""",
    [("Do I get actual MP3 files?",
      "Not directly. You get chapter WAV downloads and an M4B bundle; WAV converts to MP3 in any audio tool (64 kbps mono is plenty for speech). M4B is the native audiobook format and beats MP3 for chaptered listening."),
     ("How big is a converted book?",
      "WAV runs about 2.9 MB per minute, the M4B about 0.5 MB per minute, and a 64 kbps MP3 conversion about 0.48 MB per minute — roughly 290 MB for 10 hours."),
     ("Which EPUBs convert?",
      "Any DRM-free EPUB 2 or 3. Kindle AZW/KFX and other DRM-locked store files are not supported and we do not remove DRM."),
     ("What does it cost?",
      "Free converts up to 150,000 characters per conversion with 4 core voices. Pro ($4.99/month or $39/year) removes the cap and unlocks all 8 voices.")]))
urls.append(page("txt-to-audiobook", "TXT to Audiobook — Turn a Text File into Chaptered Audio",
    "Convert a .txt or .md file to an audiobook: chapter splitting on headings, natural voices, WAV and M4B export. Start free, no sign-in; Pro removes the cap.",
    "TXT to Audiobook",
    "A plain text file is the most honest book format there is — no styling, no DRM, just words. Drop your .txt in and get chaptered audio back.",
    "TXT file",
    """
<h2>Preparing a TXT file that narrates well</h2>
<p>The splitter looks for lines starting with <strong>Chapter</strong>, <strong>Part</strong>, <strong>Book</strong> or <strong>Section</strong> plus a number. A Project Gutenberg text file usually already has them; a manuscript exported from Word may not. Two minutes of cleanup pays off: put each chapter heading on its own line, delete page-number artefacts, and replace runs of asterisks or underscores (scene-break ornaments) with a blank line, or the voice will try to read them.</p>
<div class="grid">
<div class="card"><h3>Gutenberg texts</h3><p>Public-domain .txt editions convert beautifully once the licence header at the top is deleted — or uncheck it as a chapter after loading.</p></div>
<div class="card"><h3>Manuscripts &amp; drafts</h3><p>Export to .txt or .md from your writing app. Hearing dialogue read aloud exposes lines no human would say.</p></div>
<div class="card"><h3>Notes &amp; documentation</h3><p>Lecture notes, runbooks and long READMEs become revision audio. Markdown symbols are mostly ignored by the voice.</p></div>
</div>
<h2>TXT vs pasting vs EPUB</h2>
<p>Uploading a .txt and <a href="/text-to-audiobook/">pasting text</a> use the same engine; the file route wins for anything longer than a few pages because chapter headings survive intact. If you also have the book as a DRM-free EPUB, start there instead — <a href="/epub-to-audiobook/">EPUB conversion</a> reads real chapter titles from the book structure rather than guessing from headings.</p>
""",
    [("Which text files work?",
      ".txt and .md files, dropped on the box above. UTF-8 encoding is safest for accented characters and curly quotes."),
     ("How are chapters split in a TXT file?",
      "Lines starting with Chapter, Part, Book or Section plus a number start a new chapter. Without headings, long text splits into roughly 9,000-character parts at paragraph breaks."),
     ("Is there a length limit?",
      "Free converts up to 150,000 characters per conversion — generate in batches, or let Pro remove the cap for the whole file."),
     ("Does my text file get uploaded?",
      "Conversion runs on your device today; the file is parsed and narrated locally.")]))
urls.append(page("book-to-audiobook", "Book to Audiobook — Turn a Book You Own into Audio",
    "Turn a book you own into an audiobook from its EPUB, PDF or text edition: real chapters, natural voices, WAV + M4B. Start free; Pro removes the character cap.",
    "Book to Audiobook",
    "The book is on your shelf or in your library app; the listening time is in your commute. Convert the edition you own into a chaptered audiobook and take it with you.",
    "book",
    """
<h2>First: which edition of the book do you have?</h2>
<table><tr><th>You have</th><th>Route</th><th>Notes</th></tr>
<tr><td>DRM-free EPUB</td><td><a href="/epub-to-audiobook/">EPUB converter</a></td><td>Cleanest chapters, straight from the book structure</td></tr>
<tr><td>PDF edition</td><td><a href="/pdf-to-audiobook/">PDF converter</a></td><td>Works well for reports and papers; scanned PDFs need OCR first</td></tr>
<tr><td>Plain text / manuscript</td><td><a href="/txt-to-audiobook/">TXT converter</a></td><td>Add “Chapter N” lines for clean splitting</td></tr>
<tr><td>Kindle / Apple Books / Kobo DRM</td><td>Not convertible here</td><td>We do not remove DRM; check if the publisher includes a DRM-free EPUB</td></tr>
<tr><td>Print only</td><td>Find a digital edition</td><td>Public-domain titles are free on Project Gutenberg and Standard Ebooks</td></tr></table>
<h2>Listening to a book that was never recorded</h2>
<p>Most books never get a commercial audiobook: backlist titles, indie releases, textbooks, the novel your friend self-published. AI narration will not match a great human performance, but it is natural, consistent and available tonight — and for finishing a backlog on walks and drives, available beats perfect. Generate a chapter or two on Free, check the voice against the prose, then commit: Pro removes the 150,000-character cap so the whole book converts in one run, with all 8 voices.</p>
<p>Authors converting their own book for beta readers or an accessibility edition should also read the <a href="/audiobook-maker/">audiobook maker</a> notes on store policies — Audible/ACX restricts AI narration, while direct sales are generally your call with honest labelling.</p>
""",
    [("Can I convert any book I own?",
      "Any book you have as a DRM-free EPUB, PDF or text file. DRM-locked store editions (Kindle AZW/KFX, Apple Books, Kobo DRM) cannot be opened and we do not strip DRM."),
     ("Is converting my book legal?",
      "Converting a book you own for your own listening is the intended use. Only convert books you own or have the right to use, and do not redistribute the audio."),
     ("How long does a whole book take?",
      "Roughly 850 characters become a minute of audio. Free converts up to 150,000 characters at a time, chapter by chapter; Pro removes the cap."),
     ("Where do I listen?",
      "Export the M4B for Apple Books or VLC with chapter markers, or keep chapter WAVs for any player.")]))
urls.append(page("pdf-to-audio", "PDF to Audio — Convert PDF Documents to Audio Files",
    "Convert a PDF to audio files: chapter WAV downloads or one M4B, natural voices, on-device conversion. Start free; Pro removes the character cap.",
    "PDF to Audio",
    "Reports, papers and course packs, as audio files you can play anywhere. Extract the text, split it into sections, and download WAV chapters or a single M4B.",
    "PDF",
    """
<h2>Audio files from a document, not a book</h2>
<p>Not every PDF wants to be an “audiobook”. A 40-page report wants to be three audio files you finish on a train; a paper wants to be one track you replay before a meeting. This page uses the same engine as <a href="/pdf-to-audiobook/">PDF to audiobook</a> but framed around the files: sections become tracks, each track downloads as a WAV the moment it finishes, and the M4B bundle is there when you want the whole document as one chaptered file.</p>
<h2>Making PDF audio that does not fight you</h2>
<div class="grid">
<div class="card"><h3>Check the text layer</h3><p>If you can select a sentence in your PDF reader, it converts. Scanned-image PDFs need OCR first — your scanner app probably already offers it.</p></div>
<div class="card"><h3>Uncheck the furniture</h3><p>Appendices, reference lists and tables narrate badly. Uncheck those sections before generating and spend the time on prose.</p></div>
<div class="card"><h3>Speed is a feature</h3><p>Documents tolerate 1.15–1.3× far better than novels. Generate at 1.0× and speed up in your player, so the file stays flexible.</p></div>
</div>
<p>Two-column academic layouts are rebuilt line by line from glyph positions, bare page numbers are dropped, and hyphenated words are rejoined. For a header-heavy document, preview the stripping first with the <a href="/pronunciation-dictionary/">pronunciation dictionary &amp; PDF cleanup tool</a>, which also respells names the voice would mangle. Dense equations will still sound like equations — no converter fixes notation, and anyone promising otherwise is selling something.</p>
""",
    [("What audio files do I get from a PDF?",
      "A WAV file per section, downloadable as each finishes, plus an optional single M4B with chapter markers for audiobook apps."),
     ("Why did my PDF produce no audio?",
      "It is almost certainly a scanned-image PDF with no text layer. Run OCR first, then convert the OCR'd PDF here."),
     ("Are headers and page numbers read aloud?",
      "Bare page numbers are removed automatically. Repeated running headers can occasionally slip through; they are short and easy to tune out at speed."),
     ("What does it cost?",
      "Free converts up to 150,000 characters per conversion. Pro ($4.99/month or $39/year) removes the cap and unlocks all 8 voices.")]))


# ---------------- Pronunciation dictionary + PDF cleanup (preview tool) ----------------
CLEANUP_TOOL = r"""
<section class="tool" id="tool">
  <p style="margin-top:0"><strong>Clean a sample before you generate.</strong> Paste text copied from a PDF (or a chapter draft), check what gets stripped, then copy the cleaned text into the <a href="/text-to-audiobook/#tool">main converter</a>. Everything on this page runs in your browser — nothing you paste is uploaded.</p>
  <label for="clean-input"><strong>1 · Your text</strong> (headers, footers and page numbers included — that is the point)</label>
  <textarea id="clean-input" rows="12" style="min-height:230px">THE LANTERN KEEPERS
Saoirse folded the map twice and looked at Hermione. "If the ferry leaves at dawn, we walk to Worcestershire tonight," she said. The sentence was inter-
rupted by the harbour bell.
12
THE LANTERN KEEPERS
Hermione laughed. "Saoirse, nobody walks to Worcestershire. We take the night train, and we take it quietly." [4]
13
THE LANTERN KEEPERS
By midnight the platform was empty except for Saoirse, Hermione, and one very patient cat. The train, when it came, smelled of rain.
© 2026 Example Press · www.example-press.invalid
14</textarea>
  <div class="row" style="align-items:flex-start">
    <div style="flex:1;min-width:260px">
      <label for="clean-dict"><strong>2 · Pronunciation dictionary</strong> — one per line, <em>written = say it like this</em></label>
      <textarea id="clean-dict" rows="4" style="min-height:96px">Saoirse = Seer-sha
Hermione = Her-my-oh-nee
Worcestershire = Woos-ter-sher</textarea>
    </div>
    <div style="flex:1;min-width:260px">
      <strong style="font-size:14px;color:var(--muted)">3 · Cleanup rules</strong>
      <label style="display:block;margin-top:6px"><input type="checkbox" id="opt-repeat" checked> Strip repeated running headers / footers</label>
      <label style="display:block">…when a short line repeats at least
        <select id="opt-threshold"><option value="2">2 times</option><option value="3" selected>3 times</option><option value="4">4 times</option></select></label>
      <label style="display:block"><input type="checkbox" id="opt-pages" checked> Strip page numbers (“12”, “Page 12”, “- 12 -”)</label>
      <label style="display:block"><input type="checkbox" id="opt-furniture" checked> Strip copyright / URL footer lines</label>
      <label style="display:block"><input type="checkbox" id="opt-hyphen" checked> Rejoin words split by end-of-line hyphens</label>
      <label style="display:block"><input type="checkbox" id="opt-notes" checked> Remove bracketed footnote markers like [4]</label>
      <label style="display:block"><input type="checkbox" id="opt-abbr"> Expand Dr. / Mr. / Mrs. / Ms. (off by default — “St.” can mean Saint or Street)</label>
    </div>
  </div>
  <div class="row">
    <button class="btn" id="clean-run" type="button">Clean &amp; preview</button>
    <button class="btn ghost" id="clean-copy" type="button">Copy cleaned text</button>
    <button class="btn ghost" id="clean-download" type="button">Download .txt</button>
    <button class="btn ghost small" id="clean-sample" type="button">Restore sample</button>
  </div>
  <p class="status" id="clean-stats" aria-live="polite"></p>
  <label for="clean-output"><strong>Cleaned preview</strong> — this exact text is what you paste into the converter</label>
  <textarea id="clean-output" rows="10" readonly style="min-height:190px;background:#fffaf0"></textarea>
  <details style="margin-top:12px"><summary>What was removed?</summary><ul id="clean-removed" style="margin:8px 0"></ul></details>
  <p class="small"><strong>Honest status:</strong> this preview-and-copy cleanup works today. A <em>saved</em> pronunciation dictionary inside the main converter is a <strong>planned feature (coming soon)</strong>, not a current Free or Pro entitlement — see <a href="/terms/">Terms</a>. In the <a href="/pdf-to-audiobook/">PDF converter</a> itself, bare page numbers are already removed automatically; repeated running headers can still slip through, which is exactly what this page is for.</p>
</section>
<div class="trust"><span>✓ Runs in your browser — paste is not uploaded</span><span>✓ Free preview, no sign-in</span><span>✓ Copy straight into the main converter</span><span>✓ Saved dictionary in the engine: planned</span></div>
<script>
(function(){
var $=function(id){return document.getElementById(id)};
var sample=$('clean-input').value, sampleDict=$('clean-dict').value;
function escRe(s){return s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}
function parseDict(){
  var map={},order=[];
  $('clean-dict').value.split(/\n/).forEach(function(line){
    var m=line.split(/\s*(?:=|->|\t)\s*/);
    if(m.length>=2 && m[0].trim() && m[1].trim()){var k=m[0].trim().toLowerCase(); if(!(k in map))order.push(m[0].trim()); map[k]=m[1].trim();}
  });
  order.sort(function(a,b){return b.length-a.length});
  return {map:map,order:order};
}
function clean(){
  var raw=$('clean-input').value;
  var removed={}, removedLines=0;
  function note(line){var k=line.trim(); if(k){removed[k]=(removed[k]||0)+1; removedLines++;}}
  var lines=raw.replace(/\r\n?/g,'\n').split('\n');
  // frequency of short, non-sentence lines (running heads / footers)
  var freq={};
  lines.forEach(function(l){var t=l.trim(); if(t.length>=2&&t.length<=90&&!/[.!?;]$/.test(t)&&!/^(chapter|part|book|section)\b/i.test(t)){var k=t.toLowerCase(); freq[k]=(freq[k]||0)+1;}});
  var threshold=+$('opt-threshold').value;
  var kept=[];
  lines.forEach(function(l){
    var t=l.trim();
    if(!t){kept.push('');return;}
    if($('opt-pages').checked && (/^\d{1,4}$/.test(t)||/^[-–—\[]\s*\d{1,4}\s*[-–—\]]$/.test(t)||/^page\s+(\d{1,4}|[ivxlcdm]+)(\s+of\s+\d+)?$/i.test(t)||/^\d{1,4}\s*\/\s*\d{1,4}$/.test(t))){note(t);return;}
    if($('opt-furniture').checked && (/^(©|\(c\)|copyright\b)/i.test(t)||/all rights reserved/i.test(t)||/^(https?:\/\/|www\.)\S+$/i.test(t)||/^isbn\b/i.test(t))){note(t);return;}
    if($('opt-repeat').checked && t.length<=90 && !/[.!?;]$/.test(t) && !/^(chapter|part|book|section)\b/i.test(t) && (freq[t.toLowerCase()]||0)>=threshold){note(t);return;}
    kept.push(l.replace(/\s+$/,''));
  });
  var text=kept.join('\n');
  if($('opt-hyphen').checked){text=text.replace(/([A-Za-z])-\n([a-z])/g,'$1$2');}
  var notesRemoved=0;
  if($('opt-notes').checked){text=text.replace(/\s*\[\d{1,3}\]/g,function(){notesRemoved++;return '';});}
  if($('opt-abbr').checked){
    var abbr={'Dr.':'Doctor','Mr.':'Mister','Mrs.':'Missus','Ms.':'Miss'};
    text=text.replace(/\b(Dr|Mr|Mrs|Ms)\.(?=\s+[A-Z])/g,function(m,p1){return abbr[p1+'.'];});
  }
  // pronunciation dictionary: single pass, longest match first, whole words
  var d=parseDict(), replacements=0, perWord={};
  if(d.order.length){
    var re=new RegExp('(?<![A-Za-z])('+d.order.map(escRe).join('|')+')(?![A-Za-z])','gi');
    text=text.replace(re,function(m){replacements++; perWord[m]=(perWord[m]||0)+1; return d.map[m.toLowerCase()];});
  }
  text=text.replace(/\n{3,}/g,'\n\n').replace(/[ \t]{2,}/g,' ').trim();
  $('clean-output').value=text;
  var mins=Math.max(1,Math.round(text.length/850));
  var dictNote=d.order.length?(' · '+replacements+' pronunciation replacement'+(replacements===1?'':'s')+' from '+d.order.length+' dictionary entr'+(d.order.length===1?'y':'ies')):' · no dictionary entries';
  $('clean-stats').textContent=raw.length.toLocaleString()+' → '+text.length.toLocaleString()+' characters · '+removedLines+' line'+(removedLines===1?'':'s')+' stripped'+(notesRemoved?' · '+notesRemoved+' footnote marker'+(notesRemoved===1?'':'s')+' removed':'')+dictNote+' · ≈ '+mins+' min of narration at ~850 characters/minute.';
  var ul=$('clean-removed'); ul.innerHTML='';
  var keys=Object.keys(removed);
  if(!keys.length && !notesRemoved){var li=document.createElement('li'); li.textContent='Nothing removed with the current rules. Lower the repeat threshold to 2 for a short excerpt, or check the checkboxes.'; ul.appendChild(li);}
  keys.forEach(function(k){var li=document.createElement('li'); li.textContent='“'+k+'” × '+removed[k]; ul.appendChild(li);});
  if(notesRemoved){var li2=document.createElement('li'); li2.textContent='Bracketed footnote markers × '+notesRemoved; ul.appendChild(li2);}
  Object.keys(perWord).forEach(function(k){var li3=document.createElement('li'); li3.textContent='Pronunciation: '+k+' → '+d.map[k.toLowerCase()]+' × '+perWord[k]; ul.appendChild(li3);});
}
$('clean-run').addEventListener('click',clean);
['clean-input','clean-dict'].forEach(function(id){$(id).addEventListener('input',clean);});
['opt-repeat','opt-threshold','opt-pages','opt-furniture','opt-hyphen','opt-notes','opt-abbr'].forEach(function(id){$(id).addEventListener('change',clean);});
$('clean-copy').addEventListener('click',function(){
  var out=$('clean-output'); out.select();
  function done(){$('clean-stats').textContent='Copied. Paste it into the main converter (Text page → paste text), add “Chapter 1” lines if you want chapter splits, then generate.';}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(out.value).then(done,function(){document.execCommand('copy');done();});}
  else{document.execCommand('copy');done();}
});
$('clean-download').addEventListener('click',function(){
  var blob=new Blob([$('clean-output').value],{type:'text/plain;charset=utf-8'});
  var a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='cleaned-for-audiobook.txt'; a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href);},2000);
});
$('clean-sample').addEventListener('click',function(){$('clean-input').value=sample;$('clean-dict').value=sampleDict;clean();});
clean();
})();
</script>
"""

urls.append(page("pronunciation-dictionary",
    "Pronunciation Dictionary & PDF Header Cleanup for Audiobooks",
    "Preview tool: strip PDF running headers, footers and page numbers, rejoin hyphenated words, and apply a pronunciation dictionary respelling before you generate an audiobook. Free, in your browser.",
    "Pronunciation Dictionary &amp; PDF Cleanup",
    "Two things ruin an otherwise good AI audiobook: the narrator reading the running header on every page, and a heroine whose name is pronounced wrong 400 times. Paste a sample below, strip the page furniture, respell the names, and copy the cleaned text into the converter.",
    "book",
    """
<h2>Why clean before you generate?</h2>
<p>A PDF is a picture of pages, not a stream of prose. Copy text out of one — or let a converter extract it — and you inherit the furniture: the book title repeated at the top of every page, a folio number at the bottom, a copyright line, words snapped in half by end-of-line hyphens. Read aloud, that becomes <em>“The Lantern Keepers. Saoirse folded the map… twelve. The Lantern Keepers. Hermione laughed… thirteen.”</em> Nobody finishes that audiobook.</p>
<p>Names are the other failure mode. A narrator voice guesses at unfamiliar spellings, and it guesses the same wrong way every time. The fix used by audiobook producers is a pronunciation dictionary: a list that says <em>this spelling, said like this</em>. Here you write the respelling in plain letters — <strong>Saoirse = Seer-sha</strong> — and the preview rewrites the text so the voice reads what you wrote. It is a text substitution, not magic phonetics, which is exactly why it is predictable: what you see in the preview is what gets narrated.</p>
<h2>How the cleanup decides what to strip</h2>
<table><tr><th>Pattern</th><th>Rule in this preview</th><th>Watch out for</th></tr>
<tr><td>Running header / footer</td><td>A short line (≤90 characters, no sentence-ending punctuation) that repeats at least 3 times is removed everywhere. Lower the threshold to 2 for a two-page excerpt.</td><td>A repeated refrain or chorus line can look like a header — check “What was removed?” before copying.</td></tr>
<tr><td>Page numbers</td><td>Bare numbers, “Page 12”, “- 12 -”, “[12]” and “12 / 340” on their own line.</td><td>A lone year or quantity on its own line will also go; rare in prose, common in tables.</td></tr>
<tr><td>Copyright / URL footers</td><td>Lines starting with © or “Copyright”, “all rights reserved”, a bare URL, or an ISBN line.</td><td>Only whole lines — a copyright sentence inside a paragraph stays.</td></tr>
<tr><td>Hyphenated line breaks</td><td><em>inter-</em> + newline + <em>rupted</em> rejoins to <em>interrupted</em> when the next line starts lowercase.</td><td>True compound words split at the hyphen (<em>well-</em>known) lose the hyphen; usually harmless when spoken.</td></tr>
<tr><td>Footnote markers</td><td>Bracketed numbers like [4] are removed.</td><td>Legal or technical text where [4] is a real reference you want read — untick the rule.</td></tr>
<tr><td>Chapter headings</td><td>Lines starting with Chapter / Part / Book / Section are never treated as repeated furniture.</td><td>Keep them: the <a href="/text-to-audiobook/">text converter</a> splits chapters on “Chapter N” lines.</td></tr></table>
<h2>Writing respellings that actually work</h2>
<div class="grid">
<div class="card"><h3>Spell the sound, not the origin</h3><p>Use ordinary English syllables with hyphens for stress: <em>Nguyen = Win</em>, <em>Worcestershire = Woos-ter-sher</em>, <em>Cholmondeley = Chum-lee</em>. If you would read the respelling correctly cold, the voice probably will too.</p></div>
<div class="card"><h3>One entry per spelling</h3><p>Matching is whole-word and case-insensitive, longest entry first, so <em>St. John</em> can have its own entry beside <em>John</em>. Possessives need care: add <em>Saoirse's = Seer-shas</em> if the name often appears with an ’s.</p></div>
<div class="card"><h3>Test on one chapter first</h3><p>Clean and generate a single chapter, listen for the names, adjust the respelling, then do the book. Five minutes here saves re-generating ten hours later.</p></div>
</div>
<h2>The workflow, start to finish</h2>
<p><strong>1.</strong> Copy a few pages from your PDF, or paste a chapter draft, into the box above. <strong>2.</strong> Add dictionary entries for every name, place and invented word the voice is likely to mangle. <strong>3.</strong> Read the “What was removed?” list — if a real line was stripped, raise the repeat threshold or untick a rule. <strong>4.</strong> Copy the cleaned text into the <a href="/text-to-audiobook/#tool">main converter</a> (paste-text option), keeping “Chapter 1”, “Chapter 2” lines so chapters split correctly. <strong>5.</strong> Generate chapter by chapter and download WAVs, or export one M4B with chapter markers.</p>
<p>Working from a whole PDF instead of pasted text? The <a href="/pdf-to-audiobook/">PDF to audiobook converter</a> already drops bare page numbers automatically; repeated running headers can still slip through there, so for a header-heavy document, cleaning the extracted text here first gives you a preview the direct route cannot. Scanned-image PDFs still need OCR before either route — if you cannot select a sentence in your PDF reader, there is no text to clean.</p>
<h2>What is live today, and what is planned</h2>
<p><strong>Live today:</strong> this preview — header/footer/page-number stripping, de-hyphenation, footnote-marker removal and pronunciation respelling applied to text you paste, with copy/download. <strong>Planned (coming soon):</strong> a saved pronunciation dictionary inside the main converter that applies automatically to EPUB and PDF conversions, alongside the other planned features listed in the <a href="/terms/">Terms</a>. Planned features are not part of the current paid entitlement, so do not buy Pro for the dictionary — buy it, if at all, for what Pro does today.</p>
<h2>Pricing is unchanged</h2>
<p>The cleanup preview is free with no sign-in. Conversion pricing is the same as everywhere else on this site: <strong>Free</strong> converts up to 150,000 characters per conversion with 4 core voices; <strong>Pro</strong> is $4.99/month or $39/year and today removes the character cap, unlocks all 8 voices and includes commercial use. See the <a href="/pricing/">pricing page</a> for the full comparison.</p>
<p class="small">Related: <a href="/pdf-to-audiobook/">PDF to audiobook</a> · <a href="/pdf-to-audio/">PDF to audio</a> · <a href="/text-to-audiobook/">Text to audiobook</a> · <a href="/epub-to-audiobook/">EPUB to audiobook</a></p>
""",
    [("Does the pronunciation dictionary work inside the main converter yet?",
      "Not yet. A saved pronunciation dictionary inside the main converter is a planned feature (coming soon) and is not a current Free or Pro entitlement. What works today is this page: apply respellings to pasted text, preview the result, then copy the cleaned text into the main converter."),
     ("Will headers, footers and page numbers be read aloud?",
      "In the PDF converter, bare page numbers are removed automatically, but repeated running headers can still slip through. This preview strips repeated short header/footer lines, page-number lines, copyright and URL footer lines from pasted text so you can check exactly what will be narrated before generating."),
     ("How do I write a pronunciation entry?",
      "One per line as written = say it like this, using plain English syllables, for example Saoirse = Seer-sha. Matching is whole-word and case-insensitive, and the preview shows how many replacements were made."),
     ("Is my pasted text uploaded?",
      "No. The cleanup runs in your browser on this page; nothing you paste here is uploaded. The same applies to conversion in the main tool today."),
     ("What does it cost?",
      "The cleanup preview is free with no sign-in. Conversion is Free up to 150,000 characters per conversion; Pro ($4.99/month or $39/year) removes the character cap and unlocks all 8 voices. The planned saved dictionary is not part of the current Pro entitlement.")],
    tool_html=CLEANUP_TOOL))



KDP_TOOL = """
<section class="tool" id="tool">
  <div class="row" style="margin-top:0">
    <label>Format <select id="kdp-format"><option value="ebook">Kindle eBook</option><option value="paperback" selected>Paperback (black ink)</option></select></label>
    <label>List price $ <input id="kdp-price" type="number" min="0" step="0.01" value="14.99" style="width:110px"></label>
    <label id="kdp-pages-wrap">Pages <input id="kdp-pages" type="number" min="24" max="828" step="1" value="300" style="width:90px"></label>
    <label id="kdp-trim-wrap">Trim <select id="kdp-trim"><option value="regular">Regular (up to 6.12 x 9 in)</option><option value="large">Large trim</option></select></label>
    <label id="kdp-mb-wrap" style="display:none">eBook file size MB <input id="kdp-mb" type="number" min="0" step="0.1" value="2" style="width:90px"></label>
    <label id="kdp-channel-wrap">Channel <select id="kdp-channel"><option value="amazon">Amazon store</option><option value="expanded">Expanded Distribution (40%)</option></select></label>
    <label>Copies / month <input id="kdp-copies" type="number" min="0" step="1" value="30" style="width:90px"></label>
  </div>
  <div class="grid" style="margin:18px 0 0">
    <div class="card"><h3>Royalty per copy</h3><p id="kdp-royalty" style="font-size:34px;font-weight:700;margin:6px 0">$4.39</p><p class="small" id="kdp-formula"></p></div>
    <div class="card"><h3>Estimated monthly royalties</h3><p id="kdp-monthly" style="font-size:34px;font-weight:700;margin:6px 0">$131.70</p><p class="small">Before tax withholding. Copies are your guess, not a forecast.</p></div>
    <div class="card"><h3>What KDP deducts</h3><p id="kdp-deduct" style="font-size:20px;font-weight:700;margin:6px 0"></p><p class="small" id="kdp-note"></p></div>
  </div>
  <p class="status" id="kdp-warn" aria-live="polite"></p>
  <p class="small">Amazon.com (US dollars), black-ink paperback, rules checked January 2027. Estimate only — KDP's own calculator and your bookshelf report are the final word. Not affiliated with Amazon.</p>
</section>
<div class="trust"><span>✓ Free, no sign-in</span><span>✓ eBook 70% / 35% bands</span><span>✓ Paperback printing cost included</span><span>✓ Runs in your browser</span></div>
<script>
(function(){
var $=function(id){return document.getElementById(id)};
function money(n){return (n<0?'-$':'$')+Math.abs(n).toFixed(2)}
function calc(){
  var fmt=$('kdp-format').value, price=Math.max(0,parseFloat($('kdp-price').value)||0),
      copies=Math.max(0,parseFloat($('kdp-copies').value)||0), royalty=0, warn='';
  $('kdp-pages-wrap').style.display=$('kdp-trim-wrap').style.display=$('kdp-channel-wrap').style.display=(fmt==='paperback'?'':'none');
  $('kdp-mb-wrap').style.display=(fmt==='ebook'?'':'none');
  if(fmt==='ebook'){
    var mb=Math.max(0,parseFloat($('kdp-mb').value)||0);
    if(price>=2.99&&price<=12.99){
      var delivery=Math.max(0.01,Math.round(mb*0.15*100)/100);
      royalty=0.70*(price-delivery);
      $('kdp-formula').textContent='70% x ('+money(price)+' - '+money(delivery)+' delivery)';
      $('kdp-deduct').textContent=money(delivery)+' delivery fee';
      $('kdp-note').textContent='$0.15 per MB on Amazon.com, 70% option only. The eBook must also be at least 20% cheaper than any print edition.';
    }else{
      royalty=0.35*price;
      $('kdp-formula').textContent='35% x '+money(price)+' (outside the 70% band)';
      $('kdp-deduct').textContent='No delivery fee at 35%';
      $('kdp-note').textContent='The 70% band on Amazon.com is $2.99 to $12.99 since 7 July 2026.';
      warn='Price cliff: at $12.99 a 2 MB eBook earns about $8.88; one cent higher it drops to the 35% rate, about $4.55. Below $2.99 the same drop applies.';
    }
  }else{
    var pages=Math.min(828,Math.max(24,parseInt($('kdp-pages').value)||24)), large=$('kdp-trim').value==='large';
    var print=pages<=110?(large?2.84:2.30):1.00+pages*(large?0.017:0.012);
    print=Math.round(print*100)/100;
    var expanded=$('kdp-channel').value==='expanded';
    var rate=expanded?0.40:(price>=9.99?0.60:0.50);
    royalty=rate*price-print;
    $('kdp-formula').textContent=Math.round(rate*100)+'% x '+money(price)+' - '+money(print)+' printing';
    $('kdp-deduct').textContent=money(print)+' printing cost';
    $('kdp-note').textContent=pages<=110?'Black ink, 24-110 pages: flat printing cost.':'Black ink: $1.00 + '+pages+' pages x '+(large?'$0.017':'$0.012')+'.';
    if(!expanded&&price<9.99)warn='Price cliff: paperbacks under $9.99 earn 50% on Amazon.com, at $9.99 they earn 60%. One cent can be worth a dollar a copy.';
    if(expanded)warn='Expanded Distribution pays 40% minus printing. Price for the Amazon store first; treat expanded sales as a bonus.';
    if(royalty<0)warn='Negative royalty: this price does not cover printing. KDP will not let you list below its minimum list price — raise the price or cut pages/trim.';
  }
  royalty=Math.round(royalty*100)/100;
  $('kdp-royalty').textContent=money(royalty);
  $('kdp-monthly').textContent=money(royalty*copies);
  $('kdp-warn').textContent=warn;
}
['kdp-format','kdp-price','kdp-pages','kdp-trim','kdp-mb','kdp-channel','kdp-copies'].forEach(function(id){
  $(id).addEventListener('input',calc);$(id).addEventListener('change',calc);});
calc();
})();
</script>
"""

urls.append(page("kdp-royalty-calculator",
    "KDP Royalty Calculator — eBook & Paperback Royalties (2027 Rules)",
    "Free KDP royalty calculator for Amazon.com: Kindle eBook 70% and 35% bands with delivery fee, paperback 60%/50% minus black-ink printing cost, Expanded Distribution and monthly estimate. No sign-in.",
    "KDP Royalty Calculator",
    "Pricing a self-published book is guessing until you see the per-copy number. Enter your list price above — the calculator applies the current Amazon.com rules, including the July 2026 change that raised the 70% eBook band to $12.99 and the paperback split at $9.99, so you can price with the cliffs in view instead of falling off them.",
    "book",
    """
<h2>The three formulas, in plain English</h2>
<table><tr><th>Format (Amazon.com)</th><th>Royalty per copy</th><th>When it applies</th></tr>
<tr><td>Kindle eBook, 70% option</td><td>70% x (list price - delivery fee)</td><td>List price $2.99-$12.99, and at least 20% below any print edition. Delivery is $0.15 per MB.</td></tr>
<tr><td>Kindle eBook, 35% option</td><td>35% x list price</td><td>Any price outside that band, or where the 70% conditions are not met. No delivery fee.</td></tr>
<tr><td>Paperback, Amazon store</td><td>60% x list price - printing cost</td><td>List price $9.99 or more.</td></tr>
<tr><td>Paperback, Amazon store</td><td>50% x list price - printing cost</td><td>List price $9.98 or less.</td></tr>
<tr><td>Paperback, Expanded Distribution</td><td>40% x list price - printing cost</td><td>Bookstores and libraries outside Amazon.</td></tr></table>
<p>Two of those rows are recent. Before 7 July 2026 the 70% eBook band stopped at $9.99; most royalty guides and calculators written before then will tell you a $12.99 eBook earns 35%, which is now wrong on Amazon.com. And the paperback rate is no longer a flat 60%: price a paperback at $9.98 and you have quietly taken a ten-point pay cut. If a calculator does not mention either change, do not trust its numbers.</p>
<h2>Printing cost: the part authors forget</h2>
<p>A paperback royalty is not 60% of the price. KDP prints each copy when it sells and takes that cost out of your share, so page count is a pricing decision, not just an editorial one. For black ink on white or cream paper sold on Amazon.com:</p>
<table><tr><th>Trim</th><th>24-110 pages</th><th>Over 110 pages</th></tr>
<tr><td>Regular (up to 6.12 x 9 in)</td><td>$2.30 flat</td><td>$1.00 + $0.012 per page</td></tr>
<tr><td>Large trim</td><td>$2.84 flat</td><td>$1.00 + $0.017 per page</td></tr></table>
<p>Worked example: a 300-page novel at regular trim costs $1.00 + 300 x $0.012 = $4.60 to print. At $14.99 it earns 60% x $14.99 - $4.60 = <strong>$4.39 a copy</strong>. The same book at $9.98 earns 50% x $9.98 - $4.60 = $0.39 — you would need to sell eleven copies to make what one $14.99 copy pays. Colour interiors cost far more per page than black ink; this calculator covers black ink only, so check KDP's own printing-cost calculator before pricing a colour book.</p>
<h2>The delivery fee and your file size</h2>
<p>On the 70% option KDP deducts $0.15 per megabyte of the converted eBook file before paying your 70%. A text-only novel is usually under 1 MB, so the fee is pennies. An image-heavy book is different: a 20 MB file pays $3.00 in delivery on every sale, which can erase the advantage of the 70% rate entirely. If your eBook is large, compress images before uploading and re-check the file size KDP reports — then run the numbers above with the real size, not a guess.</p>
<h2>Pricing without falling off a cliff</h2>
<div class="grid">
<div class="card"><h3>eBooks: stay in the band</h3><p>$2.99-$12.99 earns 70% minus delivery. Pricing at $13.99 to look premium costs you roughly half your per-copy income. If the market will not pay $12.99, the answer is rarely $0.99 at 35% either — that is $0.35 a copy before anyone has heard of you.</p></div>
<div class="card"><h3>Paperbacks: clear $9.99</h3><p>The 50%/60% split means a $9.99 paperback often out-earns a $12.99 one per copy once printing is counted, and it converts better. Price from the royalty you need, then check the sticker still looks like a book, not a toll.</p></div>
<div class="card"><h3>Count copies honestly</h3><p>The monthly figure above multiplies your royalty by a copy count you supply. It is arithmetic, not a forecast: most self-published books sell in single digits a month. Use it to compare prices, not to plan rent.</p></div>
</div>
<h2>Where an audiobook fits the same book</h2>
<p>Authors pricing a KDP book are usually deciding what else the same manuscript can earn. An audio edition is the usual second format, and it does not have to wait for a narrator budget: convert the EPUB you already have with the <a href="/epub-to-audiobook/">EPUB to audiobook converter</a>, clean names and headers first with the <a href="/pronunciation-dictionary/">pronunciation dictionary tool</a>, and listen to a chapter before you commit. Check your store's AI-narration disclosure rules before publishing any AI-narrated edition, and only convert books you own or have the rights to.</p>
<h2>Honest limits of this calculator</h2>
<p>Amazon.com in US dollars only. Other marketplaces have their own bands, thresholds and delivery fees, and eBook formulas there also subtract VAT included in the price. Black-ink paperbacks only; hardcover printing costs differ. Kindle Unlimited page reads, print replica, and tax withholding are not included. Rules checked January 2027 against KDP's published royalty and printing-cost pages — Amazon can change them, and your KDP bookshelf is always the final word. This site is not affiliated with Amazon or KDP.</p>
<p class="small">Related: <a href="/epub-to-audiobook/">EPUB to audiobook</a> · <a href="/ebook-to-audiobook/">Ebook to audiobook</a> · <a href="/pronunciation-dictionary/">Pronunciation dictionary &amp; PDF cleanup</a> · <a href="/pricing/">Pricing</a></p>
""",
    [("How much does KDP pay per book?",
      "On Amazon.com a Kindle eBook priced $2.99-$12.99 earns 70% of the list price minus a $0.15-per-MB delivery fee; outside that band it earns 35% with no delivery fee. A paperback at $9.99 or more earns 60% of list price minus printing cost, below $9.99 it earns 50% minus printing, and Expanded Distribution pays 40% minus printing."),
     ("Did the KDP 70% royalty band change?",
      "Yes. On 7 July 2026 Amazon raised the top of the 70% eBook band on Amazon.com from $9.99 to $12.99. Calculators and guides written before that date understate royalties for eBooks priced $10-$12.99."),
     ("How is KDP paperback printing cost calculated?",
      "For black ink on Amazon.com: $2.30 flat for 24-110 pages at regular trim ($2.84 large trim), then $1.00 plus $0.012 per page at regular trim or $0.017 per page at large trim. A 300-page regular-trim paperback costs $4.60 to print."),
     ("Why does my $9.98 paperback earn so little?",
      "Paperbacks listed under $9.99 earn a 50% royalty rate on Amazon.com instead of 60%, and printing cost still comes out of your share. At $9.99 the rate jumps to 60%, so one cent of list price can be worth about a dollar per copy."),
     ("Is this calculator free, and is it official?",
      "It is free with no sign-in and runs in your browser. It is not affiliated with Amazon or KDP; it applies KDP's published Amazon.com formulas as checked in January 2027, and your KDP bookshelf report is the final word.")],
    tool_html=KDP_TOOL))

# ---------------- Pricing / Terms / Privacy (no tool box duplication issue: keep tool for pricing too) ----------------
urls.append(page("pricing", "Pricing — Free to Start, Pro $4.99/month or $39/year",
    "EPUBtoAudiobook pricing: Free plan with 150,000 characters per conversion, Pro with no character cap $4.99/month or $39/year.",
    "Pricing",
    "Start free. Pro removes the character cap, unlocks all 8 voices and includes commercial use.",
    "book",
    PRICING_CARDS + """
<h2>Which plan fits you?</h2>
<p>Free is built for articles, papers and trying a book's first chapters. Pro is built for finishing books: no character cap, all 8 voices and commercial use today. Yearly is two months free versus monthly.</p>
""",
    [("What does Pro add?", "Pro ($4.99/month or $39/year) today removes the character cap, unlocks all 8 voices and includes commercial use. Free keeps its 150,000-character allowance."),
     ("Will the free version get capped later?",
      "The Free plan keeps its 150,000-character per-conversion allowance; Pro is the whole-book option."),
     ("How do I cancel Pro?",
      "Email hello@epubtoaudiobook.online with subject Cancel Pro at least 24 hours before renewal. Pro auto-renews until cancelled and access continues to the end of the paid period."),
     ("Do you offer refunds?",
      "Yes — 14-day full refund on Pro: email hello@epubtoaudiobook.online. The free version needs no payment at all.")]))

def simple(slug, title, desc, h1, body):
    url = DOMAIN + f"/{slug}/"
    nav = "".join(f'<a href="{u}">{n}</a>' for n, u in NAV)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css?v=20261231"></head><body>
<header><div class="wrap nav"><a class="logo" href="/">EPUB<span>to</span>Audiobook</a>
<span class="badge" id="plan-badge">Free · no sign-in</span><nav>{nav}</nav><span id="auth-slot"></span></div></header>
<main class="wrap"><h1>{h1}</h1>{body}</main>
<footer><div class="wrap cols">
<div><strong>EPUBtoAudiobook</strong></div>
<div><strong>Tools</strong>{''.join(f'<a href="{u}">{n}</a>' for n,u in NAV)}</div>
<div><strong>Company &amp; Support</strong><a href="/pricing/">Pricing</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a><p>Support email: <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--></p></div>
</div></footer><script src="/assets/account.js?v=20261231" defer></script></body></html>"""
    path = os.path.join(ROOT, slug, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(doc)
    return url

urls.append(simple("terms", "Terms of Service — EPUBtoAudiobook",
    "Terms for using EPUBtoAudiobook: convert only books you own or have rights to; DRM removal is not offered.",
    "Terms of Service", """
<p><em>Last updated: December 31, 2026.</em></p>
<h2>The service</h2>
<p>EPUBtoAudiobook converts EPUB, PDF and text files you provide into audio. The Free plan requires no account and allows up to 150,000 characters per conversion at standard speed with core voices, for personal use. Pro is a paid subscription ($4.99/month or $39/year) that today removes the character cap, unlocks all 8 voices and includes commercial use. The following are planned features (coming soon) and are not yet available: whole-book cloud conversion, more languages, batch library conversion, a pronunciation dictionary, project history, M4B mastering and (for yearly) a priority cloud queue. Planned features may change before launch, are not part of the current paid entitlement, and should not be relied on when deciding to buy Pro today. You may sign in with Google to see your plan and expiry; guests who pay at checkout claim Pro by signing in with the checkout email.</p>
<h2>Your content and rights</h2>
<p>Only convert books and documents you own or have the right to use. You are responsible for how you use the audio you generate, including store policies on AI narration if you publish it. We do not remove DRM and do not support DRM-protected files.</p>
<h2>Subscriptions, cancellation and refunds</h2>
<p>Pro auto-renews at $4.99/month or $39/year until cancelled. To cancel, email <!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--> with subject “Cancel Pro” at least 24 hours before renewal; access continues to the end of the paid period and no further charge is made. We offer a 14-day full refund on Pro — email the same address. If you breach these terms (for example by converting content you have no right to use), we may suspend or terminate your account and you remain liable for amounts due and for claims arising from your content.</p>
<h2>Availability</h2>
<p>Generation depends on your device and browser. We may update voices and features over time. The service is provided “as is” without warranties; to the extent permitted by law, our liability is limited to amounts you paid us in the preceding twelve months (zero for the free service).</p>
<h2>Privacy and your data rights</h2>
<p>Our <a href="/privacy/">Privacy Policy</a> forms part of these terms and explains what we collect and why. In summary: conversion currently runs on your device and your book files are not uploaded; if you sign in with Google we store your email, name, profile picture and plan/expiry to operate your account; payments are processed by Waffo and we do not store card numbers.</p>
<p>You have the right to access the personal data we hold about you, to ask us to correct inaccurate data, to request deletion of your account data, to object to or restrict certain processing, and to request a copy of your data in a portable format, in each case as provided by applicable law (including the GDPR and CCPA/CPRA where they apply). To exercise any of these rights, email <!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--> from your account email; we will respond within 30 days. Deleting your account does not refund a paid period already used, and we may retain transaction records where the law requires. We do not sell personal data, and your books are never used to train models.</p>
<h2>Contact</h2>
<p>Questions: <!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off-->.</p>"""))

urls.append(simple("privacy", "Privacy Policy — EPUBtoAudiobook",
    "EPUBtoAudiobook privacy: conversion runs on your device and your book files are not uploaded.",
    "Privacy Policy", """
<p><em>Last updated: December 31, 2026.</em></p>
<h2>Your files</h2>
<p>Today, on both Free and Pro, EPUB, PDF and text files you open here are parsed and narrated on your device and are not uploaded to our servers. Planned Pro cloud conversion is coming soon; when it launches, only the text needed to generate your audiobook will be uploaded for processing, and this policy will be updated before launch. The voice model is downloaded from a public CDN (jsDelivr / Hugging Face) on first use and cached by your browser.</p>
<h2>What we collect</h2>
<p>No account is required for free conversion. If you sign in with Google, we store your email, name, profile picture and plan/expiry to operate your account; payment is processed by Waffo and we do not store card numbers. Like most websites, our hosting provider (Cloudflare) processes standard request logs such as IP address and user agent to serve pages and prevent abuse. If you email us, we use your address only to reply and to operate cancellation/refund requests.</p>
<h2>Cookies</h2>
<p>Sign-in uses a session cookie to keep you logged in. The converter itself sets no tracking cookies. Your browser may cache the voice model and site assets so repeat visits are faster.</p>
<h2>Your data rights</h2>
<p>You may request access to, correction of, or deletion of the personal data we hold about you (account email, name, profile picture and plan/expiry), object to or restrict certain processing, and request a portable copy of your data, as provided by applicable law including the GDPR and CCPA/CPRA where they apply. Email <!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--> from your account email and we will respond within 30 days. We do not sell personal data, do not use your books to train models, and retain transaction records only as required by law.</p>
<h2>Contact</h2>
<p>Privacy questions: <!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off-->.</p>"""))

urls.append(simple("account", "Account — EPUBtoAudiobook",
    "Sign in with Google to see your EPUBtoAudiobook plan and Pro expiry.",
    "Your account", '<div id="account-box"><p>Loading…</p></div><p class="small">Free conversion needs no account. Pro: $4.99/month or $39/year — <a href="/pricing/">see pricing</a>.</p>'))
# favicon, robots, sitemap, headers, redirects
open(os.path.join(ROOT, "favicon.svg"), "w").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#b45309"/>'
    '<path d="M18 14h20a8 8 0 0 1 8 8v28H26a8 8 0 0 0-8 8z" fill="#faf6ee"/>'
    '<path d="M18 14v36a8 8 0 0 1 8-8h20" fill="none" stroke="#b45309" stroke-width="3"/>'
    '<circle cx="36" cy="30" r="4" fill="#b45309"/></svg>')
open(os.path.join(ROOT, "robots.txt"), "w").write(
    f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    pri = "1.0" if u == DOMAIN + "/" else "0.9"
    sm.append(f"<url><loc>{u}</loc><lastmod>2026-12-31</lastmod><priority>{pri}</priority></url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm))
open(os.path.join(ROOT, "_headers"), "w").write(
    "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
    "/assets/*\n  Cache-Control: public, max-age=3600\n")
open(os.path.join(ROOT, "README.md"), "w").write(
    "# EPUBtoAudiobook\n\nEPUB/PDF/text to audiobook converter — start free, Pro removes the character cap. "
    "(Kokoro-82M TTS). Live at https://epubtoaudiobook.online\n\n"
    "- Free: 150,000 characters per conversion, no sign-in\n- Pro: no character cap, all 8 voices, commercial use; no other Pro features are currently included\n"
    "- Chapter WAV downloads + M4B export with chapter markers\n"
    "- Pages: ai audiobook, epub/ebook/pdf/text to audiobook, audiobook maker/generator, epub to audio\n")
print("\n".join(urls))
