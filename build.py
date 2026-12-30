#!/usr/bin/env python3
"""Generate epubtoaudiobook.online static pages. One keyword per page, unique copy."""
import json, os, html

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://epubtoaudiobook.online"
NAV = [("EPUB", "/epub-to-audiobook/"), ("Ebook", "/ebook-to-audiobook/"), ("PDF", "/pdf-to-audiobook/"),
       ("Text", "/text-to-audiobook/"), ("Maker", "/audiobook-maker/"),
       ("Generator", "/ai-audiobook-generator/"), ("Pricing", "/pricing/")]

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
  <p class="status" id="status">Free plan: standard speed, up to 150,000 characters per conversion. Pro removes the cap for whole books. Cloud conversion is coming soon.</p>
</section>
<div class="trust"><span>✓ Start free — no account</span><span>✓ Real chapters, WAV + M4B</span><span>✓ 4 core voices free · all 8 voices with Pro</span><span>✓ Pro: no character cap</span></div>
<script>document.getElementById('speed').addEventListener('input',e=>document.getElementById('speed-val').textContent=(+e.target.value).toFixed(2)+'×');</script>
"""

def faq_html(faqs):
    items = "".join(f"<details><summary>{html.escape(q)}</summary><p>{a}</p></details>" for q, a in faqs)
    return f"<h2>Frequently asked questions</h2>{items}"

def page(slug, title, desc, h1, lede, accept, body, faqs, schema_type="WebApplication"):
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
<link rel="stylesheet" href="/assets/style.css">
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
{tool_box(accept)}
{body}
{faq_html(faqs)}
</main>
<footer><div class="wrap cols">
<div><strong>EPUBtoAudiobook</strong><p class="small">Turn books you own into audiobooks<br>you can listen to anywhere.</p></div>
<div><strong>Tools</strong>{''.join(f'<a href="{u}">{n}</a>' for n,u in NAV)}</div>
<div><strong>Company &amp; Support</strong><a href="/pricing/">Pricing</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a><p>Support email: <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--></p></div>
</div><div class="wrap small">Only convert books you own or have the right to use. DRM-protected files are not supported and we do not remove DRM.</div></footer>
<script src="/assets/app.js" defer></script><script src="/assets/account.js" defer></script>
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
<ul><li>Everything in Free, without the character cap</li><li>All 8 voices unlocked</li><li>Chapter WAV + M4B export</li><li>Commercial use included</li><li>Coming soon (planned): cloud whole-book conversion</li><li>Coming soon (planned): batch library conversion, more languages</li><li>Coming soon (planned): pronunciation dictionary, project history, M4B mastering</li></ul>
<button class="btn" data-buy="monthly">Upgrade to Pro</button></div>
<div class="price best"><span class="tag">Best value</span><h3>Pro Yearly</h3><div class="amt">$39 USD per year</div><p class="small">about $3.25/month · two months free</p>
<ul><li>Everything in Pro Monthly</li><li>Coming soon (planned): priority cloud queue</li><li>Coming soon (planned): early access to new voices</li><li>Best price for weekly converters</li></ul>
<button class="btn" data-buy="yearly">Upgrade to Pro Yearly</button></div>
</div>
<p data-pay-note><strong>Subscription terms:</strong> Pro Monthly costs $4.99 USD per month and Pro Yearly costs $39 USD per year. Your subscription auto-renews at the same price at the end of each billing period until you cancel. To cancel, email <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--> with subject "Cancel Pro" at least 24 hours before renewal; access continues to the end of the paid period and no further charge is made. 14-day full refund. Secure checkout by Waffo.</p>
<p><strong>Questions or support?</strong> Contact us at <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--> — we reply by email.</p>
<h2>Compare plans</h2>
<table><tr><th></th><th>Free</th><th>Pro</th></tr>
<tr><td>Characters per conversion</td><td>150,000</td><td>No cap — whole books</td></tr>
<tr><td>Speed</td><td>Standard</td><td>Standard (cloud fast lane coming soon; yearly priority queue planned)</td></tr>
<tr><td>Voices</td><td>4 core voices</td><td>All 8 voices (more languages coming soon)</td></tr>
<tr><td>Batch library conversion</td><td>—</td><td>Coming soon (planned)</td></tr>
<tr><td>Pronunciation dictionary &amp; chapter editor</td><td>—</td><td>Coming soon (planned)</td></tr>
<tr><td>Export</td><td>Chapter WAV + M4B</td><td>Chapter WAV + M4B (mastering with cover &amp; metadata coming soon)</td></tr>
<tr><td>Project history</td><td>—</td><td>Coming soon (planned)</td></tr>
<tr><td>Use</td><td>Personal</td><td>Commercial use included</td></tr></table>
"""

