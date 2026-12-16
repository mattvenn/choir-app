// Score player: OpenSheetMusicDisplay draws the MusicXML, Tone.js plays the
// note events from the matching JSON on a sampled grand piano.
const PIANO_URL = "https://tonejs.github.io/audio/salamander/";
// Salamander has a sample every minor third; the sampler repitches between them
const PIANO_SAMPLES = Object.fromEntries(
  ["A0", "C1", "Ds1", "Fs1", "A1", "C2", "Ds2", "Fs2", "A2", "C3", "Ds3", "Fs3", "A3",
   "C4", "Ds4", "Fs4", "A4", "C5", "Ds5", "Fs5", "A5", "C6", "Ds6", "Fs6", "A6",
   "C7", "Ds7", "Fs7", "A7", "C8"].map(n => [n.replace("s", "#"), `${n}.mp3`]));

// Interface text, in English if the browser is set to English and Spanish
// otherwise, unless the address says which (?lang=en or ?lang=es, to check
// the other). Part names come from the score, so aren't translated.
const STRINGS = {
  en: {
    appName: "Choir Practice",
    madeWith: "Made with Gen AI",
    upcoming: "Coming up",
    chooseVoice: "Which voice do you sing?",
    chooseVoiceHint: "Each song will show and play your part. You can change your voice later on this page.",
    songs: "Songs",
    play: "Play",
    pause: "Pause",
    looping: "Playing on a loop. Tap to pause.",
    tempo: "Tempo (quarter notes a minute)",
    stop: "Stop",
    tap: "Tap",
    tapTitle: "Tap along with the beat to set the tempo",
    resetTempo: bpm => `Back to the score's tempo (${bpm})`,
    repeats: "Repeats",
    repeatsTitle: "Play the repeats, or each bar once",
    fullscreen: "Fullscreen",
    noRepeatsTitle: "This song has no version without repeats",
    pauseForRepeats: "Pause to switch the repeats on or off",
    clickVolume: "Metronome volume",
    me: "Me",
    everyone: "Everyone",
    othersTitle: "Fade the other voices in and out",
    startingNotes: "Starting notes",
    startingNotesTitle: "Play each voice's starting note, top to bottom",
    othersHint: "Now you've practised this song a few times on your own, would you like to try it with the rest of the choir?",
    yes: "Yes",
    no: "No",
    yourVoice: voice => `Your voice: ${voice}`,
    directorMode: "Director's view: every voice",
    director: "Director",
    reportNote: (song, bar, part, n, note, lyric) =>
      `${song}, bar ${bar}, ${part}: note ${n} (${note}${lyric ? `, "${lyric}"` : ""})`,
    reportSubject: (song, bar) => `${song}, bar ${bar}`,
    reportSend: "Report on WhatsApp",
    reportEmail: "Report by email",
    playFromHere: "Play from this bar",
    help: "Help",
    close: "Close",
    print: "Print music",
    printTitle: voice => voice ? `Print your part: ${voice}` : "Print full scores",
    printHint: "Tick the songs to print. Each comes out as the score is written, with its repeats.",
    printAll: "All",
    printNone: "None",
    printMake: "Make PDF",
    printMaking: (done, total) => `Making the PDF… (${done} of ${total})`,
    printReady: pages => `Ready: ${pages} ${pages === 1 ? "page" : "pages"}`,
    printSave: "Save PDF",
    printNothing: "Your voice has no part in these songs.",
    musicUpdated: date => `Music updated ${date}`,
    helpControls: {
      "home-button": "Back to the song list.",
      play: "Play and pause. On a keyboard, Space does the same.",
      loop: "Double-tap play to play on a loop: at the end it goes back to the start and carries on, until you tap play or stop.",
      stop: "Stop, and go back to the start.",
      repeats: "Repeats. Switch them off to hear each bar once. Greyed out when a song has no version without them.",
      fullscreen: "Fill the screen with the app, without the browser's bars. Tap again to go back.",
      tap: "Tap along with the beat to set the tempo.",
      tempo: "The tempo. The mark is the score's own; away from it, tap the number to go back to it.",
      speaker: "The metronome's volume. All the way left, it's off.",
      others: "From just your part, slide towards the group to bring the other voices in.",
      "starting-notes": "Each voice's starting note, one at a time from the top voice down, to give the choir their notes. Tap again to stop.",
    },
    helpNotes: [
      "Tap a bar to play from there. While it's playing, it goes there when the bar playing ends, so the beat carries on.",
      "The bars you go back to most are shaded orange. The song list shows how long you've practised each song and how many bars are still hard. It follows the last couple of weeks, so it changes as you get better.",
      "With a mouse, point at a note to see its name.",
      "Your voice, the repeats and the metronome, and the tempo and the other voices' volume for each song, are remembered on this device.",
      "On a phone, songs work best with the phone turned sideways.",
    ],
    homeScreenNote: "To use the whole screen on an iPhone, add the app to your home screen: tap Share, then Add to Home Screen, and open it from there.",
    directorNote: "Director's view: every voice is shown and played equally loud, and songs start without repeats so the bar numbers match the score. Tap a note to report a mistake in it on WhatsApp or by email: the message says which song, bar, voice and note, and you add what's wrong and choose who to send it to. To go back to one voice, choose it with the voice button.",
    error: message => `Error: ${message}`,
    updated: (date, time) => `Last updated ${date} at ${time}`,
    minutes: n => `${n} min`,
    hardBars: (n, weekAgo) => `${n} hard bar${n === 1 ? "" : "s"}` +
      (weekAgo === undefined ? "" : ` (${weekAgo} a week ago)`),
  },
  es: {
    appName: "Ensayo de coro",
    madeWith: "Hecho con IA generativa",
    upcoming: "Próximamente",
    chooseVoice: "¿Qué voz cantas?",
    chooseVoiceHint: "Cada canción mostrará y tocará tu voz. Puedes cambiarla luego en esta página.",
    songs: "Canciones",
    play: "Reproducir",
    pause: "Pausa",
    looping: "Reproduciendo en bucle. Toca para pausar.",
    tempo: "Tempo (negras por minuto)",
    stop: "Parar",
    tap: "Marcar",
    tapTitle: "Toca al ritmo del pulso para fijar el tempo",
    resetTempo: bpm => `Volver al tempo de la partitura (${bpm})`,
    repeats: "Repeticiones",
    repeatsTitle: "Tocar las repeticiones, o cada compás una vez",
    fullscreen: "Pantalla completa",
    noRepeatsTitle: "Esta canción no tiene versión sin repeticiones",
    pauseForRepeats: "Pausa para activar o desactivar las repeticiones",
    clickVolume: "Volumen del metrónomo",
    me: "Mi voz",
    everyone: "Todos",
    othersTitle: "Sube y baja las otras voces",
    startingNotes: "Notas de inicio",
    startingNotesTitle: "Tocar la nota de inicio de cada voz, de arriba abajo",
    othersHint: "Ya has ensayado esta canción varias veces con tu voz sola. ¿Quieres probarla con el resto del coro?",
    yes: "Sí",
    no: "No",
    yourVoice: voice => `Tu voz: ${voice}`,
    directorMode: "Vista del director: todas las voces",
    director: "Director",
    reportNote: (song, bar, part, n, note, lyric) =>
      `${song}, compás ${bar}, ${part}: nota ${n} (${note}${lyric ? `, «${lyric}»` : ""})`,
    reportSubject: (song, bar) => `${song}, compás ${bar}`,
    reportSend: "Avisar por WhatsApp",
    reportEmail: "Avisar por correo",
    playFromHere: "Tocar desde este compás",
    help: "Ayuda",
    close: "Cerrar",
    print: "Imprimir partituras",
    printTitle: voice => voice ? `Imprimir la voz: ${voice}` : "Imprimir las partituras completas",
    printHint: "Marca las canciones que quieres imprimir. Cada una sale como está escrita, con sus repeticiones.",
    printAll: "Todas",
    printNone: "Ninguna",
    printMake: "Crear PDF",
    printMaking: (done, total) => `Creando el PDF… (${done} de ${total})`,
    printReady: pages => `Listo: ${pages} ${pages === 1 ? "página" : "páginas"}`,
    printSave: "Guardar PDF",
    printNothing: "Tu voz no tiene parte en estas canciones.",
    musicUpdated: date => `Música actualizada el ${date}`,
    helpControls: {
      "home-button": "Volver a la lista de canciones.",
      play: "Reproducir y pausar. Con teclado, la barra espaciadora hace lo mismo.",
      loop: "Toca dos veces reproducir para escuchar en bucle: al final vuelve al principio y sigue, hasta que toques reproducir o parar.",
      stop: "Parar y volver al principio.",
      repeats: "Repeticiones. Desactívalas para oír cada compás una vez. En gris si la canción no tiene versión sin ellas.",
      fullscreen: "Llena la pantalla con la app, sin las barras del navegador. Vuelve a tocar para salir.",
      tap: "Toca al ritmo del pulso para fijar el tempo.",
      tempo: "El tempo. La marca es el de la partitura; si te alejas, toca el número para volver a él.",
      speaker: "El volumen del metrónomo. Del todo a la izquierda, no suena.",
      others: "Desde solo tu voz, desliza hacia el grupo para oír las otras voces.",
      "starting-notes": "La nota de inicio de cada voz, una a una desde la más aguda, para dar las notas al coro. Vuelve a tocar para parar.",
    },
    helpNotes: [
      "Pulsa un compás para reproducir desde ahí. Si ya suena, salta al acabar el compás, para no perder el pulso.",
      "Los compases a los que más vuelves se marcan en naranja. La lista de canciones muestra cuánto has ensayado cada una y cuántos compases te siguen costando. Sigue las últimas dos semanas, así que cambia a medida que mejoras.",
      "Con ratón, señala una nota para ver su nombre.",
      "Tu voz, las repeticiones y el metrónomo, y el tempo y el volumen de las otras voces de cada canción, se guardan en este dispositivo.",
      "En el móvil, las canciones se ven mejor con el teléfono en horizontal.",
    ],
    homeScreenNote: "Para usar toda la pantalla en un iPhone, añade la app a tu pantalla de inicio: toca Compartir, luego Añadir a pantalla de inicio, y ábrela desde ahí.",
    directorNote: "Vista del director: se muestran todas las voces y suenan igual de fuerte, y las canciones empiezan sin repeticiones para que los números de compás coincidan con la partitura. Pulsa una nota para avisar de un error por WhatsApp o por correo: el mensaje dice la canción, el compás, la voz y la nota, y tú añades qué está mal y eliges a quién enviarlo. Para volver a una sola voz, elígela con el botón de la voz.",
    error: message => `Error: ${message}`,
    updated: (date, time) => `Actualizado el ${date} a las ${time}`,
    minutes: n => `${n} min`,
    hardBars: (n, weekAgo) => `${n} ${n === 1 ? "compás difícil" : "compases difíciles"}` +
      (weekAgo === undefined ? "" : ` (${weekAgo} hace una semana)`),
  },
};
const askedLang = new URLSearchParams(location.search).get("lang");
const lang = askedLang in STRINGS ? askedLang
  : navigator.language.toLowerCase().startsWith("en") ? "en" : "es";
