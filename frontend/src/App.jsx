import { useEffect, useRef, useState } from "react";

const GAUGES = [
  { key: "coolant_temp_c", label: "Coolant", unit: "°C", min: 50, max: 130, danger: 118, warn: 105, start: 92 },
  { key: "oil_pressure_kpa", label: "Oil pressure", unit: "kPa", min: 0, max: 400, danger: 100, warn: 170, start: 280, low: true },
  { key: "battery_voltage", label: "Battery", unit: "V", min: 10, max: 15, danger: 11.5, warn: 12.0, start: 13.9, decimals: 1, low: true },
  { key: "tyre_pressure_psi", label: "Tyre (lowest)", unit: "psi", min: 0, max: 40, danger: 20, warn: 28, start: 32, low: true },
  { key: "brake_fluid_pct", label: "Brake fluid", unit: "%", min: 0, max: 100, danger: 30, warn: 50, start: 78, low: true },
  { key: "fuel_pct", label: "Fuel", unit: "%", min: 0, max: 100, danger: 8, warn: 15, start: 46, low: true },
];

const STATUS_STYLE = {
  stop: { bg: "#7f1d1d", text: "#fecaca" },
  garage_now: { bg: "#78350f", text: "#fde68a" },
  caution: { bg: "#713f12", text: "#fef08a" },
  ok: { bg: "#14532d", text: "#bbf7d0" },
};

function gaugeColor(g, v) {
  if (v == null) return "#475569";
  const bad = g.low ? v < g.danger : v >= g.danger;
  const warn = g.low ? v < g.warn : v >= g.warn;
  if (bad) return "#ef4444";
  if (warn) return "#f59e0b";
  return "#22c55e";
}

function Gauge({ g, value }) {
  const pct = value == null ? 0 : Math.max(0, Math.min(1, (value - g.min) / (g.max - g.min))) * 100;
  const color = gaugeColor(g, value);
  return (
    <div className="gauge">
      <div className="gauge-head">
        <span>{g.label}</span>
        <b style={{ color }}>{value == null ? "–" : value.toFixed(g.decimals ?? 0)} {g.unit}</b>
      </div>
      <div className="track"><div className="fill" style={{ width: `${pct}%`, background: color }} /></div>
    </div>
  );
}

const jitter = (v, g) => {
  const step = (g.max - g.min) * 0.02;
  const next = v + (Math.random() - 0.5) * step * 2;
  return Math.max(g.min, Math.min(g.max, next));
};

