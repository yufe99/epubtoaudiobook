#!/usr/bin/env python3
"""Generate epubtoaudiobook.online static pages. One keyword per page, unique copy."""
import json, os, html

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://epubtoaudiobook.online"
NAV = [("EPUB", "/epub-to-audiobook/"), ("PDF", "/pdf-to-audiobook/"),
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
    <p>EPUB, PDF or TXT · processed 100% in your browser · no upload, no sign-in</p>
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
    <button class="btn" id="generate" type="button">Generate audiobook — free</button>
    <button class="btn ghost" id="m4b" type="button" disabled>Export M4B with chapters</button>
  </div>
  <div class="progress" id="progress"><div class="bar"><i id="bar-fill"></i></div></div>
  <p class="status" id="status">Free forever in your browser. First generation downloads the ~90 MB voice model once, then it is cached.</p>
</section>
<div class="trust"><span>✓ No upload — files stay on your device</span><span>✓ Whole books, no character cap</span><span>✓ Chapter WAV + M4B export</span><span>✓ No account needed</span></div>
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
<span class="badge">Free · no sign-in</span>
<nav>{nav}</nav>
</div></header>
<main class="wrap">
<h1>{h1}</h1>
<p class="lede">{lede}</p>
{tool_box(accept)}
{body}
{faq_html(faqs)}
</main>
<footer><div class="wrap cols">
<div><strong>EPUBtoAudiobook</strong><p class="small">Turn books you own into audiobooks,<br>privately, in your browser.</p></div>
<div><strong>Tools</strong>{''.join(f'<a href="{u}">{n}</a>' for n,u in NAV)}</div>
<div><strong>Company</strong><a href="/pricing/">Pricing</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a></div>
</div><div class="wrap small">Only convert books you own or have the right to use. DRM-protected files are not supported and we do not remove DRM.</div></footer>
<script src="/assets/app.js" defer></script>
</body></html>"""
    path = os.path.join(ROOT, slug, "index.html") if slug else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(doc)
    return url

PRICING_CARDS = """
<div class="price-grid">
<div class="price"><h3>Free</h3><div class="amt">$0</div><p class="small">forever, in your browser</p>
<ul><li>Unlimited whole books (EPUB / PDF / TXT)</li><li>8 Kokoro voices, speed control</li><li>Chapter WAV downloads</li><li>M4B export with chapter markers</li><li>No upload, no account</li></ul>
<a class="btn" href="#tool">Start converting</a></div>
<div class="price"><h3>Pro Monthly</h3><div class="amt">$4.99<span class="small">/month</span></div><p class="small">cloud fast lane — opening soon</p>
<ul><li>Everything in Free</li><li>Cloud generation, much faster than your device</li><li>More voices &amp; languages</li><li>Pronunciation dictionary &amp; chapter editor</li><li>Batch-convert a whole library</li></ul>
<a class="btn ghost" href="mailto:hello@epubtoaudiobook.online?subject=Pro%20waitlist">Join the waitlist</a></div>
<div class="price best"><span class="tag">Best value</span><h3>Pro Yearly</h3><div class="amt">$39<span class="small">/year</span></div><p class="small">about $3.25/month — opening soon</p>
<ul><li>Everything in Pro Monthly</li><li>Two months free vs monthly</li><li>Priority cloud queue</li><li>Early access to new voices</li></ul>
<a class="btn ghost" href="mailto:hello@epubtoaudiobook.online?subject=Pro%20waitlist">Join the waitlist</a></div>
</div>
<p class="small">Pro checkout is not open yet — the free browser version above is fully working today, with no character cap. Email <a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a> to join the waitlist and we will tell you when cloud generation launches.</p>
"""

urls = []

# ---------------- Home: ai audiobook hub ----------------
urls.append(page("", "AI Audiobook Generator — Free, Whole Books, No Upload",
    "Turn an EPUB, PDF or text file into a full AI audiobook free in your browser. No upload, no character cap, chapter WAV and M4B export.",
    "AI Audiobook Generator",
    "Drop in a book you own and listen to it. The voice runs entirely in your browser, so whole novels convert free — no upload, no credits, no account.",
    "book",
    """
<h2>Why a browser voice changes the math</h2>
<p>Cloud audiobook services charge by the character because every minute of speech costs them GPU time — which is why free tiers stop at a chapter or two. This site runs <strong>Kokoro-82M</strong>, an open-weight voice model, on your own device instead. Your computer does the work, so there is nothing to meter: a 300-page novel costs the same as a short story, namely nothing. The trade-off is speed — generation runs at roughly real time or faster on a modern laptop, chapter by chapter, and you can download each chapter as soon as it finishes.</p>
<div class="grid">
<div class="card"><h3>Private by construction</h3><p>Your EPUB or PDF is parsed and narrated locally. The file never leaves your device, so manuscripts, course readers and personal documents stay personal.</p></div>
<div class="card"><h3>Real chapters, real files</h3><p>Chapters are detected from the book structure, renamed if you like, then exported as individual WAV files or one M4B with chapter markers for Apple Books and VLC.</p></div>
<div class="card"><h3>Eight natural voices</h3><p>American and British voices, male and female, with speed control. Preview with the sample chapter before committing to a whole book.</p></div>
</div>
<h2>Which format should you start from?</h2>
<table><tr><th>Source</th><th>Best for</th><th>Watch out for</th></tr>
<tr><td><a href="/epub-to-audiobook/">EPUB</a></td><td>Novels and ebooks — cleanest chapters</td><td>Must be DRM-free</td></tr>
<tr><td><a href="/pdf-to-audiobook/">PDF</a></td><td>Reports, papers, course packs</td><td>Scanned PDFs need OCR first</td></tr>
<tr><td><a href="/text-to-audiobook/">Plain text</a></td><td>Articles, drafts, pasted chapters</td><td>Add “Chapter N” lines for splitting</td></tr></table>
<h2>Pricing</h2>""" + PRICING_CARDS,
    [("Is the AI audiobook generator really free for a whole book?",
      "Yes. Speech is synthesized on your device with the open-weight Kokoro-82M model, so there is no per-character cost to pass on. There is no cap on book length; long books simply take longer, and finished chapters can be downloaded while the rest generate."),
     ("Does my book get uploaded to a server?",
      "No. Parsing and narration happen in your browser tab. The only download is the voice model itself (about 90 MB, once, then cached)."),
     ("What audio format do I get?",
      "Each chapter downloads as a WAV file, and you can export the whole book as a single M4B with chapter markers that Apple Books, VLC and most audiobook players understand."),
     ("Can I convert a Kindle book?",
      "Only if you have a DRM-free EPUB of it. We do not remove DRM, and Kindle AZW/KFX files are not supported. Public-domain books from Project Gutenberg work perfectly."),
     ("How long does a novel take?",
      "Roughly 850 characters become one minute of audio. On a modern laptop generation is around real-time or faster after the one-time model download, so expect a 10-hour novel to take a few hours — start it, download early chapters, and listen while the rest finish.")]))

# ---------------- EPUB ----------------
urls.append(page("epub-to-audiobook", "EPUB to Audiobook — Free Converter, Whole Book, No Upload",
    "Convert a DRM-free EPUB to an audiobook free in your browser. Automatic chapters, 8 voices, WAV per chapter and M4B export. No upload, no sign-in.",
    "EPUB to Audiobook",
    "The cleanest way to listen to an ebook: chapters come straight from the EPUB structure, and the whole conversion happens on your device.",
    "EPUB",
    """
<h2>How EPUB conversion works here</h2>
<p>An EPUB is a zip of XHTML files with a spine that lists them in reading order. The converter unzips your file in the browser, walks the spine, strips navigation and styling, and treats each document as a chapter — using its first heading as the chapter title. Cover, copyright and table-of-contents pages are skipped automatically because they contain almost no prose. You can rename chapters, uncheck front matter you don't want read aloud, and only then spend generation time.</p>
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
      "No artificial limit. Very large books are bounded by your device's memory and patience; generating in batches of chapters is the practical approach."),
     ("Can I listen on my phone?",
      "Yes — export the M4B and open it in Apple Books, or copy the chapter WAVs to any player. The M4B carries chapter markers, so skipping works like a commercial audiobook."),
     ("What voice should I pick for a novel?",
      "Heart (warm American female) is the default for fiction. George suits British settings; Fenrir's deeper register works for thrillers. Use the sample chapter to compare before a long run.")]))