const t = (key, ...args) => {
  const s = STRINGS[lang][key];
  return typeof s === "function" ? s(...args) : s;
};

// Fill in the page's fixed text from data-i18n* attributes.
function applyLanguage() {
  document.documentElement.lang = lang;
  for (const el of document.querySelectorAll("[data-i18n]")) el.textContent = t(el.dataset.i18n);
  for (const el of document.querySelectorAll("[data-i18n-title]")) el.title = t(el.dataset.i18nTitle);
  for (const el of document.querySelectorAll("[data-i18n-aria-label]")) {
    el.setAttribute("aria-label", t(el.dataset.i18nAriaLabel));
  }
  setPlayLabel();
  document.title = song && !$("player").hidden ? `${song.title} · ${t("appName")}` : t("appName");
}

const $ = id => document.getElementById(id);

// Settings kept in this browser between visits. Storage can be missing or
// blocked (private windows), so reads fall back to null and writes are dropped.
const store = {
  get(key) {
    try { return JSON.parse(localStorage.getItem(`choir.${key}`)); } catch { return null; }
  },
  set(key, value) {
    try { localStorage.setItem(`choir.${key}`, JSON.stringify(value)); } catch {}
  },
};

// The director's view, for checking the scores: every part shown and played
// alike, each bar once. Chosen like a voice, kept for this browser; ?director
// in the address also turns it on, and ?director=no off.
const askedDirector = new URLSearchParams(location.search).get("director");
if (askedDirector !== null) store.set("director", askedDirector !== "no");
const director = Boolean(store.get("director"));
document.body.classList.toggle("director", director);

// Google Analytics: which songs get opened and played. Only sent from the
// published site, so local testing isn't counted (elsewhere the events just
// wait in dataLayer, where the tests read them). Page views are sent by hand,
// since a song is only a #fragment of the URL.
const GA_ID = location.hostname === "mattvenn.github.io" ? "G-VEP6N5WR4B" : "";
window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
if (GA_ID) {
  const script = document.createElement("script");
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${GA_ID}`;
  document.head.append(script);
  gtag("js", new Date());
  gtag("config", GA_ID, { send_page_view: false });
}
const track = (event, params) => gtag("event", event, params);
const trackPage = (path, title) => track("page_view", {
  page_location: location.origin + location.pathname.replace(/\/$/, "") + path,
  page_title: title,
});

// Tone asks for the shortest audio buffer it can get, as for a live instrument;
// on phones, with Bluetooth especially, that crackles. Everything here is
// scheduled ahead, so a longer one costs nothing.
// Made here rather than by Tone, whose own wraps it and hides outputLatency.
const audioContext = new AudioContext({ latencyHint: "playback" });
Tone.setContext(audioContext);
// Notes and ticks are handed to the audio this far ahead (Tone's own is 0.1s).
// When a phone is busy for longer than that, a tick is handed over after its
// time: its 30ms click is cut short or lost, though the longer piano notes
// survive. Pressing play takes this long to start, which isn't noticed.
Tone.getContext().lookAhead = 0.25;
const transport = Tone.getTransport();
// Draw goes by the time the audio is worked out, but it's heard later: after
// the output buffer (longer for the hint above) and, over Bluetooth, the
// headphones' own delay. So what's drawn waits for what's heard.
// The output timestamp says which moment of the audio is coming out now, so
// the gap to the one being worked out is the whole delay in one. Adding up the
// two latencies instead came out 13-19ms more on every device tried, as if
// some of it were counted in both. They're the fallback: before the audio
// starts, where there's no timestamp, or where it's far out (older iPhones
// gave nonsense).
const outputDelay = () => {
  const stamp = audioContext.getOutputTimestamp?.();
  if (stamp?.performanceTime > 0) {
    const heardNow = stamp.contextTime + (performance.now() - stamp.performanceTime) / 1000;
    const delay = audioContext.currentTime - heardNow;
    if (delay >= 0 && delay < 1) return delay;
  }
  return (audioContext.baseLatency || 0) + (audioContext.outputLatency || 0);
};
const drawWhenHeard = (callback, time) => Tone.getDraw().schedule(callback, time + outputDelay());
// What's waiting to be drawn belongs to the music as it was going; after a
// pause, stop or jump it would move the highlight away from where it now is.
const cancelDraws = () => Tone.getDraw().cancel(0);
// Two pianos on the same samples: one plays your part, the other the rest,
// through a gain the slider fades from silent (your part alone) to full
// (the whole choir).
// A sampler only shares a buffer that has already loaded, so the pianos are
// made once the samples are in (see init).
const samples = new Tone.ToneAudioBuffers({ urls: PIANO_SAMPLES, baseUrl: PIANO_URL });
const othersGain = new Tone.Gain(0).toDestination();
let myPiano, othersPiano;
function makePianos() {
  const urls = Object.fromEntries(Object.keys(PIANO_SAMPLES).map(note => [note, samples.get(note)]));
  myPiano = new Tone.Sampler({ urls, release: 1 }).toDestination();
  othersPiano = new Tone.Sampler({ urls, release: 1 }).connect(othersGain);
}
const releaseAll = () => { myPiano?.releaseAll(); othersPiano?.releaseAll(); };
// the slider runs 0 (your part alone) to 100 (everyone); a short ramp, so
// dragging it doesn't click
const setOthers = percent => {
  $("others").value = percent;
  othersGain.gain.rampTo(percent / 100, 0.05);
};
const click = new Tone.Synth({
  oscillator: { type: "square" },
  envelope: { attack: 0.001, decay: 0.04, sustain: 0, release: 0.01 },
}).toDestination();
// the slider runs 0-100; 100 is as loud as half way was before, which could
// still be set too loud
const CLICK_MAX_GAIN = 0.09375;
const setClickVolume = percent => {
  click.volume.value = Tone.gainToDb(percent / 100 * CLICK_MAX_GAIN);
  // silent: no waves; then one more for each third of the way up
  document.querySelectorAll("#speaker .wave").forEach((wave, i) => {
    wave.classList.toggle("off", percent <= i * 100 / 3);
  });
};

let songs;         // scores/index.json
let song;          // scores/<id>.json
let songId;        // which song is loaded (`song` may be its version without repeats)
// While a score loads, the old one is gone and the new one isn't drawn yet, so
// what reads the drawing (redrawing on a resize, a tap on a bar, the
// highlight, the switches and play) waits; on a phone that can take a while.
let loading = false;
let osmd;
let mine = [];     // per part: whether it's your voice's
let currentBar = 0;

// note times are in quarters; scheduling in transport ticks means a tempo
// change takes effect immediately, even mid-playback
const ticks = quarters => `${Math.round(quarters * transport.PPQ)}i`;

const getJSON = async url => (await fetch(url)).json();

// The commit this code is from, which the deploy puts on app.js's address (see
// pages.yml); unset when run locally. The scores' addresses carry it too, so a
// new version's are fetched, not taken from the browser's cache.
const VERSION = new URL(document.currentScript.src).searchParams.get("v");
// Run locally there's no version, and a browser can keep a score from an earlier
// visit to go with a newer app.js, so each visit asks for them anew.
const LOADED = Date.now();
const fresh = url => `${url}?v=${VERSION || LOADED}`;

// The choir's four voices, and the part names each looks for in a song, in
// order. Where a score has Alto 1 and Alto 2 for the altos' and the tenors'
// lines, the song names them Alto and Tenor; the basses sing the Baritone.
const VOICE_PARTS = {
  Soprano: ["Soprano"],
  Alto: ["Alto"],
  Tenor: ["Tenor"],
  Bass: ["Bass", "Baritone"],
};

// Which parts of this song are the voice's. A song with four lines is sung top
// to bottom by Soprano, Alto, Tenor and Bass, whatever the lines are called: in
// Esa estrella (Soprano 1, Soprano 2, Baritone, Cello) the altos sing Soprano 2,
// the tenors the Baritone and the basses the cello. Otherwise the parts named
// for the voice; if none, the song's own part. Of the song loaded, unless
// another's data is given (printing a song that isn't open).
function voiceParts(voice, of = song) {
  const line = Object.keys(VOICE_PARTS).indexOf(voice);
  if (of.parts.length === 4 && line >= 0) return of.parts.map((_, i) => i === line);
  for (const name of VOICE_PARTS[voice] ?? []) {
    const flags = of.parts.map(p => p.name === name || p.name.startsWith(`${name} `));
    if (flags.some(Boolean)) return flags;
  }
  return of.parts.map(p => p.name === of.myPart);
}

// Your parts in this song; the director's are all of them, on the same piano
// at the same volume.
function myParts() {
  if (director) return song.parts.map(() => true);
  return voiceParts(store.get("voice"));
}

// On a first visit, ask which voice they sing before anything else opens;
// again from the chooser's "change" link. The director's view is the last
// choice, under a line.
function askVoice() {
  $("home").hidden = false;
  $("song-list").hidden = $("voice-line").hidden = true;
  $("voice-picker").hidden = false;
  $("voice-list").replaceChildren();
  return new Promise(resolve => {
    const choose = (label, voice) => {
      const button = document.createElement("button");
      button.textContent = label;
      button.addEventListener("click", () => {
        if (voice) store.set("voice", voice);
        track("choose_voice", { voice: voice ?? "director" });
        if (!voice !== director) return switchDirector(!voice);
        $("voice-picker").hidden = true;
        $("song-list").hidden = $("voice-line").hidden = false;
        resolve();
      });
      $("voice-list").append(button);
    };
    for (const voice of Object.keys(VOICE_PARTS)) choose(voice, voice);
    $("voice-list").append(document.createElement("hr"));
    choose(t("director"), null);
  });
}

// The director's view changes too much of the page to switch in place, so
// load it again, without a ?director that would switch it straight back.
function switchDirector(on) {
  store.set("director", on);
  const url = new URL(location.href);
  url.searchParams.delete("director");
  history.replaceState(null, "", url);
  location.reload();
}

async function init() {
  osmd = new opensheetmusicdisplay.OpenSheetMusicDisplay($("score"), {
    autoResize: false,  // we re-render ourselves so the highlight can follow
    backend: "svg",
    drawTitle: true,
    drawSubtitle: false,
    drawPartNames: true,
    // one drawn bar per score bar, so highlighting and clicking line up
    autoGenerateMultipleRestMeasuresFromRestMeasures: false,
  });
  checkVersion();

  songs = await getJSON(fresh("scores/index.json"));
  let group;
  for (const { id, title, group: songGroup } of songs) {
    // another group's songs (the junior choir's) come after a heading with its name
    if (songGroup !== group) {
      group = songGroup;
      const heading = document.createElement("li");
      heading.className = "group";
      heading.textContent = group;
      $("song-list").append(heading);
    }
    const link = document.createElement("a");
    link.href = `#${id}`;
    link.dataset.song = id;
    const stats = document.createElement("span");
    stats.className = "stats";
    link.append(title, stats);
    const item = document.createElement("li");
    item.append(link);
    $("song-list").append(item);
  }
  markUpcoming();
  if (!store.get("voice") && !director) await askVoice();
  await route();

  await Tone.loaded();
  makePianos();
  $("play").disabled = $("stop").disabled = false;
  updateSwitches();
}

