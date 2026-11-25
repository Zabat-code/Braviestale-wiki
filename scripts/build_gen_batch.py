#!/usr/bin/env python3
"""Construye el JS del lote de generacion de imagenes (scratch/gen_batch.js)."""

import json
import os

SCRATCH = "/home/gerardo/.hermes/cache/scratch"
prompts = json.load(open(os.path.join(SCRATCH, "prompts_imgs.json"), encoding="utf-8"))

# la arpia ya fue generada en la prueba
hechos = {"enemigo-arpia"}
pendientes = [p for p in prompts if p["slug"] not in hechos]
print("a generar:", len(pendientes))

lista = [{"slug": p["slug"], "prompt": p["prompt"]} for p in pendientes]
json.dump(lista, open(os.path.join(SCRATCH, "lote_actual.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

JS = r"""
const LOT = __LISTA__;
const OUT = "/home/gerardo/.hermes/cache/scratch/generadas";
const fs = require("fs");
if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const progreso = {};

function log(...a){ console.log("[gen]", ...a); }

async function cerrarModales() {
  try {
    const btns = await state.page.$$("button");
    for (const b of btns) {
      const t = (await b.innerText().catch(()=>"")) || "";
      if (/^(skip|got it|cerrar|close|no thanks|tal vez luego|entendido)$/i.test(t.trim())) {
        await b.click({timeout:1500}).catch(()=>{});
        log("modal cerrado:", t.trim());
        return true;
      }
    }
  } catch(e){}
  return false;
}

async function blobs() {
  return await state.page.evaluate(() =>
    [...document.querySelectorAll("img")].filter(i => i.src.startsWith("blob:")).map(i => i.src));
}

async function generarUno(item, idx) {
  const box = state.page.locator('div[role="textbox"][contenteditable="true"]').first();
  await box.waitFor({ state: "visible", timeout: 60000 });
  await box.click();
  await sleep(400);
  // limpiar texto previo
  await state.page.keyboard.press("Control+A");
  await state.page.keyboard.press("Backspace");
  await state.page.keyboard.insertText(item.prompt);
  await sleep(600);
  const escrito = await state.page.evaluate(() => {
    const el = document.querySelector('div[role="textbox"][contenteditable="true"]');
    return el ? el.innerText.length : 0;
  });
  if (escrito < 20) throw new Error("textbox vacio: " + item.slug);
  await state.page.keyboard.press("Enter");
  log(idx, item.slug, "enviado");

  const previos = new Set(await blobs());
  const t0 = Date.now();
  while (Date.now() - t0 < 200000) {
    await sleep(5000);
    await cerrarModales();
    const ahora = await blobs();
    const nuevo = ahora.find(s => !previos.has(s));
    if (nuevo) {
      // esperar a que la imagen este completa
      await sleep(4000);
      const data = await state.page.evaluate(async (src) => {
        const resp = await fetch(src);
        const buf = new Uint8Array(await resp.arrayBuffer());
        let s = ""; for (let i = 0; i < buf.length; i += 0x8000)
          s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
        return { b64: btoa(s), n: buf.length };
      }, nuevo);
      if (data.n < 50000) { log("imagen pequena, reintento espera"); continue; }
      const ruta = `${OUT}/${item.slug}.png`;
      fs.writeFileSync(ruta, Buffer.from(data.b64, "base64"));
      log(idx, item.slug, "OK", data.n, "bytes ->", ruta);
      progreso[item.slug] = ruta;
      return true;
    }
    if ((Date.now()-t0) % 30000 < 5000) log(idx, item.slug, "esperando...", Math.round((Date.now()-t0)/1000)+"s");
  }
  log(idx, item.slug, "TIMEOUT");
  return false;
}

(async () => {
  log("total", LOT.length);
  let ok = 0;
  for (let i = 0; i < LOT.length; i++) {
    try {
      const r = await generarUno(LOT[i], i+1);
      if (r) ok++;
    } catch (e) {
      log(i+1, LOT[i].slug, "ERROR", String(e).slice(0,200));
    }
    fs.writeFileSync("/home/gerardo/.hermes/cache/scratch/progreso_gen.json",
      JSON.stringify(progreso, null, 1));
    await sleep(3000);
  }
  log("FINAL ok=", ok, "de", LOT.length);
})();
"""

js = JS.replace("__LISTA__", json.dumps(lista, ensure_ascii=False))
open(os.path.join(SCRATCH, "gen_batch.js"), "w", encoding="utf-8").write(js)
print("gen_batch.js escrito")