# ---------------- PDF ----------------
urls.append(page("pdf-to-audiobook", "PDF to Audiobook — Listen to PDFs Free, No Upload",
    "Turn a PDF into an audiobook free in your browser: text extraction, chapter splitting, 8 voices, WAV and M4B export. Scanned PDFs need OCR first.",
    "PDF to Audiobook",
    "Reports, papers and course packs are easier to finish by ear. Extract the text, split it into chapters, and narrate it locally — nothing is uploaded.",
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
<p>Academic papers on a walk, compliance manuals at 1.2×, a thesis draft read back to catch clumsy sentences, and long reports you would otherwise skim. Because everything runs locally, confidential documents never touch a server — the main reason to prefer this over cloud PDF readers for work material.</p>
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
urls.append(page("text-to-audiobook", "Text to Audiobook — Paste Text, Get Chaptered Audio Free",
    "Paste any text and turn it into a chaptered audiobook free in your browser. Automatic chapter splitting, 8 voices, WAV and M4B download.",
    "Text to Audiobook",
    "Articles, drafts, fan fiction, lecture notes — paste the text, mark chapters with “Chapter 1” lines, and listen instead of reading.",
    "text file",
    """
<h2>Formatting text for clean chapters</h2>
<p>The splitter looks for lines that start with <strong>Chapter</strong>, <strong>Part</strong>, <strong>Book</strong> or <strong>Section</strong> followed by a number (Arabic or Roman). Everything before the first heading becomes an opening chapter. No headings at all? Long text is divided into roughly 9,000-character parts at paragraph breaks — about ten minutes of audio each, a comfortable listening chunk. Short pastes stay as a single track.</p>
<h2>What people paste here</h2>
<div class="grid">
<div class="card"><h3>Your own drafts</h3><p>Hearing a chapter read aloud exposes repeated words, missing transitions and dialogue that doesn't sound like speech.</p></div>
<div class="card"><h3>Long articles</h3><p>Copy the article body, paste, generate — a private podcast episode for your commute, with no app or account.</p></div>
<div class="card"><h3>Study material</h3><p>Lecture notes and revision summaries narrated at 1.15×, replayed until they stick.</p></div>
</div>
<h2>Text vs EPUB vs PDF</h2>
<p>Pasted text gives you total control over what gets read — no front matter, no footnotes, no page furniture. If the source is a whole ebook, <a href="/epub-to-audiobook/">EPUB conversion</a> saves the copy-pasting and keeps real chapter titles. For documents, start from the <a href="/pdf-to-audiobook/">PDF page</a>.</p>
""",
    [("How much text can I paste?",
      "As much as your browser tab can hold — whole novels paste fine. Generation time, not a character cap, is the limit."),
     ("How do I control chapter breaks?",
      "Put “Chapter 1”, “Chapter 2” (etc.) on their own lines. Those lines become chapter titles and are read aloud at the start of each track."),
     ("Can I upload a .txt or .md file instead?",
      "Yes — drop it on the box above. Markdown files work; formatting symbols are mostly ignored by the voice."),
     ("Does pasted text leave my device?",
      "No. Like file conversion, narration runs locally in your browser."),
     ("What if the voice mispronounces names?",
      "Respell the name phonetically in the pasted text (for example “Hermione” → “Her-my-oh-nee”). The Pro pronunciation dictionary will handle this properly when it launches.")]))

# ---------------- Maker ----------------
urls.append(page("audiobook-maker", "Audiobook Maker — Make an Audiobook from Your Book, Free",
    "Make a complete audiobook from your EPUB, PDF or text free in your browser: chapters, voices, WAV downloads and M4B export with markers.",
    "Audiobook Maker",
    "For authors and readers alike: turn a finished manuscript or a favorite ebook into a chaptered audiobook you can keep, share with beta readers, or sell later.",
    "manuscript",
    """
<h2>Making an audiobook, step by step</h2>
<div class="grid">
<div class="card"><h3>1. Load the book</h3><p>EPUB gives the cleanest chapters; PDF and pasted text work too. Front matter is detected and can be unchecked.</p></div>
<div class="card"><h3>2. Cast the voice</h3><p>Eight voices, American and British. Test with the sample, then generate one real chapter before committing to the whole book.</p></div>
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
      "Generation is around real-time or faster per chapter on a modern laptop. A 10-hour book is an overnight or background-tab job; chapters download as they finish."),
     ("What format do audiobook apps want?",
      "M4B with chapter markers — exactly what the export button produces. Chapter WAVs are your lossless masters."),
     ("Can different characters have different voices?",
      "Not in the free browser version — one narrator per book. Multi-voice casting is on the Pro roadmap."),
     ("My manuscript is in Word. What do I do?",
      "Export it to EPUB (Word, Scrivener and Calibre all can) for clean chapters, or paste the text with “Chapter N” headings.")]))

# ---------------- Generator ----------------
urls.append(page("ai-audiobook-generator", "AI Audiobook Generator — Unlimited Free, Runs in Your Browser",
    "An AI audiobook generator with no credits and no upload: Kokoro-82M narrates whole EPUB, PDF and text books locally. WAV + M4B export.",
    "AI Audiobook Generator",
    "Most generators meter every character. This one runs the voice model on your device, so generating a whole book is free and private.",
    "book",
    """
<h2>How the generator works</h2>
<p>On your first generation, the browser downloads the Kokoro-82M voice model (about 90 MB, cached afterwards) and runs it in a background worker using WebAssembly. Text is split into sentences, synthesized one by one, and stitched into chapter audio. Because inference happens on your hardware, there is no queue, no credit balance, and no server copy of your book. The honest trade-off: a cloud GPU is faster, which is what the upcoming Pro fast lane is for.</p>
<table><tr><th></th><th>This generator (Free)</th><th>Typical cloud generator</th></tr>
<tr><td>Whole-book cost</td><td>$0, unlimited</td><td>Credits per character; free tier ≈ a chapter</td></tr>
<tr><td>Your file</td><td>Never leaves your device</td><td>Uploaded to their servers</td></tr>
<tr><td>Speed</td><td>~Real-time on your laptop</td><td>Faster, cloud GPUs</td></tr>
<tr><td>Voices</td><td>8 Kokoro voices</td><td>Varies, often more languages</td></tr>
<tr><td>Output</td><td>Chapter WAV + M4B markers</td><td>Often MP3 only</td></tr></table>
<h2>When cloud is worth paying for</h2>
<p>If you convert books weekly, need languages beyond English, or want a pronunciation dictionary and batch queue, Pro ($4.99/month or $39/year, opening soon) moves generation to cloud GPUs with more voices. Until then, the free generator above is the whole product — not a demo. Compare starting formats on the <a href="/epub-to-audiobook/">EPUB</a>, <a href="/pdf-to-audiobook/">PDF</a> and <a href="/text-to-audiobook/">text</a> pages.</p>
""",
    [("Why is there no character limit?",
      "Because your device does the synthesis. Cloud services meter characters to cover GPU costs; local generation has no marginal cost to meter."),
     ("What is Kokoro-82M?",
      "An open-weight text-to-speech model with 82 million parameters, released under the Apache 2.0 license. It runs in the browser via ONNX/WebAssembly and sounds far better than classic robotic TTS."),
     ("Does it work offline?",
      "After the first model download, generation works offline in the same browser — handy on flights. Reloading the page itself needs a connection unless cached."),
     ("Which languages are supported?",
      "The free voices are English (American and British). More languages are planned for Pro cloud generation."),
     ("Is my book used to train anything?",
      "No. Nothing is uploaded, so there is nothing to train on.")]))

# ---------------- EPUB to audio ----------------
urls.append(page("epub-to-audio", "EPUB to Audio — Convert Ebooks to MP3-Style Audio Files Free",
    "Convert EPUB to audio files free in your browser: chapter WAV downloads or one M4B. No upload, no sign-in, whole books supported.",
    "EPUB to Audio",
    "Just need the audio files? Convert an EPUB chapter by chapter and download WAV tracks — or one M4B for your audiobook app.",
    "EPUB",
    """
<h2>WAV chapters or a single M4B?</h2>
<p>Chapter WAVs are lossless masters: easy to rename, reorder, trim, or drop into any player or editor. The M4B export compresses everything into one AAC file with chapter markers — far smaller, and it remembers your position in Apple Books and similar apps. Generate once, export both ways; the M4B button unlocks as soon as at least one chapter exists.</p>
<h2>From ebook to earbuds in four steps</h2>
<div class="grid">
<div class="card"><h3>Drop the EPUB</h3><p>Chapters are read from the book's spine; cover and contents pages are skipped.</p></div>
<div class="card"><h3>Pick a voice</h3><p>Eight voices with speed control. The sample chapter takes seconds to preview.</p></div>
<div class="card"><h3>Generate</h3><p>Chapters narrate locally, one by one. Download each as it lands.</p></div>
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
      "It can, but generation is heavy for mobile CPUs and the model download is ~90 MB. A laptop is strongly recommended for whole books."),
     ("Is the audio mine to keep?",
      "Yes. Files are generated on your device from your book; keep, copy and back them up freely.")]))