// The songs the director wants practised next, listed by id in upcoming.json
// (edited by hand, no rebuild needed), get a green border and a label. A
// missing or broken list marks none and leaves the song list as it is.
async function markUpcoming() {
  let ids;
  try {
    ids = await getJSON(`upcoming.json?t=${Date.now()}`);
  } catch {
    return;
  }
  if (!Array.isArray(ids)) return;
  for (const id of ids) {
    const link = document.querySelector(`#song-list a[data-song="${CSS.escape(id)}"]`);
    if (!link || link.classList.contains("upcoming")) continue;
    link.classList.add("upcoming");
    const tag = document.createElement("span");
    tag.className = "upcoming-tag";
    tag.textContent = t("upcoming");
    link.prepend(tag);
  }
}

// Pages lets browsers keep the page for 10 minutes, so one opened soon after a
// new version is published, or left open in a tab, can be the old one: if so,
// load it again (not mid-song, and only once for each version, in case the
// reload still gets the old one). version.json is written at deploy time, so
// it's missing when run locally.
async function checkVersion() {
  let published;
  try {
    published = await (await fetch("version.json", { cache: "no-store" })).json();
  } catch {
    return;
  }
  if (VERSION && !published.commit.startsWith(VERSION)
      && !document.body.classList.contains("playing")) {
    let tried;
    try {
      tried = sessionStorage.getItem("choir.reloadedFor");
      sessionStorage.setItem("choir.reloadedFor", published.commit);
    } catch {}
    if (tried !== published.commit) {
      location.reload();
      return;
    }
  }
  showVersion(published);
}
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible" && songs) checkVersion();
});

// "Last updated <date>" on the chooser, linking to the published commit.
function showVersion({ commit, date }) {
  // in the viewer's own time zone
  const day = new Date(date).toLocaleDateString(lang, { day: "numeric", month: "long", year: "numeric" });
  const time = new Date(date).toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" });
  $("updated").href = `https://github.com/mattvenn/choir-app/commit/${commit}`;
  $("updated").textContent = t("updated", day, time);
  $("updated").hidden = false;
}

// What each control does, beside a copy of its icons from the toolbar, then
// the rest of how it works.
// ---- fullscreen ------------------------------------------------------------

// The whole app fills the screen, where the browser can: not on an iPhone,
// whose Safari only does it for videos, so there the button is hidden and
// the help says to add the app to the home screen, which opens it without
// Safari's bars (manifest.json). The prefixed names are for older iPads.
const canFullscreen = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled);
const standalone = navigator.standalone === true || matchMedia("(display-mode: standalone)").matches;
const isFullscreen = () => !!(document.fullscreenElement || document.webkitFullscreenElement);

function setFullscreen(on) {
  const target = on ? document.documentElement : document;
  const call = on ? target.requestFullscreen ?? target.webkitRequestFullscreen
                  : target.exitFullscreen ?? target.webkitExitFullscreen;
  // refused (e.g. not from a tap): the button just stays as it is
  Promise.resolve(call?.call(target)).catch(() => {});
}

function showFullscreen() {
  $("fullscreen").setAttribute("aria-pressed", isFullscreen());
}

$("fullscreen").hidden = !canFullscreen;
// Remembered from the button only, so leaving fullscreen some other way
// (Back, or switching apps) doesn't forget it.
$("fullscreen").addEventListener("click", () => {
  const on = !isFullscreen();
  store.set("fullscreen", on);
  setFullscreen(on);
});
for (const type of ["fullscreenchange", "webkitfullscreenchange"]) {
  document.addEventListener(type, showFullscreen);
}
// A page can only go fullscreen when someone taps, so if it was on last
// time, it comes back on the first tap anywhere.
if (canFullscreen && store.get("fullscreen")) {
  const again = () => {
    document.removeEventListener("click", again, true);
    if (!isFullscreen()) setFullscreen(true);
  };
  document.addEventListener("click", again, true);
}

const HELP_ICONS = {
  "home-button": "#home-button svg",
  play: "#play svg",
  loop: "#play svg",  // its looping arrows
  stop: "#stop svg",
  repeats: "#repeats svg",
  fullscreen: "#fullscreen svg",
  tap: "#tap svg",
  tempo: null,  // a slider with no icon of its own
  speaker: "#speaker",
  others: ".others svg",
  "starting-notes": "#starting-notes svg",
};
function showHelp() {
  const controls = Object.entries(t("helpControls")).filter(([id]) => (id !== "fullscreen" || canFullscreen) && (id !== "starting-notes" || director));
  $("help-controls").replaceChildren(...controls.map(([id, text]) => {
    const icons = document.createElement("span");
    icons.className = "help-icons";
    if (HELP_ICONS[id]) {
      icons.append(...[...document.querySelectorAll(HELP_ICONS[id])].map(svg => svg.cloneNode(true)));
    } else {
      icons.textContent = "♩";
    }
    // shown as they are at their fullest: play, repeats on, every wave
    icons.querySelectorAll(".icon-pause, .icon-off, .icon-collapse").forEach(el => el.remove());
    // the play button's picture has the loop's arrows too: one or the other
    icons.querySelectorAll(id === "loop" ? ".icon-play" : ".icon-loop").forEach(el => el.remove());
    icons.querySelectorAll(".off").forEach(el => el.classList.remove("off"));
    icons.querySelectorAll("[id]").forEach(el => el.removeAttribute("id"));
    const item = document.createElement("li");
    item.append(icons, text);
    return item;
  }));
  const notes = [...t("helpNotes"), ...(canFullscreen || standalone ? [] : [t("homeScreenNote")]),
                 ...(director ? [t("directorNote")] : [])];
  $("help-notes").replaceChildren(...notes.map(text => {
    const p = document.createElement("p");
    p.textContent = text;
    return p;
  }));
  $("help").showModal();
  // opening puts the focus on Close, which scrolls a long help to the bottom
  $("help").scrollTop = 0;
}

// ---- pages ---------------------------------------------------------------

// The URL says which page is open: #<song id> for a song, nothing for the
// chooser. So a reload or a shared link opens the song, and Back goes home.
async function route() {
  const id = location.hash.slice(1);
  if (songs.some(s => s.id === id)) await showSong(id);
  else showHome();
}

// Where the song you opened was on screen, so going home puts it back there:
// by the song, not the scroll position, as turning the phone in between lays
// the list out again. The app does this itself, not the browser, which would
// put back the song's scroll position instead.
let listPlace = null;
history.scrollRestoration = "manual";

