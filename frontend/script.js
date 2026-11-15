// ===== Konfigurimi =====
const API_URL = "http://127.0.0.1:5000";
const SEND_INTERVAL_MS = 150;   // sa shpesh dërgohet një frame (~7 fps)
const THRESHOLD = 0.6;          // nën këtë besueshmëri nuk shfaqet shkronja
const HOLD_MS = 1000;           // sa gjatë duhet mbajtur shenja që të shtohet

// ===== Elementet =====
const video = document.getElementById("video");
const overlay = document.getElementById("overlay");
const capture = document.getElementById("capture");
const placeholder = document.getElementById("placeholder");
const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const letterEl = document.getElementById("letter");
const confFill = document.getElementById("confFill");
const confText = document.getElementById("confText");
const handHint = document.getElementById("handHint");
const output = document.getElementById("output");
const autoAdd = document.getElementById("autoAdd");
const statusEl = document.getElementById("status");
const statusText = document.getElementById("statusText");

let stream = null;
let timer = null;
let busy = false;

// gjendja për shtimin automatik
let candidate = null;
let candidateSince = 0;
let alreadyAdded = false;

// ===== Lidhja me backend =====
async function checkBackend() {
  try {
    const res = await fetch(`${API_URL}/health`);
    const ok = res.ok;
    statusEl.className = "status " + (ok ? "online" : "offline");
    statusText.textContent = ok ? "Backend i lidhur" : "Backend nuk përgjigjet";
  } catch {
    statusEl.className = "status offline";
    statusText.textContent = "Backend offline";
  }
}
checkBackend();
setInterval(checkBackend, 5000);

// ===== Kamera =====
startBtn.onclick = async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { width: 640, height: 480 },
    });
    video.srcObject = stream;
    await video.play();
    placeholder.classList.add("hidden");
    startBtn.disabled = true;
    stopBtn.disabled = false;
    timer = setInterval(sendFrame, SEND_INTERVAL_MS);
  } catch (err) {
    alert("Nuk u hap kamera: " + err.message);
  }
};

stopBtn.onclick = () => {
  clearInterval(timer);
  stream?.getTracks().forEach((t) => t.stop());
  video.srcObject = null;
  placeholder.classList.remove("hidden");
  startBtn.disabled = false;
  stopBtn.disabled = true;
  clearOverlay();
  showPrediction(null);
};

// ===== Dërgimi i frame-it =====
async function sendFrame() {
  if (busy || !video.videoWidth) return;
  busy = true;

  // Frame-i dërgohet SI PASQYRË (njëlloj si e sheh përdoruesi)
  capture.width = 320;
  capture.height = 240;
  const ctx = capture.getContext("2d");
  ctx.save();
  ctx.translate(capture.width, 0);
  ctx.scale(-1, 1);
  ctx.drawImage(video, 0, 0, capture.width, capture.height);
  ctx.restore();
  const image = capture.toDataURL("image/jpeg", 0.7);

  try {
    const res = await fetch(`${API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image }),
    });
    const data = await res.json();
    showPrediction(data);
    drawLandmarks(data.landmarks);
  } catch {
    showPrediction(null);
    clearOverlay();
  } finally {
    busy = false;
  }
}

// ===== Shfaqja e rezultatit =====
function showPrediction(data) {
  if (!data || !data.hand) {
    letterEl.textContent = "–";
    setConfidence(0);
    handHint.textContent = "Asnjë dorë e detektuar";
    resetCandidate();
    return;
  }

  const conf = data.confidence ?? 0;
  setConfidence(conf);
  handHint.textContent = "Dora u detektua";

  if (conf >= THRESHOLD && data.letter) {
    letterEl.textContent = data.letter;
    handleAutoAdd(data.letter);
  } else {
    letterEl.textContent = "?";
    resetCandidate();
  }
}

function setConfidence(c) {
  const pct = Math.round(c * 100);
  confFill.style.width = pct + "%";
  confText.textContent = pct + "%";
}

// ===== Shtimi automatik i shkronjave =====
function handleAutoAdd(letter) {
  if (!autoAdd.checked) return;
  const now = Date.now();

  if (letter !== candidate) {
    candidate = letter;
    candidateSince = now;
    alreadyAdded = false;
    return;
  }
  if (!alreadyAdded && now - candidateSince >= HOLD_MS) {
    output.textContent += letter;
    alreadyAdded = true; // e njëjta shkronjë s'shtohet sërish pa e ndërruar/hequr dorën
  }
}

function resetCandidate() {
  candidate = null;
  alreadyAdded = false;
}

document.getElementById("spaceBtn").onclick = () => (output.textContent += " ");
document.getElementById("backBtn").onclick = () =>
  (output.textContent = output.textContent.slice(0, -1));
document.getElementById("clearBtn").onclick = () => (output.textContent = "");

// ===== Vizatimi i pikave të dorës =====
const CONNECTIONS = [
  [0, 1], [1, 2], [2, 3], [3, 4],          // gishti i madh
  [0, 5], [5, 6], [6, 7], [7, 8],          // tregues
  [5, 9], [9, 10], [10, 11], [11, 12],     // i mesëm
  [9, 13], [13, 14], [14, 15], [15, 16],   // unazor
  [13, 17], [17, 18], [18, 19], [19, 20],  // i vogël
  [0, 17],
];

function clearOverlay() {
  overlay.getContext("2d").clearRect(0, 0, overlay.width, overlay.height);
}

function drawLandmarks(points) {
  overlay.width = overlay.clientWidth;
  overlay.height = overlay.clientHeight;
  const ctx = overlay.getContext("2d");
  ctx.clearRect(0, 0, overlay.width, overlay.height);
  if (!points || points.length !== 21) return;

  const P = points.map(([x, y]) => [x * overlay.width, y * overlay.height]);

  ctx.strokeStyle = "#4ade80";
  ctx.lineWidth = 2;
  for (const [a, b] of CONNECTIONS) {
    ctx.beginPath();
    ctx.moveTo(...P[a]);
    ctx.lineTo(...P[b]);
    ctx.stroke();
  }
  ctx.fillStyle = "#ffffff";
  for (const [x, y] of P) {
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fill();
  }
}