urls = []

# ---------------- Home: ai audiobook hub ----------------
urls.append(page("", "AI Audiobook — Turn EPUB, PDF & Ebooks into Audiobooks",
    "Create an AI audiobook from an EPUB, ebook, PDF or text file you own. Start free; Pro removes the character cap with chapter WAV and M4B export.",
    "AI Audiobook",
    "Turn a book you own into an AI audiobook and listen anywhere. Start free with no account — upgrade to Pro when you want a whole novel converted without the character cap. Comparing generator plans and limits? See the <a href=\"/ai-audiobook-generator/\">AI audiobook generator</a> page.",
    "book",
    """
<h2>Free to start, Pro when the book is long</h2>
<p>The Free plan converts up to 150,000 characters at a time at standard speed — plenty for articles, papers and the first chapters of a novel. When you want the whole book in one conversion, <strong>Pro</strong> removes the character cap and unlocks all 8 voices and commercial use. Planned (coming soon): cloud whole-book conversion, batch library conversion, more languages, pronunciation dictionary, project history and M4B mastering. No credits to count, no per-character meter — one flat price.</p>
<div class="grid">
<div class="card"><h3>Whole books with Pro</h3><p>Free converts up to 150,000 characters at a time; Pro removes the cap so the entire book converts in one go. Cloud conversion is coming soon (planned).</p></div>
<div class="card"><h3>Real chapters, real files</h3><p>Chapters are detected from the book structure, renamed if you like, then exported as individual WAV files or one M4B with chapter markers for Apple Books and VLC.</p></div>
<div class="card"><h3>Natural voices, more with Pro</h3><p>Four core voices free, all 8 voices with Pro. More languages are coming soon (planned). Preview with the sample chapter before committing to a whole book.</p></div>
</div>
<h2>Which format should you start from?</h2>
<table><tr><th>Source</th><th>Best for</th><th>Watch out for</th></tr>
<tr><td><a href="/epub-to-audiobook/">EPUB</a></td><td>Novels and ebooks — cleanest chapters</td><td>Must be DRM-free</td></tr>
<tr><td><a href="/ebook-to-audiobook/">Ebook</a></td><td>Any DRM-free ebook you own</td><td>Kindle AZW/KFX not supported</td></tr>
<tr><td><a href="/pdf-to-audiobook/">PDF</a></td><td>Reports, papers, course packs</td><td>Scanned PDFs need OCR first</td></tr>
<tr><td><a href="/text-to-audiobook/">Plain text</a></td><td>Articles, drafts, pasted chapters</td><td>Add “Chapter N” lines for splitting</td></tr></table>
<h2>Pricing</h2>""" + PRICING_CARDS,
    [("What does the Free plan include?",
      "Up to 150,000 characters per conversion at standard speed, 4 core voices, chapter WAV downloads and basic M4B export — no account needed. Pro removes the character cap and unlocks all 8 voices. Cloud conversion is coming soon (planned)."),
     ("Why upgrade to Pro?",
      "Today Pro removes the character cap, unlocks all 8 voices and includes commercial use. Planned (coming soon): cloud whole-book conversion, batch library conversion, more languages, pronunciation dictionary, project history and M4B mastering."),
     ("What audio format do I get?",
      "Each chapter downloads as a WAV file, and you can export the whole book as a single M4B with chapter markers that Apple Books, VLC and most audiobook players understand."),
     ("Can I convert a Kindle book?",
      "Only if you have a DRM-free EPUB of it. We do not remove DRM, and Kindle AZW/KFX files are not supported. Public-domain books from Project Gutenberg work perfectly."),
     ("How long does a novel take?",
      "Roughly 850 characters become one minute of audio. On the Free plan generation runs at standard speed, chapter by chapter, and finished chapters download immediately. Pro removes the character cap for the whole book; cloud conversion is coming soon (planned).")]))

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
<p>Academic papers on a walk, compliance manuals at 1.2×, a thesis draft read back to catch clumsy sentences, and long reports you would otherwise skim. Generate the chapters you need first, or let Pro remove the cap for the whole document. Batch conversion is coming soon (planned).</p>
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
      "Conversion happens on your device today. Planned Pro cloud conversion, when it launches, will upload only the text needed to generate your audiobook."),
     ("What if the voice mispronounces names?",
      "Respell the name phonetically in the pasted text (for example “Hermione” → “Her-my-oh-nee”). A Pro pronunciation dictionary is planned (coming soon) to handle this properly.")]))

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
      "Generation runs at standard speed, chapter by chapter. Pro removes the character cap; cloud conversion is coming soon (planned)."),
     ("What format do audiobook apps want?",
      "M4B with chapter markers — exactly what the export button produces. Chapter WAVs are your lossless masters."),
     ("Can different characters have different voices?",
      "Free uses one narrator per book. Multi-voice casting is planned (coming soon) for Pro."),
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
<p>Load a book, check the chapters, pick a voice, generate. The Free plan converts up to 150,000 characters at a time at standard speed — enough for long articles and a good run of chapters. Pro removes the character cap and unlocks all 8 voices today. Planned (coming soon): cloud conversion, batch library conversion, more languages and M4B mastering.</p>
<table><tr><th></th><th>Free</th><th>Pro</th></tr>
<tr><td>Per conversion</td><td>150,000 characters</td><td>Whole books, no cap</td></tr>
<tr><td>Speed</td><td>Standard, chapter by chapter</td><td>Standard (cloud fast lane coming soon)</td></tr>
<tr><td>Voices</td><td>4 core voices</td><td>All 8 voices (more languages coming soon)</td></tr>
<tr><td>Batch &amp; history</td><td>One book at a time</td><td>Coming soon (planned)</td></tr>
<tr><td>Output</td><td>Chapter WAV + M4B</td><td>Chapter WAV + M4B (mastering coming soon)</td></tr></table>
<h2>When Pro is worth paying for</h2>
<p>If you convert books weekly and want no character cap, all 8 voices and commercial use today — with cloud conversion, more languages, a pronunciation dictionary and batch queue planned (coming soon) — Pro ($4.99/month or $39/year) is the whole-book option — one flat price, no credits to count. Compare starting formats on the <a href="/epub-to-audiobook/">EPUB</a>, <a href="/pdf-to-audiobook/">PDF</a> and <a href="/text-to-audiobook/">text</a> pages.</p>
""",
    [("What are the Free plan limits?",
      "150,000 characters per conversion, standard speed, 4 core voices, one book at a time. Pro removes the cap for whole books. Cloud conversion is coming soon."),
     ("How natural are the voices?",
      "Far better than classic robotic TTS — natural pacing and intonation in American and British voices. Preview with the sample chapter."),
     ("Can I convert a whole novel?",
      "Yes — on Free in chapter batches of up to 150,000 characters, or with Pro, which removes the cap. Cloud conversion is coming soon (planned)."),
     ("Which languages are supported?",
      "Free voices are English (American and British). Pro unlocks all 8 voices; more languages are coming soon (planned)."),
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
      "Conversion is heavy for mobile CPUs; a laptop is recommended. Planned Pro cloud conversion will work from any device when it launches."),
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
      "Free converts up to 150,000 characters per conversion at standard speed, chapter by chapter. Pro removes the character cap for the whole book; cloud conversion is coming soon (planned)."),
     ("Where do I listen to the finished audiobook?",
      "Export the M4B and open it in Apple Books or VLC — chapter markers and position memory work like a commercial audiobook. Chapter WAVs play anywhere.")]))

# ---------------- Pricing / Terms / Privacy (no tool box duplication issue: keep tool for pricing too) ----------------
urls.append(page("pricing", "Pricing — Free to Start, Pro $4.99/month or $39/year",
    "EPUBtoAudiobook pricing: Free plan with 150,000 characters per conversion, Pro with no character cap $4.99/month or $39/year.",
    "Pricing",
    "Start free. Pro removes the cap and unlocks all 8 voices; cloud and batch conversion are coming soon (planned).",
    "book",
    PRICING_CARDS + """