function showHome() {
  if (song) stop();
  $("others-hint").hidden = true;
  stopStartingNotes();
  $("player").hidden = true;
  $("home").hidden = false;
  document.title = t("appName");
  const voice = store.get("voice");
  $("change-voice").textContent = director ? t("directorMode")
    : voice ? t("yourVoice", voice) : t("chooseVoice");
  showPracticeStats();
  const link = listPlace && document.querySelector(`#song-list a[data-song="${CSS.escape(listPlace.id)}"]`);
  if (link) window.scrollBy(0, link.getBoundingClientRect().top - listPlace.top);
  // one name in every language, so Analytics counts it as one page
  trackPage("/", STRINGS.en.appName);
}

async function showSong(id) {
  const link = document.querySelector(`#song-list a[data-song="${CSS.escape(id)}"]`);
  if (!$("home").hidden && link) listPlace = { id, top: link.getBoundingClientRect().top };
  $("others-hint").hidden = true;
  stopStartingNotes();
  // the score needs to be on screen to be laid out
  $("home").hidden = true;
  $("player").hidden = false;
  window.scrollTo(0, 0);
  if (id === songId) {
    document.title = `${song.title} · ${t("appName")}`;
    render();
  } else {
    // not the last song's score while this one comes
    $("score-wrap").style.visibility = "hidden";
    try {
      await loadSong(id);
    } finally {
      $("score-wrap").style.visibility = "";
    }
  }
  trackPage(`/${id}`, song.title);
}

// The repeats button works on a song with a version without them, and only
// while it isn't playing: it redraws the score, which would hold up the music.
function updateSwitches() {
  // songId is unset while the voice is being changed
  const hasShort = songs.find(s => s.id === songId)?.short;
  const playing = document.body.classList.contains("playing");
  $("repeats").disabled = !hasShort || playing || loading;
  $("repeats").title = t(!hasShort ? "noRepeatsTitle" : playing ? "pauseForRepeats" : "repeatsTitle");
  $("starting-notes").disabled = !myPiano || playing || loading;
}

// Load song `id`, written out or, if repeats are switched off and the song has
// one, the version with each bar once. Switching between those two keeps the
// tempo and how loud the others are.
async function loadSong(id) {
  loading = true;
  updateSwitches();
  try {
    await loadScore(id);
  } finally {
    loading = false;
    updateSwitches();
  }
}

async function loadScore(id) {
  const sameSong = id === songId;
  if (song) stop();
  const hasShort = songs.find(s => s.id === id).short;
  const noRepeats = $("repeats").getAttribute("aria-pressed") === "false";
  const file = hasShort && noRepeats ? `${id}-short` : id;
  song = await getJSON(fresh(`scores/${file}.json`));
  document.title = `${song.title} · ${t("appName")}`;
  history.replaceState(null, "", `#${id}`);
  await osmd.load(fresh(`scores/${file}.musicxml`));
  fixLyricHyphens();
  songId = id;
  updateSwitches();

  mine = myParts();

  // as last left on this song, or the song's own tempo and just your part;
  // the tempo goes up to twice the song's own
  if (!sameSong) {
    $("tempo").max = Math.round(song.tempo * 2);
    setTempo(store.get(`tempo.${id}`) ?? song.tempo);
    setOthers(store.get(`others.${id}`) ?? 0);
  }

  currentBar = 0;
  loading = false;  // from here on there's a drawing to read
  render();
  schedule();
}

const saveTempo = () => store.set(`tempo.${songId}`, transport.bpm.value);

// ---- score drawing -------------------------------------------------------

function render() {
  hideReport();  // its note may move
  osmd.Sheet.Instruments.forEach((inst, i) => { inst.Visible = mine[i]; });
  osmd.render();
  indexNotes();
  showBar(currentBar);
  showPending();
  drawHeat();
}

// OSMD lays out each staff's lyrics and then its hyphens, a staff at a time,
// so the hyphen that carries a word onto the next line ("mor- | tis") is
// placed before that line's lyrics are, and can land up on the staff. Lay out
// all the lyrics first, then all the hyphens. The calculator class isn't
// exported, so this patches it from the first score's (the player's, or one
// drawn for printing: they share the class).
let lyricsFixed = false;
function fixLyricHyphens(drawing = osmd) {
  if (lyricsFixed) return;
  lyricsFixed = true;
  Object.getPrototypeOf(drawing.graphic.calculator).calculateLyricsPosition = function () {
    for (const inst of this.graphicalMusicSheet.ParentMusicSheet.Instruments) {
      if (inst.HasLyrics) inst.LyricVersesNumbers.sort();
    }
    const entries = new Map();
    for (const system of this.musicSystems) {
      for (const line of system.StaffLines) {
        entries.set(line, this.calculateSingleStaffLineLyricsPosition(
          line, line.ParentStaff.ParentInstrument.LyricVersesNumbers));
      }
    }
    for (const lineEntries of entries.values()) this.calculateLyricsExtendsAndDashes(lineEntries);
  };
}

// ---- printing ------------------------------------------------------------

// A PDF of chosen parts of one or more songs, to download and print: each
// song drawn again on A4 pages with only those parts, bars of rest run
// together into one, and a footer with the song, parts and page. Drawn apart
// from the player's score, which stays as it is. The PDF libraries are only
// fetched the first time.
const PDF_LIBS = [
  "https://cdn.jsdelivr.net/npm/jspdf@2.5.2/dist/jspdf.umd.min.js",
  "https://cdn.jsdelivr.net/npm/svg2pdf.js@2.2.4/dist/svg2pdf.umd.min.js",
];
const A4 = { width: 210, height: 297 };  // mm
let pdfLibs = null;
function loadPdfLibs() {
  pdfLibs ??= PDF_LIBS.reduce((ready, src) => ready.then(() => new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = src;
    script.onload = resolve;
    script.onerror = () => reject(new Error(`couldn't load ${src}`));
    document.head.append(script);
  })), Promise.resolve());
  pdfLibs.catch(() => { pdfLibs = null; });  // offline: try again next time
  return pdfLibs;
}

// What goes in the PDF: `ids`, the songs in order; for each, the parts of
// `voice` (yours, by default) or, given `parts` (song id → a flag per part, as
// in `mine`), those. Each song is drawn as the director's original prints it,
// repeat signs, endings and D.C. included, whatever the repeats button says:
// the score its index entry names for printing, or, with no repeats, its
// own. With `allParts`, every part (the director's full scores). `onProgress`
// hears how many songs are done, of how many. Resolves to the PDF as a Blob,
// with its number of pages as `pages`.
async function partsPdf(ids, { voice = store.get("voice"), parts = {}, allParts = false,
                               onProgress = () => {} } = {}) {
  await loadPdfLibs();
  const dates = await musicDates();
  const doc = new window.jspdf.jsPDF({ unit: "mm", format: "a4" });
  let first = true;
  for (const [done, id] of ids.entries()) {
    onProgress(done, ids.length);
    const entry = songs.find(s => s.id === id);
    if (!entry) throw new Error(`no song ${id}`);
    // the parts are the same in every version of a song
    const data = await getJSON(fresh(`scores/${id}.json`));
    const flags = parts[id] ?? (allParts ? data.parts.map(() => true) : voiceParts(voice, data));
    if (!flags.some(Boolean)) continue;
    for (const svg of await printPages(entry.print ?? id, flags)) {
      if (!first) doc.addPage();
      first = false;
      await doc.svg(svg, { x: 0, y: 0, ...A4 });
    }
    doc.setProperties({ title: ids.length === 1 ? data.title : t("appName") });
    footers(doc, data.title, data.parts.filter((_, i) => flags[i]).map(p => p.name), dates[id]);
  }
  if (first) throw new NothingToPrint();
  const blob = doc.output("blob");
  blob.pages = doc.getNumberOfPages();
  return blob;
}
class NothingToPrint extends Error {}

// OSMD's spacing for a printout, in staff spaces: its defaults are 5 above
// and below the page, 5 above the title and 7 between lines.
const PRINT_SPACING = {
  PageTopMargin: 3,
  PageBottomMargin: 4,  // the footer goes in it
  TitleTopDistance: 2,
  MinimumDistanceBetweenSystems: 3,
  MinSkyBottomDistBetweenSystems: 2,
};
// the sizes tried to save a page, down to 85%
const PRINT_ZOOMS = [0.95, 0.9, 0.85];

// The song's pages as SVG, with only the parts flagged; drawn off screen at A4.
async function printPages(file, flags) {
  const holder = document.createElement("div");
  holder.className = "print-drawing";
  document.body.append(holder);
  try {
    const drawing = new opensheetmusicdisplay.OpenSheetMusicDisplay(holder, {
      autoResize: false,
      backend: "svg",
      pageFormat: "A4_P",
      pageBackgroundColor: "#FFFFFF",
      drawTitle: true,
      drawSubtitle: false,
      drawPartNames: true,
      // on paper, a run of empty bars reads better as one
      autoGenerateMultipleRestMeasuresFromRestMeasures: true,
    });
    await drawing.load(fresh(`scores/${file}.musicxml`));
    fixLyricHyphens(drawing);
    drawing.Sheet.Instruments.forEach((inst, i) => { inst.Visible = flags[i]; });
    // on paper, less space round the title and between lines than on screen
    Object.assign(drawing.EngravingRules, PRINT_SPACING);
    drawing.render();
    // a song that spills a little onto another page is drawn a little smaller,
    // if that saves the page; never so small that it's hard to read
    const full = drawing.Drawer.Backends.length;
    for (const zoom of PRINT_ZOOMS) {
      if (drawing.Drawer.Backends.length < full) break;
      drawing.zoom = zoom;
      drawing.render();
    }
    if (drawing.Drawer.Backends.length >= full && drawing.zoom !== 1) {
      drawing.zoom = 1;
      drawing.render();
    }
    const pages = drawing.Drawer.Backends.map(b => b.getSvgElement());
    pages.forEach(drawElisions);
    pages.forEach(sizesInPixels);
    return pages.map(svg => svg.cloneNode(true));
  } finally {
    holder.remove();
  }
}

