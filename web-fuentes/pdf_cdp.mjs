// Pide a un navegador Chromium sin ventana (con --remote-debugging-port) que convierta una página en PDF.
// Uso: node pdf_cdp.mjs PUERTO URL_DE_LA_PAGINA SALIDA.pdf
import { writeFileSync } from "node:fs";

const [puerto, url, salida] = process.argv.slice(2);
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

const destino = await (await fetch(`http://127.0.0.1:${puerto}/json/new?about:blank`, { method: "PUT" })).json();
const ws = new WebSocket(destino.webSocketDebuggerUrl);
await new Promise((ok, mal) => { ws.onopen = ok; ws.onerror = mal; });

let id = 0;
const pendientes = new Map();
const eventos = [];
ws.onmessage = (m) => {
  const d = JSON.parse(m.data);
  if (d.id && pendientes.has(d.id)) { pendientes.get(d.id)(d); pendientes.delete(d.id); } else if (d.method) eventos.push(d.method);
};
const enviar = (method, params = {}) => new Promise((ok, mal) => {
  const n = ++id;
  pendientes.set(n, (d) => (d.error ? mal(new Error(JSON.stringify(d.error))) : ok(d.result)));
  ws.send(JSON.stringify({ id: n, method, params }));
});

await enviar("Page.enable");
await enviar("Page.navigate", { url });
for (let i = 0; i < 100 && !eventos.includes("Page.loadEventFired"); i++) await espera(100);
await espera(800); // tiempo para que se pinten fuentes y emojis
const { data } = await enviar("Page.printToPDF", {
  printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false,
  marginTop: 0, marginBottom: 0, marginLeft: 0, marginRight: 0,
});
writeFileSync(salida, Buffer.from(data, "base64"));
ws.close();
await fetch(`http://127.0.0.1:${puerto}/json/close/${destino.id}`).catch(() => {});
