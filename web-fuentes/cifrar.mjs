// Cifra el contenido de la zona de clases igual que lo descifra el navegador (WebCrypto):
// PBKDF2-SHA256 (310 000 vueltas) sobre "usuario\ncontraseña" → llave AES-256-GCM.
// Entrada por stdin: {"usuario","contrasena","texto"}. Salida: {"s","i","c","n"} en base64.
import { webcrypto as crypto } from "node:crypto";

const VUELTAS = 310000;
let datos = "";
for await (const trozo of process.stdin) datos += trozo;
const { usuario, contrasena, texto } = JSON.parse(datos);

const cod = new TextEncoder();
const sal = crypto.getRandomValues(new Uint8Array(16));
const iv = crypto.getRandomValues(new Uint8Array(12));
const base = await crypto.subtle.importKey("raw", cod.encode(usuario + "\n" + contrasena), "PBKDF2", false, ["deriveKey"]);
const llave = await crypto.subtle.deriveKey(
  { name: "PBKDF2", salt: sal, iterations: VUELTAS, hash: "SHA-256" },
  base, { name: "AES-GCM", length: 256 }, false, ["encrypt"],
);
const cifrado = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, llave, cod.encode(texto)));
const b64 = (b) => Buffer.from(b).toString("base64");
process.stdout.write(JSON.stringify({ s: b64(sal), i: b64(iv), c: b64(cifrado), n: VUELTAS }));