// The PDF's built-in fonts have no ‿ (the elision in "no‿hi"), which would
// print as "?": put a space in its place and draw the arc under it. Measured
// while the drawing is on the page.
function drawElisions(svg) {
  for (const text of svg.querySelectorAll("text")) {
    const chars = [...text.textContent];
    const at = chars.flatMap((c, i) => c === "‿" ? [i] : []);
    if (!at.length) continue;
    text.textContent = chars.map(c => c === "‿" ? " " : c).join("");
    for (const i of at) {
      const box = text.getExtentOfChar(i);
      const y = box.y + box.height * 0.8;
      const arc = document.createElementNS("http://www.w3.org/2000/svg", "path");
      arc.setAttribute("d", `M${box.x} ${y}Q${box.x + box.width / 2} ${y + box.height * 0.25} ${box.x + box.width} ${y}`);
      arc.setAttribute("fill", "none");
      arc.setAttribute("stroke", text.getAttribute("fill") || "#000");
      arc.setAttribute("stroke-width", box.height * 0.06);
      text.after(arc);
    }
  }
}

// OSMD gives some text a size in points (the endings' numbers, Fine, D.C.),
// which svg2pdf takes for nothing, so they'd print invisibly small: in
// pixels, at 96 to the inch.
function sizesInPixels(svg) {
  for (const text of svg.querySelectorAll("text[font-size$='pt']")) {
    text.setAttribute("font-size", `${parseFloat(text.getAttribute("font-size")) * 4 / 3}px`);
  }
}

// When each song's music was last changed, by id ("2026-11-07"), from
// scores/dates.json, written when the site is deployed; none run locally.
async function musicDates() {
  try {
    return await getJSON(fresh("scores/dates.json"));
  } catch {
    return {};
  }
}

// "7 November 2026", "7 de noviembre de 2026"
const longDate = day => new Date(day).toLocaleDateString(lang === "en" ? "en-GB" : "es-ES",
  { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

// Number the pages still unnumbered (this song's): "Title · Alto · 2/3", and
// when its music was last changed, if known.
function footers(doc, title, partNames, changed) {
  const total = doc.getNumberOfPages();
  doc.numbered ??= 0;
  const from = doc.numbered + 1;
  doc.setFont("helvetica", "normal");
  doc.setFontSize(8);
  doc.setTextColor(120);
  for (let page = from; page <= total; page++) {
    doc.setPage(page);
    const text = [title, partNames.join(", "), `${page - from + 1}/${total - from + 1}`,
                  ...(changed ? [t("musicUpdated", longDate(changed))] : [])].join(" · ");
    doc.text(text, A4.width / 2, A4.height - 8, { align: "center" });
  }
  doc.numbered = total;
}

// Save the PDF: a phone's share sheet where it takes files (Save to Files,
// Print, WhatsApp), as an iPhone home screen app can't download; otherwise a
// download. Sharing has to follow a tap, hence "Save PDF" after "Make PDF".
async function savePdf(blob, name) {
  const file = new File([blob], name, { type: "application/pdf" });
  if (navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file] });
      return;
    } catch (err) {
      if (err.name === "AbortError") return;  // closed the share sheet
    }
  }
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
}

// The home page's print panel: a tick box per song, as listed, grouped the
// same. The ticks are kept; the first time, the songs coming up are ticked.
let madePdf = null;  // { blob, name } once made, until the ticks change

function printTicks() {
  return [...document.querySelectorAll("#print-list input:checked")].map(i => i.value);
}

function showPrint() {
  const stored = store.get("printSongs");
  const ticked = new Set(stored ?? [...document.querySelectorAll("#song-list a.upcoming")]
    .map(a => a.dataset.song));
  $("print-title").textContent = t("printTitle", director ? null : store.get("voice"));
  $("print-list").replaceChildren();
  let group;
  for (const { id, title, group: songGroup } of songs) {
    if (songGroup !== group) {
      group = songGroup;
      const heading = document.createElement("li");
      heading.className = "group";
      heading.textContent = group;
      $("print-list").append(heading);
    }
    const box = document.createElement("input");
    box.type = "checkbox";
    box.value = id;
    box.checked = ticked.has(id);
    const label = document.createElement("label");
    label.append(box, title);
    const item = document.createElement("li");
    item.append(label);
    $("print-list").append(item);
  }
  printTicksChanged(false);
  $("print").showModal();
}

function printTicksChanged(save = true) {
  if (save) store.set("printSongs", printTicks());
  madePdf = null;
  $("print-save").hidden = true;
  $("print-status").textContent = "";
  $("print-make").disabled = !printTicks().length;
}

async function makePrint() {
  const ids = printTicks();
  $("print-make").disabled = true;
  $("print-save").hidden = true;
  try {
    const blob = await partsPdf(ids, {
      allParts: director,
      onProgress: (done, total) => { $("print-status").textContent = t("printMaking", done, total); },
    });
    // the ticks may have changed while it was being made
    if (printTicks().join() !== ids.join()) return;
    const voice = director ? "" : store.get("voice") ?? "";
    const name = ids.length === 1 ? songs.find(s => s.id === ids[0]).title : t("appName");
    madePdf = { blob, name: `${name}${voice ? ` - ${voice}` : ""}.pdf` };
    $("print-status").textContent = t("printReady", blob.pages);
    $("print-save").hidden = false;
    track("print", { songs: ids.join(","), voice: voice || "director", pages: blob.pages });
  } catch (err) {
    $("print-status").textContent = err instanceof NothingToPrint ? t("printNothing")
      : t("error", err.message);
  } finally {
    $("print-make").disabled = !printTicks().length;
  }
}

$("print-button").addEventListener("click", showPrint);
$("print-list").addEventListener("change", () => printTicksChanged());
$("print-all").addEventListener("click", () => {
  for (const box of document.querySelectorAll("#print-list input")) box.checked = true;
  printTicksChanged();
});
$("print-none").addEventListener("click", () => {
  for (const box of document.querySelectorAll("#print-list input")) box.checked = false;
  printTicksChanged();
});
$("print-make").addEventListener("click", makePrint);
$("print-save").addEventListener("click", () => madePdf && savePdf(madePdf.blob, madePdf.name));

// ---- note names on hover ---------------------------------------------------

let pitchOf = new Map();  // each drawn note's SVG group → its pitch
// for the director's reports, each drawn note's SVG group → its bar (as an
// index), part, place among the part's notes in the bar, pitch and syllable
let noteInfo = new Map();
function indexNotes() {
  pitchOf = new Map();
  noteInfo = new Map();
  osmd.GraphicSheet.MeasureList.forEach((bar, index) => {
    for (const measure of bar) {
      if (!measure?.ParentStaffLine) continue;  // a hidden part's
      let place = 0;
      for (const entry of measure.staffEntries) {
        for (const voice of entry.graphicalVoiceEntries) {
          for (const note of voice.notes) {
            const g = note.getSVGGElement();
            const { Pitch: pitch, ParentVoiceEntry: voiceEntry } = note.sourceNote;
            if (!g || !pitch) continue;
            pitchOf.set(g, pitch);
            const lyric = voiceEntry.LyricsEntries.values().map(l => l.Text).join(" / ");
            noteInfo.set(g, { index, part: measure.ParentStaff.ParentInstrument.Name,
                              place: ++place, pitch, lyric });
          }
        }
      }
    }
  });
}

const NOTE_NAMES = {
  en: ["C", "D", "E", "F", "G", "A", "B"],
  es: ["Do", "Re", "Mi", "Fa", "Sol", "La", "Si"],
}[lang];

// e.g. "Fa♯4": OSMD's pitch has the note as semitones above C, and octave 1
// for the one from middle C, which is octave 4 by the usual numbering
function noteName(pitch) {
  const letter = NOTE_NAMES[[0, 2, 4, 5, 7, 9, 11].indexOf(pitch.FundamentalNote)];
  const accidental = { "-2": "𝄫", "-1": "♭", 1: "♯", 2: "𝄪" }[pitch.AccidentalHalfTones] ?? "";
  return { letter, accidental, octave: pitch.Octave + 3 };
}

const noteText = pitch => {
  const { letter, accidental, octave } = noteName(pitch);
  return `${letter}${accidental}${octave}`;
};

// The label is only rewritten when the note changes: rewriting it on every
// mouse move made Chrome redo the ♯ (which comes from another font) and flicker.
let tipPitch = null;
function showNoteName(e) {
  const pitch = e.pointerType === "mouse" && pitchOf.get(e.target.closest(".vf-stavenote")) || null;
  $("note-tip").hidden = !pitch;
  if (pitch !== tipPitch) {
    tipPitch = pitch;
    if (pitch) {
      const { letter, accidental, octave } = noteName(pitch);
      const sign = document.createElement("span");
      sign.className = "accidental";
      sign.textContent = accidental;
      $("note-tip").replaceChildren(letter, ...(accidental ? [sign] : []), String(octave));
    }
  }
  if (!pitch) return;
  const r = $("score").getBoundingClientRect();
  Object.assign($("note-tip").style, { left: `${e.clientX - r.left}px`, top: `${e.clientY - r.top}px` });
}