# ---------------- Pricing / Terms / Privacy (no tool box duplication issue: keep tool for pricing too) ----------------
urls.append(page("pricing", "Pricing — Free Forever, Pro $4.99/month or $39/year",
    "EPUBtoAudiobook pricing: unlimited free browser conversion, Pro cloud fast lane $4.99/month or $39/year opening soon.",
    "Pricing",
    "The browser version is free forever with no character cap. Pro adds cloud speed and more voices when it opens.",
    "book",
    PRICING_CARDS + """
<h2>Why free can be unlimited</h2>
<p>Your device runs the voice model, so a whole book costs us nothing to generate. Pro exists for people who would rather rent our GPUs: faster-than-real-time cloud generation, more voices and languages, a pronunciation dictionary, and batch conversion. Until Pro opens, everything on this site — chapters, WAV, M4B — is free.</p>
""",
    [("When does Pro open?",
      "Cloud generation is in development. Join the waitlist by email and we will notify you at launch; founding pricing is $4.99/month or $39/year."),
     ("Will the free version get capped later?",
      "No. Local generation has no marginal cost, so the free tier stays unlimited."),
     ("How do I cancel Pro?",
      "Pro is not on sale yet, so there is nothing to cancel. When it launches, cancellation will be self-serve from your account page and by email to hello@epubtoaudiobook.online."),
     ("Do you offer refunds?",
      "Pro terms will be published before checkout opens. The free version needs no payment at all.")]))

