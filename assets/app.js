// EPUB to Audiobook — in-browser converter. Files never leave the device:
// parsing (JSZip / pdf.js) and speech synthesis (Kokoro-82M) run locally.
(function () {
  const $ = (s) => document.querySelector(s);
  const drop = $("#drop"), fileInput = $("#file"), statusEl = $("#status");
  const chaptersEl = $("#chapters"), listEl = $("#chapter-list");
  const genBtn = $("#generate"), m4bBtn = $("#m4b"), prog = $("#progress"), bar = $("#bar-fill");
  let book = { title: "audiobook", chapters: [] }; // {title,text,audioBlob,url,dur}
  let worker = null, seq = 0, isPro = false;
  const FREE_CHAR_LIMIT = 150000, FREE_VOICES = ["af_heart","af_bella","am_michael","bf_emma"];
  fetch("/api/auth/me").then(r=>r.ok?r.json():null).then(me=>{const u=me&&(me.user||me);isPro=!!(u&&u.pro_active);applyPlan();}).catch(()=>applyPlan());
  function applyPlan(){const sel=$("#voice");if(!sel)return;[...sel.options].forEach(o=>{const locked=!isPro&&!FREE_VOICES.includes(o.value);o.disabled=locked;if(locked&&!o.textContent.includes("(Pro)"))o.textContent+=" (Pro)";});if(sel.selectedOptions[0]&&sel.selectedOptions[0].disabled)sel.value=FREE_VOICES[0];}
  const pending = new Map();

  function status(msg, err) {
    statusEl.textContent = msg || "";
    statusEl.className = "status" + (err ? " err" : "");
  }
  function fmtMin(chars) { return Math.max(1, Math.round(chars / 850)); }
  function slug(s) { return (s || "chapter").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "chapter"; }

  // ---------- lazy CDN loaders ----------
  const loaded = {};
  function loadScript(src) {
    if (loaded[src]) return loaded[src];
    loaded[src] = new Promise((res, rej) => {
      const s = document.createElement("script");
      s.src = src; s.onload = res; s.onerror = () => rej(new Error("Failed to load " + src));
      document.head.appendChild(s);
    });
    return loaded[src];
  }

  // ---------- text cleanup / chapter splitting ----------
  function clean(t) {
    return t.replace(/\u00ad/g, "").replace(/[ \t]+/g, " ")
      .replace(/\n{3,}/g, "\n\n").trim();
  }
  function splitChapters(text, fallbackTitle) {
    const lines = text.split("\n");
    const headRe = /^\s*(chapter|part|book|section)\s+([0-9]+|[ivxlc]+)\b.*$/i;
    const chapters = []; let cur = null;
    for (const line of lines) {
      if (headRe.test(line) && line.trim().length < 90) {
        if (cur && cur.text.trim().length > 200) chapters.push(cur);
        cur = { title: line.trim(), text: "" };
      } else {
        if (!cur) cur = { title: fallbackTitle || "Chapter 1", text: "" };
        cur.text += line + "\n";
      }
    }
    if (cur && cur.text.trim()) chapters.push(cur);
    // No headings found / one giant block -> split into ~9k-char parts at paragraph breaks
    if (chapters.length <= 1 && text.length > 12000) {
      const paras = text.split(/\n\s*\n/); const parts = []; let buf = "";
      for (const p of paras) {
        if (buf.length + p.length > 9000 && buf) { parts.push(buf); buf = ""; }
        buf += p + "\n\n";
      }
      if (buf.trim()) parts.push(buf);
      return parts.map((t, i) => ({ title: "Part " + (i + 1), text: clean(t) }));
    }
    return chapters.map((c) => ({ title: c.title, text: clean(c.text) }))
      .filter((c) => c.text.length > 40);
  }

  // ---------- parsers ----------
  async function parseTxt(file) {
    const text = await file.text();
    return { title: file.name.replace(/\.[^.]+$/, ""), chapters: splitChapters(text) };
  }
  async function parseEpub(file) {
    await loadScript("https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js");
    const zip = await JSZip.loadAsync(file);
    const container = await zip.file("META-INF/container.xml").async("string");
    const opfPath = container.match(/full-path="([^"]+)"/)[1];
    const opfDir = opfPath.includes("/") ? opfPath.slice(0, opfPath.lastIndexOf("/") + 1) : "";
    const opf = new DOMParser().parseFromString(await zip.file(opfPath).async("string"), "application/xml");
    const title = (opf.getElementsByTagName("dc:title")[0] || {}).textContent || file.name.replace(/\.epub$/i, "");
    const manifest = {};
    opf.querySelectorAll("manifest item").forEach((it) => {
      manifest[it.getAttribute("id")] = { href: it.getAttribute("href"), type: it.getAttribute("media-type") || "" };
    });
    const chapters = [];
    for (const ref of opf.querySelectorAll("spine itemref")) {
      const item = manifest[ref.getAttribute("idref")];
      if (!item || !/html|xml/.test(item.type)) continue;
      const path = decodeURIComponent(opfDir + item.href).split("#")[0];
      const entry = zip.file(path) || zip.file(item.href);
      if (!entry) continue;
      const html = await entry.async("string");
      const doc = new DOMParser().parseFromString(html, "text/html");
      doc.querySelectorAll("script,style,nav").forEach((n) => n.remove());
      const h = doc.querySelector("h1,h2,h3");
      const text = clean((doc.body ? doc.body.innerText || doc.body.textContent : ""));
      if (text.length < 200) continue; // skip cover / copyright / toc pages
      chapters.push({ title: h ? h.textContent.trim().slice(0, 80) : "Chapter " + (chapters.length + 1), text });
    }
    if (!chapters.length) throw new Error("No readable chapters found. Is this a DRM-free EPUB?");
    return { title: title.trim(), chapters };
  }
  async function parsePdf(file) {
    const pdfjs = await import("https://cdn.jsdelivr.net/npm/pdfjs-dist@4.2.67/build/pdf.min.mjs");
    pdfjs.GlobalWorkerOptions.workerSrc = "https://cdn.jsdelivr.net/npm/pdfjs-dist@4.2.67/build/pdf.worker.min.mjs";
    const pdf = await pdfjs.getDocument({ data: await file.arrayBuffer() }).promise;
    let text = "";
    for (let i = 1; i <= pdf.numPages; i++) {
      status("Reading PDF page " + i + " / " + pdf.numPages + "…");
      const page = await pdf.getPage(i);
      const tc = await page.getTextContent();
      let lastY = null, pageText = "";
      for (const it of tc.items) {
        if (lastY !== null && Math.abs(it.transform[5] - lastY) > 2) pageText += "\n";
        pageText += it.str + " ";
        lastY = it.transform[5];
      }
      // drop bare page numbers
      text += pageText.replace(/^\s*\d{1,4}\s*$/gm, "") + "\n";
    }
    text = text.replace(/(\w)-\n(\w)/g, "$1$2"); // de-hyphenate
    if (text.trim().length < 200) throw new Error("No selectable text in this PDF (scanned image PDFs need OCR first).");
    return { title: file.name.replace(/\.pdf$/i, ""), chapters: splitChapters(text) };
  }

  // ---------- UI ----------
  function render() {
    chaptersEl.style.display = book.chapters.length ? "block" : "none";
    listEl.innerHTML = "";
    book.chapters.forEach((c, i) => {
      const div = document.createElement("div");
      div.className = "chapter";
      div.innerHTML =
        '<input type="checkbox" checked data-i="' + i + '">' +
        '<input type="text" value="">' +
        '<span class="meta"></span>' +
        (c.url ? '<audio controls src="' + c.url + '"></audio>' +
          '<a class="btn ghost small" download="' + slug(c.title) + '.wav" href="' + c.url + '">Download WAV</a>' : "");
      div.querySelector('input[type=text]').value = c.title;
      div.querySelector('input[type=text]').addEventListener("input", (e) => { c.title = e.target.value; });
      div.querySelector(".meta").textContent =
        c.text.length.toLocaleString() + " chars · ~" + fmtMin(c.text.length) + " min" +
        (c.dur ? " · audio " + Math.round(c.dur / 60) + " min" : "");
      listEl.appendChild(div);
    });
    const total = book.chapters.reduce((n, c) => n + c.text.length, 0);
    $("#book-meta").textContent = book.chapters.length
      ? "“" + book.title + "” — " + book.chapters.length + " chapters · " +
        total.toLocaleString() + " characters · about " + fmtMin(total) + " minutes of audio. " +
        "Uncheck chapters you don't want, rename titles, then generate."
      : "";
    m4bBtn.disabled = !book.chapters.some((c) => c.audioBlob);
  }

  async function handleFile(file) {
    if (!file) return;
    status("Reading " + file.name + "…");
    try {
      const ext = file.name.split(".").pop().toLowerCase();
      if (ext === "epub") book = await parseEpub(file);
      else if (ext === "pdf") book = await parsePdf(file);
      else if (["txt", "md", "text"].includes(ext)) book = await parseTxt(file);
      else throw new Error("Please choose an EPUB, PDF or TXT file.");
      book.chapters.forEach((c) => { c.audioBlob = null; c.url = null; });
      render();
      status("Ready. Pick a voice and press Generate audiobook.");
    } catch (e) { status(e.message, true); }
  }

  drop.addEventListener("click", (e) => { if (e.target.id !== "browse") fileInput.click(); });
  $("#browse").addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", () => handleFile(fileInput.files[0]));
  ["dragover", "dragenter"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
  drop.addEventListener("drop", (e) => handleFile(e.dataTransfer.files[0]));

  $("#paste-toggle").addEventListener("click", () => {
    const p = $("#paste-box");
    p.style.display = p.style.display === "none" ? "block" : "none";
  });
  $("#paste-use").addEventListener("click", () => {
    const text = $("#paste-text").value;
    if (text.trim().length < 40) { status("Paste at least a paragraph of text first.", true); return; }
    book = { title: "Pasted text", chapters: splitChapters(text) };
    render(); status("Ready. Pick a voice and press Generate audiobook.");
  });
  $("#sample").addEventListener("click", () => {
    book = { title: "Pride and Prejudice (sample)", chapters: [
      { title: "Chapter 1", text: "It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife. However little known the feelings or views of such a man may be on his first entering a neighbourhood, this truth is so well fixed in the minds of the surrounding families, that he is considered the rightful property of some one or other of their daughters. My dear Mr. Bennet, said his lady to him one day, have you heard that Netherfield Park is let at last? Mr. Bennet replied that he had not." },
      { title: "Chapter 2", text: "Mr. Bennet was among the earliest of those who waited on Mr. Bingley. He had always intended to visit him, though to the last always assuring his wife that he should not go; and till the evening after the visit was paid she had no knowledge of it. It was then disclosed in the following manner. Observing his second daughter employed in trimming a hat, he suddenly addressed her with: I hope Mr. Bingley will like it, Lizzy." },
    ]};
    render(); status("Sample loaded — press Generate to hear the voice.");
  });

  // ---------- TTS ----------
  function ensureWorker() {
    if (worker) return worker;
    worker = new Worker("/assets/worker.js", { type: "module" });
    worker.onmessage = ({ data }) => {
      const p = pending.get(data.id);
      if (data.type === "progress") status("Downloading voice model… " + data.pct + "% (" + data.file + ")");
      else if (data.type === "status" && p) status(data.msg);
      else if (data.type === "chunk" && p) status(p.label + " — " + data.count + " sentences done…");
      else if (data.type === "done" && p) { pending.delete(data.id); p.res(data); }
      else if (data.type === "error" && p) { pending.delete(data.id); p.rej(new Error(data.msg)); }
    };
    worker.onerror = (e) => {
      pending.forEach((p) => p.rej(new Error("Voice engine failed to load. Check your connection and retry.")));
      pending.clear(); worker = null;
    };
    return worker;
  }
  function speak(text, voice, speed, label) {
    return new Promise((res, rej) => {
      const id = ++seq;
      pending.set(id, { res, rej, label });
      ensureWorker().postMessage({ id, text, voice, speed });
    });
  }
  function wavBlob(samples, rate) {
    const buf = new ArrayBuffer(44 + samples.length * 2);
    const v = new DataView(buf);
    const wstr = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
    wstr(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); wstr(8, "WAVEfmt ");
    v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
    v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true);
    v.setUint16(32, 2, true); v.setUint16(34, 16, true); wstr(36, "data");
    v.setUint32(40, samples.length * 2, true);
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      v.setInt16(44 + i * 2, s * 32767, true);
    }
    return new Blob([buf], { type: "audio/wav" });
  }

  genBtn.addEventListener("click", async () => {
    const checked = [...listEl.querySelectorAll('input[type=checkbox]:checked')].map((c) => +c.dataset.i);
    if (!checked.length) { status("Load a book and select at least one chapter first.", true); return; }
    const totalChars = checked.reduce((n,i)=>n+book.chapters[i].text.length,0);
    if (!isPro && totalChars > FREE_CHAR_LIMIT) { status("Free plan converts up to 150,000 characters at a time (you selected " + totalChars.toLocaleString() + "). Uncheck some chapters to convert in batches, or upgrade to Pro for whole-book one-click conversion: /pricing/", true); return; }
    genBtn.disabled = true; prog.style.display = "block";
    const voice = $("#voice").value, speed = parseFloat($("#speed").value);
    try {
      for (let k = 0; k < checked.length; k++) {
        const c = book.chapters[checked[k]];
        bar.style.width = Math.round((k / checked.length) * 100) + "%";
        status("Generating " + (k + 1) + "/" + checked.length + ": " + c.title + "…");
        const { samples, rate } = await speak(c.title + ". " + c.text, voice, speed,
          "Generating " + c.title);
        c.audioBlob = wavBlob(samples, rate);
        c.dur = samples.length / rate;
        if (c.url) URL.revokeObjectURL(c.url);
        c.url = URL.createObjectURL(c.audioBlob);
        render();
      }
      bar.style.width = "100%";
      status("Done — play or download each chapter WAV, or export one M4B with chapter markers." + (isPro ? "" : " Pro converts the whole book in one click."));
    } catch (e) {
      status("Generation stopped: " + e.message + " Finished chapters above are kept — press Generate to retry the rest.", true);
    } finally { genBtn.disabled = false; }
  });

  // ---------- M4B export via ffmpeg.wasm (lazy) ----------
  m4bBtn.addEventListener("click", async () => {
    const done = book.chapters.filter((c) => c.audioBlob);
    if (!done.length) return;
    m4bBtn.disabled = true;
    try {
      status("Loading M4B encoder (one-time download)…");
      const [{ FFmpeg }, { fetchFile, toBlobURL }] = await Promise.all([
        import("https://cdn.jsdelivr.net/npm/@ffmpeg/ffmpeg@0.12.10/dist/esm/index.js"),
        import("https://cdn.jsdelivr.net/npm/@ffmpeg/util@0.12.1/dist/esm/index.js"),
      ]);
      const ff = new FFmpeg();
      const base = "https://cdn.jsdelivr.net/npm/@ffmpeg/core@0.12.6/dist/esm";
      await ff.load({
        coreURL: await toBlobURL(base + "/ffmpeg-core.js", "text/javascript"),
        wasmURL: await toBlobURL(base + "/ffmpeg-core.wasm", "application/wasm"),
      });
      let list = "", meta = ";FFMETADATA1\ntitle=" + book.title + "\n", t = 0;
      for (let i = 0; i < done.length; i++) {
        await ff.writeFile("c" + i + ".wav", await fetchFile(done[i].audioBlob));
        list += "file 'c" + i + ".wav'\n";
        const durMs = Math.round((done[i].dur || 0) * 1000);
        meta += "[CHAPTER]\nTIMEBASE=1/1000\nSTART=" + t + "\nEND=" + (t + durMs) +
          "\ntitle=" + done[i].title.replace(/[=;#\n]/g, " ") + "\n";
        t += durMs;
      }
      await ff.writeFile("list.txt", list);
      await ff.writeFile("meta.txt", meta);
      status("Encoding M4B…");
      await ff.exec(["-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "meta.txt",
        "-map_metadata", "1", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", "book.m4b"]);
      const data = await ff.readFile("book.m4b");
      const url = URL.createObjectURL(new Blob([data.buffer], { type: "audio/mp4" }));
      const a = document.createElement("a");
      a.href = url; a.download = slug(book.title) + ".m4b"; a.click();
      status("M4B downloaded — it opens in Apple Books, VLC and most audiobook players.");
    } catch (e) {
      status("M4B export failed in this browser (" + e.message + "). Chapter WAV downloads above still work.", true);
    } finally { m4bBtn.disabled = false; }
  });
})();