// Bounding box in pixels (relative to #score) of bar `index` across all visible staves.
function barBox(index) {
  if (loading) return null;
  const unit = 10 * osmd.zoom;
  const svg = $("score").querySelector("svg");
  const offX = svg.getBoundingClientRect().left - $("score").getBoundingClientRect().left;
  const offY = svg.getBoundingClientRect().top - $("score").getBoundingClientRect().top;
  // hidden parts still have measures, parked at the origin
  const staves = (osmd.GraphicSheet.MeasureList[index] || [])
    .filter(m => m && m.ParentStaffLine && m.ParentStaff.ParentInstrument.Visible);
  if (!staves.length) return null;
  // Top to bottom, in staff spaces, it takes in all its line has drawn above and
  // below the staves: ledger lines, and lyrics, which low notes push further
  // down. Scrolling goes by it, so the words come into view with the bar.
  let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
  for (const m of staves) {
    const ps = m.PositionAndShape;
    const line = m.ParentStaffLine.PositionAndShape;
    const y = line.AbsolutePosition.y;
    left = Math.min(left, ps.AbsolutePosition.x);
    right = Math.max(right, ps.AbsolutePosition.x + ps.Size.width);
    top = Math.min(top, y - 1, y + line.BorderMarginTop);
    bottom = Math.max(bottom, y + 5, y + line.BorderMarginBottom);  // a staff is 4 spaces tall
  }
  const margin = 0.5;
  return {
    left: offX + left * unit,
    top: offY + (top - margin) * unit,
    width: (right - left) * unit,
    height: (bottom - top + 2 * margin) * unit,
  };
}

function showBar(index) {
  currentBar = index;
  const box = barBox(index);
  const hl = $("highlight");
  hl.hidden = !box;
  if (!box) return;
  const moved = hl.style.top !== `${box.top}px`;
  Object.assign(hl.style, {
    left: `${box.left}px`, top: `${box.top}px`,
    width: `${box.width}px`, height: `${box.height}px`,
  });
  if (moved && transport.state === "started") keepInView(box);
}

// Scroll so the bar's line sits below the sticky header when it's out of view,
// or when the next line is: so it's on screen before its first bar starts and
// you can read ahead. Out of what's on screen, which on a phone zoomed out or
// under the browser's toolbars is less than the window.
function keepInView(box) {
  const header = document.querySelector("header").offsetHeight;
  const view = window.visualViewport;
  const bottom = view ? Math.min(window.innerHeight, view.offsetTop + view.height) : window.innerHeight;
  const scoreTop = $("score").getBoundingClientRect().top;
  const top = scoreTop + box.top;
  const next = nextLine(box);
  const inView = (t, h) => t >= header && t + h <= bottom;
  if (inView(top, box.height) && (!next || inView(scoreTop + next.top, next.height))) return;
  window.scrollBy({ top: top - header - 16, behavior: "smooth" });
}

// The line printed below the one `box` is on (every bar on a line has the same
// top), or null on the last line.
function nextLine(box) {
  let next = null;
  for (let i = 0; i < osmd.GraphicSheet.MeasureList.length; i++) {
    const b = barBox(i);
    if (b && b.top > box.top && (!next || b.top < next.top)) next = b;
  }
  return next;
}

function barAt(x, y) {
  for (let i = 0; i < song.measures.length; i++) {
    const b = barBox(i);
    if (b && x >= b.left && x < b.left + b.width && y >= b.top && y < b.top + b.height) return i;
  }
  return -1;
}

// ---- the director's reports ----------------------------------------------

// The drawn note nearest a tap at x, y (relative to #score), if the tap is on
// or close by one: a note head is small to hit on a phone.
function noteNear(x, y) {
  const r = $("score").getBoundingClientRect();
  const reach = 12 * osmd.zoom;
  let best = null, bestDistance = reach;
  for (const g of noteInfo.keys()) {
    const b = g.getBoundingClientRect();
    const dx = Math.max(b.left - r.left - x, 0, x - (b.right - r.left));
    const dy = Math.max(b.top - r.top - y, 0, y - (b.bottom - r.top));
    const distance = Math.hypot(dx, dy);
    if (distance <= bestDistance) [best, bestDistance] = [g, distance];
  }
  return best;
}

// Under the tapped note: which note it is, links that open WhatsApp or an
// email with that and a link to the song filled in, for the director to say
// what's wrong and choose who to send it to, and a button to play from its bar.
let reportBar = 0;
function showReport(g) {
  const { index, part, place, pitch, lyric } = noteInfo.get(g);
  const what = t("reportNote", song.title, printedBar(index), part, place, noteText(pitch), lyric);
  const link = `${location.origin}${location.pathname}#${songId}`;
  $("report-what").textContent = what;
  const message = encodeURIComponent(`${what}\n${link}\n\n`);
  $("report-send").href = `https://wa.me/?text=${message}`;
  const subject = encodeURIComponent(t("reportSubject", song.title, printedBar(index)));
  $("report-email").href = `mailto:?subject=${subject}&body=${message}`;
  reportBar = index;
  const s = $("score").getBoundingClientRect();
  const b = g.getBoundingClientRect();
  Object.assign($("report").style, {
    left: `${Math.min(Math.max(b.left + b.width / 2 - s.left, 140), s.width - 140)}px`,
    top: `${b.bottom - s.top + 8}px`,
  });
  $("report").hidden = false;
}
const hideReport = () => { $("report").hidden = true; };

// ---- practice record -----------------------------------------------------

// Kept per song in this browser: for each printed bar, how many times you went
// back over it and how many times it was played to its end, and the time spent
// playing. The counts halve every two weeks, so they follow how you play now.
// A bar's hardness is how often you go back over it for each time it's played:
// a bar fades as you play on past it, while a song left alone keeps its map.
const HALF_LIFE = 14 * 24 * 3600e3;
const DAY = 24 * 3600e3;
const HARD = 0.5;  // from this hardness a bar counts as hard on the song list

const printedBar = i => song.printedBars?.[i] ?? i + 1;
const barRange = (from, to) => Array.from({ length: to - from + 1 }, (_, k) => from + k);
// the +1 keeps a single slip from marking a bar as hard
const hardness = ([back, played]) => back / (played + 1);
const hardBars = practice => Object.values(practice.bars).filter(c => hardness(c) >= HARD).length;

// A song's record, with its counts aged to now.
function practiceOf(id) {
  const practice = store.get(`practice.${id}`) ?? { bars: {}, seconds: 0, at: Date.now(), history: [] };
  const now = Date.now();
  const fade = 0.5 ** ((now - practice.at) / HALF_LIFE);
  for (const counts of Object.values(practice.bars)) {
    counts[0] *= fade;
    counts[1] *= fade;
  }
  practice.at = now;
  return practice;
}

// Adds practice on the open song: bars (as indexes of the version played) gone
// back over and played to the end, and seconds played. The history is the
// count of hard bars at the end of each day practised, to show progress.
function recordPractice({ back = [], played = [], seconds = 0 }) {
  if (director) return;  // checking a score isn't practising it
  const practice = practiceOf(songId);
  const add = (i, k) => { (practice.bars[printedBar(i)] ??= [0, 0])[k]++; };
  back.forEach(i => add(i, 0));
  played.forEach(i => add(i, 1));
  practice.seconds += seconds;
  practice.last = Date.now();
  const day = Math.floor(practice.last / DAY);
  const hard = hardBars(practice);
  if (practice.history.at(-1)?.[0] === day) practice.history.at(-1)[1] = hard;
  else practice.history = [...practice.history, [day, hard]].slice(-60);
  for (const counts of Object.values(practice.bars)) counts.forEach((n, k) => { counts[k] = Math.round(n * 1000) / 1000; });
  store.set(`practice.${songId}`, practice);
}

// Bar `i` has played to its end. If a bar before it was clicked while playing,
// that's going back over the bars from there to here.
function barPlayed(i) {
  const back = pendingBar !== null && pendingBar <= i ? barRange(pendingBar, i) : [];
  const seconds = (barTicks[i + 1] - barTicks[i]) / transport.PPQ * 60 / transport.bpm.value;
  recordPractice({ back, played: [i], seconds });
}

// Tints each bar by how hard it is, under the highlight.
function drawHeat() {
  if (director) return;  // no practice record
  const { bars } = practiceOf(songId);
  const marks = [];
  song.measures.forEach((_, i) => {
    const level = Math.min(hardness(bars[printedBar(i)] ?? [0, 0]), 1);
    const box = level >= 0.15 && barBox(i);
    if (!box) return;
    const mark = document.createElement("div");
    Object.assign(mark.style, {
      left: `${box.left}px`, top: `${box.top}px`,
      width: `${box.width}px`, height: `${box.height}px`,
      opacity: level,
    });
    marks.push(mark);
  });
  $("heat").replaceChildren(...marks);
}

// Under each song on the list: time practised, when, and how many hard bars,
// with how many there were a week before if that's changed.
function showPracticeStats() {
  const relative = new Intl.RelativeTimeFormat(lang, { numeric: "auto" });
  for (const { id } of songs) {
    const practice = practiceOf(id);
    const stats = [];
    if (practice.last) {
      const today = Math.floor(Date.now() / DAY);
      stats.push(t("minutes", Math.max(1, Math.round(practice.seconds / 60))),
                 relative.format(Math.floor(practice.last / DAY) - today, "day"));
      const hard = hardBars(practice);
      const weekAgo = practice.history.findLast(([day]) => day <= today - 7)?.[1];
      if (hard || weekAgo) stats.push(t("hardBars", hard, weekAgo === hard ? undefined : weekAgo));
    }
    const line = document.querySelector(`#song-list [data-song="${id}"] .stats`);
    line.textContent = stats.join(" · ");
    line.hidden = !stats.length;
  }
}

