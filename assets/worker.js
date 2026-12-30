// Kokoro-82M TTS worker — model loads lazily on first generate request,
// runs 100% in the visitor's browser (Apache-2.0 weights, q8 WASM build).
import { KokoroTTS, TextSplitterStream } from "https://cdn.jsdelivr.net/npm/kokoro-js@1.2.1/dist/kokoro.web.js";

let loading = null;
function load() {
  if (!loading) {
    loading = KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", {
      dtype: "q8",
      device: "wasm",
      progress_callback: (p) => {
        if (p && p.status === "progress" && p.file) {
          postMessage({ type: "progress", file: p.file, pct: Math.round(p.progress || 0) });
        }
      },
    }).catch((e) => { loading = null; throw e; });
  }
  return loading;
}

onmessage = async ({ data }) => {
  const { id, text, voice, speed } = data;
  try {
    postMessage({ type: "status", id, msg: "Loading voice model (one-time ~90 MB download, then cached)…" });
    const tts = await load();
    const splitter = new TextSplitterStream();
    splitter.push(text.replace(/\s+/g, " ").trim());
    splitter.close();
    const chunks = [];
    let rate = 24000;
    for await (const { audio } of tts.stream(splitter, { voice, speed })) {
      chunks.push(audio.audio);
      rate = audio.sampling_rate;
      postMessage({ type: "chunk", id, count: chunks.length });
    }
    const total = chunks.reduce((n, c) => n + c.length, 0);
    const out = new Float32Array(total);
    let off = 0;
    for (const c of chunks) { out.set(c, off); off += c.length; }
    postMessage({ type: "done", id, samples: out, rate }, [out.buffer]);
  } catch (e) {
    postMessage({ type: "error", id, msg: String(e && e.message || e) });
  }
};