def simple(slug, title, desc, h1, body):
    url = DOMAIN + f"/{slug}/"
    nav = "".join(f'<a href="{u}">{n}</a>' for n, u in NAV)
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css"></head><body>
<header><div class="wrap nav"><a class="logo" href="/">EPUB<span>to</span>Audiobook</a>
<span class="badge">Free · no sign-in</span><nav>{nav}</nav></div></header>
<main class="wrap"><h1>{h1}</h1>{body}</main>
<footer><div class="wrap cols">
<div><strong>EPUBtoAudiobook</strong></div>
<div><strong>Tools</strong>{''.join(f'<a href="{u}">{n}</a>' for n,u in NAV)}</div>
<div><strong>Company</strong><a href="/pricing/">Pricing</a><a href="/terms/">Terms</a><a href="/privacy/">Privacy</a><a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a></div>
</div></footer></body></html>"""
    path = os.path.join(ROOT, slug, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(doc)
    return url

urls.append(simple("terms", "Terms of Service — EPUBtoAudiobook",
    "Terms for using EPUBtoAudiobook: convert only books you own or have rights to; DRM removal is not offered.",
    "Terms of Service", """
<p><em>Last updated: December 30, 2026.</em></p>
<h2>The service</h2>
<p>EPUBtoAudiobook converts EPUB, PDF and text files you provide into audio, entirely in your web browser. The free service requires no account and imposes no character cap. A paid Pro cloud service is planned but not yet on sale; these terms will be updated before it launches.</p>
<h2>Your content and rights</h2>
<p>Only convert books and documents you own or have the right to use. You are responsible for how you use the audio you generate, including store policies on AI narration if you publish it. We do not remove DRM and do not support DRM-protected files.</p>
<h2>Availability</h2>
<p>Generation depends on your device and browser. We may update voices and features over time. The service is provided “as is” without warranties; to the extent permitted by law, our liability is limited to amounts you paid us in the preceding twelve months (zero for the free service).</p>
<h2>Contact</h2>
<p>Questions: <a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a>.</p>"""))

urls.append(simple("privacy", "Privacy Policy — EPUBtoAudiobook",
    "EPUBtoAudiobook privacy: your files are processed in your browser and never uploaded. No account, no tracking of your books.",
    "Privacy Policy", """