// ---- playback ------------------------------------------------------------

// Tone turns a tick position into seconds at the tempo of the moment and back,
// and files the event on the whole tick below, so where an event lands can be a
// tick out depending on the tempo it was scheduled at. Each bar line's tick is
// noted when the song is scheduled, so jumps go to where its events really are.
let barTicks = [];  // per bar, then the end of the song
let endTick = 0;    // where it stops: a beat after the end, for the last note to ring
const eventTick = quarters => Math.floor(transport.toTicks(ticks(quarters)));

// Every note of every part is scheduled once, yours on one piano and the rest on the other.
function schedule() {
  transport.cancel();
  barTicks = [...song.measures, song.length].map(eventTick);
  song.parts.forEach((part, i) => {
    for (const [midi, start, dur] of part.notes) {
      const pitch = Tone.Frequency(midi, "midi").toNote();
      transport.schedule(time => {
        const seconds = dur * 60 / transport.bpm.value;
        (mine[i] ? myPiano : othersPiano).triggerAttackRelease(pitch, seconds, time, 0.7);
      }, ticks(start));
    }
  });
  song.measures.forEach((start, i) => {
    transport.schedule(time => drawWhenHeard(() => showBar(i), time), ticks(start));
    // two ticks early, so it's before a jump at the bar line; not through Draw,
    // which drops what it can't draw in time, as in a tab in the background
    transport.schedule(() => barPlayed(i), `${barTicks[i + 1] - 2}i`);
    // songs that change metre or tempo give each bar's beat
    const [length, count] = song.bars?.[i] ?? [song.beat, song.beatsPerBar];
    for (let beat = 0; beat < count; beat++) {
      transport.schedule(time => {
        if (Number($("click-volume").value)) click.triggerAttackRelease(beat ? "G5" : "C6", 0.03, time);
      }, ticks(start + beat * length));
    }
  });
  // on a loop, back to the start at the end of the last bar
  transport.schedule(() => loopBack(), `${barTicks.at(-2)}i`);
  // one extra beat so the last note can ring
  endTick = eventTick(song.length + 1);
  transport.schedule(time => drawWhenHeard(() => { stop(); showOthersHint(); }, time),
                     `${endTick}i`);
}

// the play button shows a pause icon while playing (see style.css)
function setPlayLabel() {
  const label = t(looping ? "looping" : document.body.classList.contains("playing") ? "pause" : "play");
  $("play").title = label;
  $("play").setAttribute("aria-label", label);
}

// While playing, keep the screen on, so the phone doesn't sleep and stop the
// music partway through (Screen Wake Lock API: Chrome, and iPhone from iOS
// 18.4, home screen app too). The phone drops the lock when the app goes to
// the background, so it's taken again on coming back while still playing.
let wakeLock = null;
async function keepAwake(on) {
  if (!on) {
    const lock = wakeLock;
    wakeLock = null;
    lock?.release().catch(() => {});
    return;
  }
  if (wakeLock || !navigator.wakeLock) return;
  wakeLock = "asking";
  try {
    const lock = await navigator.wakeLock.request("screen");
    if (wakeLock !== "asking") return lock.release();  // stopped meanwhile
    wakeLock = lock;
    lock.addEventListener("release", () => { if (wakeLock === lock) wakeLock = null; });
  } catch {
    if (wakeLock === "asking") wakeLock = null;  // refused, as in low power mode
  }
}
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible" && transport.state === "started") keepAwake(true);
});

// Double-tapping play plays on a loop: at the end of the last bar it goes back
// to bar 1, in time, as at a repeat sign. One tap (pause) or stop ends it.
// The play button shows looping arrows meanwhile (see style.css).
let looping = false;
let starting = false;
function setLooping(on) {
  looping = on;
  document.body.classList.toggle("looping", on);
  setPlayLabel();
  // turned on in the last bar, or while its last note rings
  if (on && transport.state === "started" && transport.ticks >= barTicks.at(-2)) loopBack(false);
}
// at the last bar's start (from schedule), or late
function loopBack(onTime = true) {
  if (!looping || pendingBar !== null) return;  // a bar tapped goes first
  if (onTime) queueJump(0, barTicks.at(-1));
  else queueJump(0);
}

async function play() {
  starting = true;
  await Tone.start();  // browsers only allow audio after a click
  // counted from a stop, not on every resume after a pause
  // with how loud the others are: 0 is your part alone, 100 everyone
  stopStartingNotes();
  if (transport.state === "stopped") {
    track("play", { song: songId, others: Number($("others").value) });
    countSoloPlay();
  }
  $("others-hint").hidden = true;  // back at the next stop, until answered
  transport.start();
  starting = false;
  document.body.classList.add("playing");  // the play button shows pause
  keepAwake(true);
  setPlayLabel();
  updateSwitches();
  // showBar only scrolls when the highlight moves, and after a stop it's already
  // waiting on bar 1, maybe far off screen
  const box = barBox(currentBar);
  if (box) keepInView(box);
}

function pause() {
  cancelJump();
  cancelDraws();
  transport.pause();
  releaseAll();
  keepAwake(false);
  looping = false;
  document.body.classList.remove("playing", "looping");
  setPlayLabel();
  updateSwitches();
  drawHeat();
}

function stop() {
  cancelJump();
  cancelDraws();
  transport.stop();
  releaseAll();
  keepAwake(false);
  looping = false;
  document.body.classList.remove("playing", "looping");
  setPlayLabel();
  updateSwitches();
  showBar(0);
  drawHeat();
}

// Clicking a bar: stopped or paused, play from it now; playing, go to it when
// the bar playing ends, so the beat carries on.
function goToBar(index) {
  if (transport.state === "started") queueJump(index);
  else seek(index);
}

function seek(index) {
  // paused, clicking the bar you stopped in or one before it is going back over them
  if (transport.state === "paused" && index <= currentBar) {
    recordPractice({ back: barRange(index, currentBar) });
  }
  cancelJump();
  cancelDraws();
  releaseAll();
  transport.ticks = barTicks[index];
  showBar(index);
  if (transport.state !== "started") play();
}

// The transport's loop makes the jump on the exact tick: at the next bar line
// it goes back (or forward) to the clicked bar, then the loop is switched off.
// Until then the clicked bar is marked as waiting.
let pendingBar = null;
// `barLine` is where to jump, if not the next.
function queueJump(index, barLine) {
  // transport.ticks is already a little ahead of what's heard. Past the last
  // bar line, while the last note rings (still the last bar, to the ear on a
  // phone), it goes at the end of that beat, before the song would stop.
  barLine ??= barTicks.find(t => t > transport.ticks) ?? endTick;
  pendingBar = index;
  // The loop points go through the same rounding, so each is set a tick early:
  // the loop starts just before the clicked bar's first notes, and goes back
  // just before the next bar's would sound. A tick is a few milliseconds.
  transport.setLoopPoints(Tone.Ticks(Math.max(barTicks[index] - 1, 0)), Tone.Ticks(barLine - 1));
  transport.loop = true;
  showPending();
}

transport.on("loop", time => {
  transport.loop = false;
  // unless another bar has been clicked in the moment before it's heard
  const done = pendingBar;
  drawWhenHeard(() => {
    if (pendingBar !== done) return;
    pendingBar = null;
    showPending();
  }, time);
});

function cancelJump() {
  transport.loop = false;
  pendingBar = null;
  showPending();
}

function showPending() {
  const box = pendingBar === null ? null : barBox(pendingBar);
  $("pending").hidden = !box;
  if (box) {
    Object.assign($("pending").style, {
      left: `${box.left}px`, top: `${box.top}px`,
      width: `${box.width}px`, height: `${box.height}px`,
    });
  }
}

// ---- tempo ---------------------------------------------------------------

// Tempo in quarter notes per minute, as on the slider, kept within its range.
const clampTempo = bpm => Math.round(Math.min(Math.max(bpm, $("tempo").min), $("tempo").max));

// Sets the tempo, and shows how it compares with the score's: a tick on the
// slider where the score's is, and the number becomes a button back to it.
function setTempo(bpm) {
  bpm = clampTempo(bpm);
  transport.bpm.value = bpm;
  $("tempo").value = bpm;
  const own = clampTempo(song.tempo);
  const { min, max } = $("tempo");
  $("tempo-tick").style.setProperty("--at", (own - min) / (max - min));
  const button = $("tempo-value");
  button.textContent = bpm;
  button.disabled = bpm === own;
  button.title = button.disabled ? "" : t("resetTempo", own);
  if (button.disabled) button.removeAttribute("aria-label");
  else button.setAttribute("aria-label", `${bpm}. ${t("resetTempo", own)}`);
}

function resetTempo() {
  setTempo(song.tempo);
  saveTempo();
}

// Tap the button along with the beat (the metronome's click) to set the tempo:
// from the second tap on, it follows the average of the last few gaps. A pause
// of 2 seconds starts a new count.
let taps = [];
function tap() {
  const now = performance.now() / 1000;
  if (taps.length && now - taps.at(-1) > 2) taps = [];
  taps = [...taps, now].slice(-5);
  if (taps.length < 2) return;
  const gap = (taps.at(-1) - taps[0]) / (taps.length - 1);
  // in cut time a beat is a half note, so the quarter-note tempo is twice the taps
  setTempo(60 / gap * song.beat);
  saveTempo();
}

