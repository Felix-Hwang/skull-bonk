// Fetches and decodes audio files. A file that fails to load leaves that sound silent.
const downloads = new Map(), decodes = new Map(), buffers = new Map();

function download(name) {
  let request = downloads.get(name);
  if (!request) {
    request = fetch(`audio/${name}.mp3`).then(res => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.arrayBuffer();
    });
    request.catch(() => {});
    downloads.set(name, request);
  }
  return request;
}

export const prefetch = names => names.forEach(download);

export function load(ctx, name) {
  let decode = decodes.get(name);
  if (!decode) {
    decode = download(name)
      .then(bytes => ctx.decodeAudioData(bytes))
      .then(buffer => { buffers.set(name, buffer); return buffer; })
      .catch(err => { console.warn(`audio "${name}" unavailable`, err); return null; });
    decodes.set(name, decode);
  }
  return decode;
}

export const buffer = name => buffers.get(name);
