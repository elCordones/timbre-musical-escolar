/**
 * =============================================================================
 * PONT SEGUR TIMBRE MUSICAL ESCOLAR (Google Apps Script) - PLANTILLA OFICIAL
 * =============================================================================
 * Autor: David Cordones (2026)
 * Llicència: AGPL v3 (Projecte de codi lliure educatiu)
 * -----------------------------------------------------------------------------
 * Funció: Rep la llista de fitxers d'àudio que hi ha a la Raspberry Pi i
 * actualitza de forma automàtica la columna de desplegables del Google Sheets.
 * =============================================================================
 * 
 * 📋 PASSOS PER CONFIGURAR-LO AL VOSTRE CENTRE:
 * 
 * 1. Obriu el vostre full de Google Sheets de gestió d'horaris.
 * 2. Assegureu-vos que el full té 2 pestanyes creades:
 *    - 'Horaris' (on hi ha les columnes: Hora, AUDIO, Durada (s), Fade (s), DL, DT, DC, DJ, DV, DS/DG)
 *    - 'Llista_Musica' (pestanya auxiliar buida on s'escriuran els títols de les cançons)
 * 3. Aneu al menú superior: Extensions > Apps Script.
 * 4. Esborreu qualsevol codi existent i enganxeu aquest fitxer complet.
 * 5. Canvieu els 2 paràmetres de sota:
 *    - ID_FULL: L'identificador llarg que apareix a la URL del vostre full:
 *      https://docs.google.com/spreadsheets/d/AQUEST_ES_EL_VOSTRE_ID/edit
 *    - TOKEN_SECRET: Una clau o contrasenya inventada per vosaltres (ex: 'Escola_Timbre_2026_Clau').
 * 6. Desplegueu com a Aplicació Web:
 *    - Feu clic a: Desplega (botó blau) > Nou desplegament.
 *    - Tipus: Aplicació web.
 *    - Descripció: 'Webhook Timbre Musical'.
 *    - Executa com a: 'Jo' (el vostre compte de Google).
 *    - Qui té accés: 'Qualsevol usuari' (perquè la Raspberry Pi pugui enviar les dades).
 *    - Feu clic a 'Desplega' i copieu la 'URL de l'aplicació web' resultant.
 * 7. Enganxeu aquesta URL i el mateix TOKEN_SECRET al fitxer 'scheduler.py' de la Raspberry Pi.
 */

// =============================================================================
// ⚙️ CONFIGURACIÓ OBLIGATÒRIA
// =============================================================================
const ID_FULL = 'EL_VOSTRE_ID_DE_FULL_DE_GOOGLE_SHEETS_AQUI';
const TOKEN_SECRET = 'EL_VOSTRE_TOKEN_SECRET_INVENTAT_AQUI';
const NOM_FULL_HORARIS = 'Horaris';
const NOM_FULL_DADES = 'Llista_Musica';
// =============================================================================

function doPost(e) {
  try {
    var contents = e.postData ? e.postData.contents : "{}";
    var data = JSON.parse(contents);
    
    // Validació de seguretat amb el Token Secret
    if (!data.token || data.token !== TOKEN_SECRET) {
      return ContentService.createTextOutput("⛔ Accés denegat: Token invàlid");
    }
    
    if (data.cancons && data.cancons.length > 0) {
      actualitzarFullAmbLlista(data.cancons);
      return ContentService.createTextOutput("OK: " + data.cancons.length + " cançons actualitzades al desplegable.");
    }
    return ContentService.createTextOutput("Avís: Llista rebuda buida.");
  } catch(err) {
    return ContentService.createTextOutput("Error: " + err.message);
  }
}

function doGet(e) {
  return ContentService.createTextOutput("⛔ Accés privat (Webhook Timbre Escolar).");
}

function actualitzarFullAmbLlista(cancons) {
  const ss = SpreadsheetApp.openById(ID_FULL);
  const sheetHoraris = ss.getSheetByName(NOM_FULL_HORARIS);
  const sheetMusica = ss.getSheetByName(NOM_FULL_DADES);
  
  if (!sheetHoraris || !sheetMusica) {
    console.error("No s'han trobat les pestanyes requerides ('" + NOM_FULL_HORARIS + "' i '" + NOM_FULL_DADES + "').");
    return;
  }

  // Ordenar alfabèticament i escriure a la columna A de Llista_Musica
  cancons.sort();
  let matriu = cancons.map(function(c) { return [c]; });
  
  sheetMusica.clearContents();
  sheetMusica.getRange(1, 1, matriu.length, 1).setValues(matriu);

  // Actualitzar la regla de validació de dades (menú desplegable) a la columna B ('AUDIO') d'Horaris
  const regla = SpreadsheetApp.newDataValidation()
    .requireValueInRange(sheetMusica.getRange(1, 1, matriu.length, 1))
    .setAllowInvalid(true)
    .build();

  const maxFiles = sheetHoraris.getMaxRows();
  if (maxFiles > 1) {
    sheetHoraris.getRange(2, 2, maxFiles - 1, 1).setDataValidation(regla);
  }
}