<h2>Which plan fits you?</h2>
<p>Free is built for articles, papers and trying a book's first chapters. Pro is built for finishing books: no character cap, all 8 voices and commercial use today. Planned (coming soon): cloud fast lane, batch library conversion, pronunciation dictionary, project history, M4B mastering and (yearly) priority queue. Yearly is two months free versus monthly.</p>
""",
    [("What does Pro add?", "Pro ($4.99/month or $39/year) today removes the character cap, unlocks all 8 voices and includes commercial use. Planned (coming soon): cloud generation, more languages, a pronunciation dictionary, batch queue and (yearly) priority queue. Free keeps its 150,000-character allowance."),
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
<link rel="stylesheet" href="/assets/style.css"></head><body>
<header><div class="wrap nav"><a class="logo" href="/">EPUB<span>to</span>Audiobook</a>
<span class="badge" id="plan-badge">Free · no sign-in</span><nav>{nav}</nav><span id="auth-slot"></span></div></header>
<main class="wrap"><h1>{h1}</h1>{body}</main>
<footer><div class="wrap cols">
<div><strong>EPUBtoAudiobook</strong></div>
<div><strong>Tools</strong>{''.join(f'<a href="{u}">{n}</a>' for n,u in NAV)}</div>
<div><strong>Company &amp; Support</strong><a href="/pricing/">Pricing</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a><p>Support email: <!--email_off--><!--email_off--><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a><!--/email_off--><!--/email_off--></p></div>
</div></footer><script src="/assets/account.js" defer></script></body></html>"""
    path = os.path.join(ROOT, slug, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(doc)
    return url

urls.append(simple("terms", "Terms of Service — EPUBtoAudiobook",
    "Terms for using EPUBtoAudiobook: convert only books you own or have rights to; DRM removal is not offered.",
    "Terms of Service", """
<p><em>Last updated: December 30, 2026.</em></p>
<h2>The service</h2>
<p>EPUBtoAudiobook converts EPUB, PDF and text files you provide into audio. The Free plan requires no account and allows up to 150,000 characters per conversion at standard speed with core voices, for personal use. Pro is a paid subscription ($4.99/month or $39/year) that today removes the character cap, unlocks all 8 voices and includes commercial use. The following are planned features (coming soon) and are not yet available: whole-book cloud conversion, more languages, batch library conversion, a pronunciation dictionary, project history, M4B mastering and (for yearly) a priority cloud queue. Planned features may change before launch and are not part of the current paid entitlement. You may sign in with Google to see your plan and expiry; guests who pay at checkout claim Pro by signing in with the checkout email.</p>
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
    "EPUBtoAudiobook privacy: conversion runs on your device today; planned cloud conversion will upload only the text needed.",
    "Privacy Policy", """
<p><em>Last updated: December 30, 2026.</em></p>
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
    sm.append(f"<url><loc>{u}</loc><lastmod>2026-12-30</lastmod><priority>{pri}</priority></url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm))
open(os.path.join(ROOT, "_headers"), "w").write(
    "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
    "/assets/*\n  Cache-Control: public, max-age=86400\n")
open(os.path.join(ROOT, "README.md"), "w").write(
    "# EPUBtoAudiobook\n\nEPUB/PDF/text to audiobook converter — start free, Pro removes the character cap. "
    "(Kokoro-82M TTS). Live at https://epubtoaudiobook.online\n\n"
    "- Free: 150,000 characters per conversion, no sign-in\n- Pro: no character cap, all 8 voices, commercial use; cloud/batch/mastering coming soon (planned)\n"
    "- Chapter WAV downloads + M4B export with chapter markers\n"
    "- Pages: ai audiobook, epub/ebook/pdf/text to audiobook, audiobook maker/generator, epub to audio\n")
print("\n".join(urls))
