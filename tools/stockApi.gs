/**
 * Aurora Perfumes – stock en vivo para la página y el /admin.
 *
 * Se pega como archivo nuevo en Extensiones → Apps Script de la planilla
 * (al lado de ponerFotos) y se publica como aplicación web:
 *   Implementar → Nueva implementación → Tipo: Aplicación web
 *   Ejecutar como: Yo · Quién tiene acceso: Cualquier usuario
 * El PIN del /admin va en Configuración del proyecto → Propiedades del script:
 *   propiedad PIN, valor: el número que elijan.
 *
 * Usa la columna H (CANTIDAD) de ÁRABES ORIGINALES y EXTRACTOS 60ML.
 * Al cambiar una cantidad pone STOCK (columna G) en SI si hay unidades y en NO si queda en 0.
 */
var HOJAS = { A: 'ÁRABES ORIGINALES', E: 'EXTRACTOS 60ML' };

function nombre_(v) {
  return String(v || '').toUpperCase().replace(/\s+\d+\s*ML$/, '').trim();
}

function hoja_(c) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(HOJAS[c]);
  if (!sh) throw new Error('No encuentro la pestaña ' + HOJAS[c]);
  if (String(sh.getRange(1, 8).getValue()).trim() === '') sh.getRange(1, 8).setValue('CANTIDAD');
  return sh;
}

function leer_(c) {
  var sh = hoja_(c), n = sh.getLastRow() - 1, est = {}, cant = {};
  if (n < 1) return { est: est, cant: cant };
  var v = sh.getRange(2, 4, n, 5).getValues(); // D..H
  v.forEach(function (r) {
    var k = nombre_(r[0]);
    if (!k) return;
    est[k] = String(r[3]).trim().toUpperCase();
    if (r[4] !== '' && r[4] !== null) cant[k] = Number(r[4]);
  });
  return { est: est, cant: cant };
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  var a = leer_('A'), e = leer_('E');
  return json_({ ok: true, A: a.est, E: e.est, QA: a.cant, QE: e.cant });
}

function doPost(ev) {
  var b;
  try { b = JSON.parse(ev.postData.contents); } catch (err) { return json_({ ok: false, error: 'Pedido inválido' }); }
  var pin = PropertiesService.getScriptProperties().getProperty('PIN');
  if (!pin) return json_({ ok: false, error: 'Falta configurar el PIN en Propiedades del script' });
  if (String(b.pin) !== String(pin)) return json_({ ok: false, error: 'PIN incorrecto' });
  if (b.check) return json_({ ok: true });
  if (!HOJAS[b.c]) return json_({ ok: false, error: 'Categoría inválida' });
  var q = Math.floor(Number(b.q));
  if (!(q >= 0) || q > 9999) return json_({ ok: false, error: 'Cantidad inválida' });
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sh = hoja_(b.c), n = sh.getLastRow() - 1;
    var nombres = sh.getRange(2, 4, n, 1).getValues();
    var buscado = nombre_(b.n);
    for (var i = 0; i < nombres.length; i++) {
      if (nombre_(nombres[i][0]) === buscado) {
        var fila = i + 2, s = q > 0 ? 'SI' : 'NO';
        sh.getRange(fila, 8).setValue(q);
        sh.getRange(fila, 7).setValue(s);
        return json_({ ok: true, n: buscado, q: q, s: s });
      }
    }
    return json_({ ok: false, error: 'No encontré ' + buscado + ' en la planilla' });
  } finally {
    lock.releaseLock();
  }
}