<p><em>Last updated: December 30, 2026.</em></p>
<h2>Your files stay on your device</h2>
<p>EPUB, PDF and text files you open here are parsed and narrated locally in your browser. They are not uploaded to our servers, and we never see their contents. The voice model is downloaded from a public CDN (jsDelivr / Hugging Face) on first use and cached by your browser.</p>
<h2>What we collect</h2>
<p>No account is required. Like most websites, our hosting provider (Cloudflare) processes standard request logs such as IP address and user agent to serve pages and prevent abuse. If you email us or join the Pro waitlist, we use your email address only to reply or notify you about the launch.</p>
<h2>Cookies</h2>
<p>The converter itself sets no cookies. Your browser may cache the voice model and site assets so repeat visits are faster.</p>
<h2>Contact</h2>
<p>Privacy questions: <a href="mailto:hello@epubtoaudiobook.online">hello@epubtoaudiobook.online</a>.</p>"""))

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
    "# EPUBtoAudiobook\n\nFree EPUB/PDF/text to audiobook converter that runs 100% in the browser "
    "(Kokoro-82M TTS). Live at https://epubtoaudiobook.online\n\n"
    "- Whole books, no character cap, no upload, no sign-in\n"
    "- Chapter WAV downloads + M4B export with chapter markers\n"
    "- Pages: ai audiobook, epub/pdf/text to audiobook, audiobook maker/generator, epub to audio\n")
print("\n".join(urls))