// ---- the nudge to the other voices ------------------------------------------

// After playing a song from the start on your own a few times, a bubble
// pointing at the other voices' slider asks if you'd like to try it with the
// rest of the choir, when you stop or pause (not while singing). Yes brings
// them in at 25%. Only for those who've never moved the slider, and once
// answered, Yes or No, it never comes back.
const SOLO_PLAYS = 4;
const OTHERS_HINT_LEVEL = 25;
const offerOthers = () => !director && !store.get("othersHint") && !store.get("othersMoved");

function countSoloPlay() {
  if (!offerOthers() || Number($("others").value) > 0) return;
  store.set(`soloPlays.${songId}`, (store.get(`soloPlays.${songId}`) ?? 0) + 1);
}

function showOthersHint() {
  if (!offerOthers() || Number($("others").value) > 0 || $("player").hidden
      || (store.get(`soloPlays.${songId}`) ?? 0) < SOLO_PLAYS) return;
  $("others-hint").hidden = false;
  placeOthersHint();
}

// just under the slider, as near its middle as the screen allows, with the
// bubble's arrow on the middle of the slider
function placeOthersHint() {
  const hint = $("others-hint");
  if (hint.hidden) return;
  const slider = $("others").getBoundingClientRect();
  const middle = slider.left + slider.width / 2;
  const left = Math.max(8, Math.min(middle - hint.offsetWidth / 2, innerWidth - hint.offsetWidth - 8));
  hint.style.left = `${left}px`;
  hint.style.top = `${slider.bottom + 10}px`;
  hint.style.setProperty("--arrow", `${middle - left}px`);
}

function answerOthersHint(yes) {
  store.set("othersHint", yes ? "yes" : "no");
  $("others-hint").hidden = true;
  track("others_hint", { song: songId, answer: yes ? "yes" : "no" });
  if (yes) {
    setOthers(OTHERS_HINT_LEVEL);
    store.set(`others.${songId}`, OTHERS_HINT_LEVEL);
  }
}

// ---- starting notes (the director's) -----------------------------------------

// Each voice's first note in the song, one at a time from the top voice down,
// as the director gives the choir their notes. A voice that comes in late
// still gets its own first note; instruments (Esa estrella's cello) get none.
const STARTING_NOTE_GAP = 1000;  // ms from one note to the next
const STARTING_NOTE_LENGTH = 0.9;  // seconds
let startingTimers = [];
const isVoice = name => Object.values(VOICE_PARTS).flat()
  .some(voice => name === voice || name.startsWith(`${voice} `));

function stopStartingNotes() {
  if (!startingTimers.length) return;
  startingTimers.forEach(clearTimeout);
  startingTimers = [];
  myPiano?.releaseAll();
  $("starting-notes").setAttribute("aria-pressed", false);
}

async function playStartingNotes() {
  await Tone.start();  // browsers only allow audio after a click
  const pitches = song.parts.filter(p => isVoice(p.name) && p.notes.length).map(p => p.notes[0][0]);
  $("starting-notes").setAttribute("aria-pressed", true);
  startingTimers = pitches.map((pitch, i) => setTimeout(() => {
    myPiano.triggerAttackRelease(Tone.Frequency(pitch, "midi").toNote(), STARTING_NOTE_LENGTH);
  }, i * STARTING_NOTE_GAP));
  // done once the last has rung
  startingTimers.push(setTimeout(() => {
    startingTimers = [];
    $("starting-notes").setAttribute("aria-pressed", false);
  }, (pitches.length - 1) * STARTING_NOTE_GAP + STARTING_NOTE_LENGTH * 1000));
}

// ---- wiring --------------------------------------------------------------

let lastTap = 0;
const togglePlay = () => {
  if (loading) return;
  // a second tap straight after the first: on a loop, and playing
  const now = performance.now();
  const double = now - lastTap < 400;
  lastTap = double ? 0 : now;
  if (double) {
    if (transport.state !== "started" && !starting) play().then(() => setLooping(true));
    else setLooping(true);
    return;
  }
  if (starting) return;
  if (transport.state !== "started") return play();
  pause();
  showOthersHint();
};
$("play").addEventListener("click", togglePlay);
// Space is play/pause everywhere, instead of scrolling or pressing the focused control
document.addEventListener("keydown", e => {
  if (e.code !== "Space" || e.repeat || $("play").disabled || $("player").hidden) return;
  e.preventDefault();
  togglePlay();
});
// buttons and checkboxes act on Space's keyup, so swallow that too
document.addEventListener("keyup", e => { if (e.code === "Space") e.preventDefault(); });
// back to the start, and up to the top of the score to see it
$("stop").addEventListener("click", () => {
  stop();
  showOthersHint();
  window.scrollTo({ top: 0, behavior: "smooth" });
});
$("home-button").addEventListener("click", () => {
  history.pushState(null, "", location.pathname + location.search);
  showHome();
});
// song links, and Back/Forward between a song and the chooser
window.addEventListener("popstate", () => { route().catch(showError); });
// Redraw the score with `change`, keeping the highlighted bar where it was on
// screen though the score is laid out differently: the page keeps its height
// while it's redrawn, the highlight goes straight to the bar instead of
// sliding, then the page scrolls.
async function keepingPlace(change) {
  const anchor = $("highlight").getBoundingClientRect().top;
  const wrap = $("score-wrap");
  wrap.style.minHeight = `${wrap.offsetHeight}px`;
  $("highlight").style.transition = "none";
  try {
    await change();
    wrap.style.minHeight = "";
    window.scrollBy(0, $("highlight").getBoundingClientRect().top - anchor);
  } catch (err) {
    showError(err);
  } finally {
    wrap.style.minHeight = "";
    $("highlight").getBoundingClientRect();  // so the jump is drawn before sliding comes back
    $("highlight").style.transition = "";
  }
}

// Switching version stays on the same printed bar (its first time through,
// going to the written-out one), so play carries on from there.
$("repeats").addEventListener("click", e => {
  const button = e.currentTarget;
  const repeats = button.getAttribute("aria-pressed") === "false";
  button.setAttribute("aria-pressed", repeats);
  store.set("repeats", repeats);
  const bar = printedBar(currentBar);
  keepingPlace(async () => {
    await loadSong(songId);
    // or, from a first ending, which the version without repeats leaves out, the bar after
    const index = Math.max(song.measures.findIndex((_, i) => printedBar(i) >= bar), 0);
    transport.ticks = barTicks[index];
    showBar(index);
  });
});
// repeats on or off is remembered across songs; to start with, on, except for
// the director, who checks each bar once, against the score's bar numbers
$("repeats").setAttribute("aria-pressed", store.get("repeats") ?? !director);
// the metronome volume is remembered across songs, the tempo for each song
if (store.get("clickVolume") !== null) $("click-volume").value = store.get("clickVolume");
setClickVolume(Number($("click-volume").value));
$("click-volume").addEventListener("input", e => {
  setClickVolume(Number(e.target.value));
  store.set("clickVolume", Number(e.target.value));
});
$("others").addEventListener("input", e => {
  setOthers(Number(e.target.value));
  store.set(`others.${songId}`, Number(e.target.value));
  store.set("othersMoved", true);  // found it: no need for the hint
  $("others-hint").hidden = true;
});
$("starting-notes").addEventListener("click", () => {
  if (startingTimers.length) stopStartingNotes();
  else playStartingNotes();
});
$("others-hint-yes").addEventListener("click", () => answerOthersHint(true));
$("others-hint-no").addEventListener("click", () => answerOthersHint(false));
addEventListener("resize", placeOthersHint);
// counted once on letting go, not at every step of the drag
$("others").addEventListener("change", e => {
  track("others_volume", { song: songId, others: Number(e.target.value) });
});
$("help-button").addEventListener("click", showHelp);
$("change-voice").addEventListener("click", async () => {
  await askVoice();
  songId = null;  // so the song open before is loaded again with the new voice
  showHome();
});
$("tempo").addEventListener("input", e => {
  setTempo(Number(e.target.value));
  saveTempo();
});
$("tap").addEventListener("click", tap);
$("tempo-value").addEventListener("click", resetTempo);
$("score").addEventListener("click", e => {
  if (loading) return;
  const r = $("score").getBoundingClientRect();
  const [x, y] = [e.clientX - r.left, e.clientY - r.top];
  // the director's tap on a note opens its report; elsewhere it plays the bar
  const note = director && noteNear(x, y);
  if (note) return showReport(note);
  hideReport();
  if ($("play").disabled) return;
  const bar = barAt(x, y);
  if (bar >= 0) goToBar(bar);
});
for (const [id, by] of [["report-send", "whatsapp"], ["report-email", "email"]]) {
  $(id).addEventListener("click", () => {
    track("report", { song: songId, by });
    hideReport();
  });
}
$("report-play").addEventListener("click", () => {
  hideReport();
  if (!$("play").disabled) goToBar(reportBar);
});
document.addEventListener("keydown", e => { if (e.key === "Escape") hideReport(); });
$("score").addEventListener("pointermove", showNoteName);
$("score").addEventListener("pointerleave", () => {
  $("note-tip").hidden = true;
  tipPitch = null;
});
let resizeTimer;
window.addEventListener("resize", () => {
  clearTimeout(resizeTimer);
  // a score still loading is drawn at the new size once it's in
  resizeTimer = setTimeout(() => { if (song && !loading && !$("player").hidden) render(); }, 200);
});

function showError(err) {
  $("status").textContent = t("error", err.message);
  console.error(err);
}

applyLanguage();
init().catch(showError);