export default function App() {
  const [values, setValues] = useState(() => Object.fromEntries(GAUGES.map((g) => [g.key, g.start])));
  const [live, setLive] = useState(false);
  const [result, setResult] = useState(null);
  const [garages, setGarages] = useState([]);
  const [location, setLocation] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [ocrText, setOcrText] = useState("");
  const inFlight = useRef(false);

  const analyze = async (vals) => {
    if (inFlight.current) return;
    inFlight.current = true;
    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(vals),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Analysis failed");
      setResult(data);
      setError("");
    } catch (e) {
      setError(String(e.message || e));
    } finally {
      inFlight.current = false;
    }
  };

  // Live mode: readings drift every 2 seconds and are re-analysed.
  useEffect(() => {
    if (!live) return;
    const id = setInterval(() => {
      setValues((prev) => {
        const next = Object.fromEntries(GAUGES.map((g) => [g.key, jitter(prev[g.key], g)]));
        analyze(next);
        return next;
      });
    }, 2000);
    return () => clearInterval(id);
  }, [live]);

  // Analyse once on load so the status panel is never empty.
  useEffect(() => { analyze(values); }, []);

  const setOne = (key, v) => {
    const next = { ...values, [key]: Number(v) };
    setValues(next);
    analyze(next);
  };

  const findGarages = () => {
    if (!navigator.geolocation) {
      setError("This browser cannot share your location. Enter a place name in a map app instead.");
      return;
    }
    setBusy(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const loc = { lat: pos.coords.latitude, lon: pos.coords.longitude };
        setLocation(loc);
        try {
          const res = await fetch(`/api/garages?lat=${loc.lat}&lon=${loc.lon}&radius_km=10`);
          const data = await res.json();
          if (!res.ok) throw new Error(data.detail || "Garage search failed");
          setGarages(data.garages);
          if (data.garages.length === 0) setError("No repair shops found within 10 km. Try a map app.");
          else setError("");
        } catch (e) {
          setError(String(e.message || e));
        } finally {
          setBusy(false);
        }
      },
      () => {
        setBusy(false);
        setError("Location access was denied. Allow it in the browser to find nearby garages.");
      }
    );
  };

  const uploadPhoto = async (file) => {
    if (!file) return;
    setBusy(true);
    setError("");
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await fetch("/api/analyze-image", { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Could not read the photo");
      setOcrText(data.text || "");
      if (Object.keys(data.readings || {}).length === 0) {
        setError(data.message || "No readings found in the photo.");
        return;
      }
      setValues((v) => ({ ...v, ...data.readings }));
      setResult(data);
      setError("");
    } catch (e) {
      setError(String(e.message || e));
    } finally {
      setBusy(false);
    }
  };

  const status = result?.status || "ok";
  const style = STATUS_STYLE[status];

  return (
    <div className="app">
      <header>
        <h1>Engine Health Monitor</h1>
        <p>Live readings, plain-language diagnosis, and the nearest garage. Not a substitute for a mechanic.</p>
      </header>

      <section className="banner" style={{ background: style.bg, color: style.text }}>
        <div>
          <div className="banner-status">{status === "stop" ? "STOP" : status === "garage_now" ? "GO TO GARAGE" : status === "caution" ? "CAUTION" : "ALL CLEAR"}</div>
          <div className="banner-text">{result?.headline || "Analysing…"}</div>
        </div>
        <button className="btn" onClick={() => setLive(!live)}>{live ? "Stop live monitor" : "Start live monitor"}</button>
      </section>

      {error && <div className="error">{error}</div>}

      <div className="grid">
        <section className="card">
          <h2>Vehicle gauges</h2>
          {GAUGES.map((g) => <Gauge key={g.key} g={g} value={values[g.key]} />)}
        </section>

        <section className="card">
          <h2>Set readings by hand</h2>
          <p className="hint">Drag a slider to test a fault. Changes are analysed immediately.</p>
          {GAUGES.map((g) => (
            <label key={g.key} className="slider">
              <span>{g.label}: <b>{values[g.key].toFixed(g.decimals ?? 0)} {g.unit}</b></span>
              <input type="range" min={g.min} max={g.max} step={g.decimals ? 0.1 : 1}
                value={values[g.key]} onChange={(e) => setOne(g.key, e.target.value)} />
            </label>
          ))}
          <div className="section-label">Or photograph a gauge or label</div>
          <input type="file" accept="image/*" onChange={(e) => uploadPhoto(e.target.files[0])} disabled={busy} />
          {ocrText && <details><summary>Text read from photo</summary><pre>{ocrText}</pre></details>}
        </section>
      </div>

      {result && result.issues.length > 0 && (
        <section className="card">
          <h2>What is wrong and what to do</h2>
          {result.issues.map((i) => (
            <div key={i.reading + i.title} className={`issue ${i.severity}`}>
              <div className="issue-head">
                <b>{i.title}</b>
                <span className={`tag ${i.severity}`}>{i.severity}</span>
                <span className={`tag ${i.safe_to_drive ? "safe" : "unsafe"}`}>{i.safe_to_drive ? "Can drive carefully" : "Do not drive"}</span>
              </div>
              <div className="hint">{LABELS_FOR[i.reading]}: {i.value}</div>
              <p><b>Likely cause:</b> {i.probable_cause}</p>
              <p><b>Right now:</b> {i.temporary_action}</p>
              <p><b>Permanent fix:</b> {i.permanent_action}</p>
            </div>
          ))}
        </section>
      )}

      <section className="card">
        <h2>Nearest repair shops</h2>
        <button className="btn" onClick={findGarages} disabled={busy}>{busy ? "Searching…" : "Find garages near me"}</button>
        {location && <p className="hint">Searched from {location.lat.toFixed(4)}, {location.lon.toFixed(4)} within 10 km.</p>}
        {garages.map((g, i) => (
          <div key={i} className="garage">
            <div>
              <b>{g.name}</b>
              <div className="hint">{g.distance_km} km away{g.phone ? ` · ${g.phone}` : ""}</div>
            </div>
            <a className="btn ghost" target="_blank" rel="noreferrer"
              href={`https://www.openstreetmap.org/?mlat=${g.lat}&mlon=${g.lon}#map=16/${g.lat}/${g.lon}`}>Map</a>
          </div>
        ))}
      </section>
    </div>
  );
}

const LABELS_FOR = {
  coolant_temp_c: "Coolant temperature",
  oil_pressure_kpa: "Oil pressure",
  battery_voltage: "Battery voltage",
  tyre_pressure_psi: "Lowest tyre pressure",
  brake_fluid_pct: "Brake fluid level",
  fuel_pct: "Fuel level",
};
