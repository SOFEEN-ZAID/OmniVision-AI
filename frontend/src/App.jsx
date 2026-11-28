
import AdvancedAnalytics from "./AdvancedAnalytics";
import { useState, useEffect, useRef } from "react";
import axios from "axios";

import {
  ScanEye, LayoutDashboard, Camera, Image as ImageIcon,
  ScanText, Hand, Mic, Brain, History, Cpu,
  BarChart3, Download, Upload, Play, Square,
  Volume2, Trash2, RefreshCw, Activity,
  ShieldCheck, Menu, Settings
} from "lucide-react";

import {
  ResponsiveContainer, BarChart, Bar, XAxis,
  YAxis, Tooltip, PieChart, Pie, Cell,
  LineChart, Line, CartesianGrid
} from "recharts";

import "./App.css";

const BASE = "";
const gestureSessionId = crypto.randomUUID();

const api = axios.create({
  baseURL: BASE, headers: { "X-Gesture-Session": gestureSessionId }
});

const pages = [
  ["Dashboard", LayoutDashboard],
  ["Live Camera", Camera],
  ["Image Detection", ImageIcon],
  ["Document OCR", ScanText],
  ["Hand Gestures", Hand],
  ["Voice Assistant", Mic],
  ["Visual AI", Brain],
  ["Gesture Analytics", Activity],
  ["Analytics", BarChart3],
  ["Advanced Analytics", Activity],
  ["History", History],
  ["System Information", Cpu],
  ["Settings", Settings]
];

const COLORS = [
  "#818cf8", "#22d3ee", "#34d399",
  "#f59e0b", "#f472b6", "#a78bfa"
];

function downloadFile(name, content, type = "text/plain") {
  const url = URL.createObjectURL(
    new Blob([content], { type })
  );

  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function downloadCSV(name, rows) {
  if (!rows?.length) return;

  const keys = Object.keys(rows[0]);

  const escape = value => {
    let text = String(value ?? "");

    if (/^\s*[=+\-@]/.test(text)) {
      text = "'" + text;
    }

    return '"' + text.replaceAll('"', '""') + '"';
  };

  const content = [
    keys.map(escape).join(","),
    ...rows.map(row =>
      keys.map(key => escape(row[key])).join(",")
    )
  ].join("\n");

  downloadFile(name, content, "text/csv");
}

function Metric({ label, value, Icon = Activity }) {
  return (
    <div className="metric">
      <Icon size={23} />
      <span>{label}</span>
      <strong>{value ?? "—"}</strong>
    </div>
  );
}

function Panel({ title, children }) {
  return (
    <section className="panel">
      <h2>{title}</h2>
      {children}
    </section>
  );
}

function DataTable({ rows = [] }) {
  if (!rows.length) {
    return <p className="muted">No records available.</p>;
  }

  const keys = Object.keys(rows[0]).filter(
    key => key !== "annotated_image"
  );

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            {keys.map(key => (
              <th key={key}>{key.replaceAll("_", " ")}</th>
            ))}
          </tr>
        </thead>

        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {keys.map(key => (
                <td key={key}>
                  {typeof row[key] === "object"
                    ? JSON.stringify(row[key])
                    : String(row[key] ?? "")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function FrequencyChart({ data = [] }) {
  if (!data.length) {
    return <p className="muted">No chart data yet.</p>;
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data}>
        <CartesianGrid stroke="#263449" strokeDasharray="3 3" />
        <XAxis dataKey="name" stroke="#94a3b8" />
        <YAxis stroke="#94a3b8" allowDecimals={false} />
        <Tooltip
          contentStyle={{
            background: "#172033",
            border: "1px solid #334155",
            color: "#fff"
          }}
        />
        <Bar dataKey="count" fill="#818cf8" radius={[6, 6, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

function frequency(rows, key) {
  const counts = {};

  rows.forEach(row => {
    const name = row[key] || "Unknown";
    counts[name] = (counts[name] || 0) + 1;
  });

  return Object.entries(counts).map(([name, count]) => ({
    name, count
  }));
}

export default function App() {
  const [demoMode, setDemoMode] = useState(true);
  const [page, setPage] = useState("Dashboard");
  const [sidebar, setSidebar] = useState(true);
  const [online, setOnline] = useState(false);
  const [system, setSystem] = useState({});
  const [analytics, setAnalytics] = useState({});
  const [history, setHistory] = useState([]);
  const [gestureHistory, setGestureHistory] = useState([]);
  const [voiceHistory, setVoiceHistory] = useState([]);
  const [supported, setSupported] = useState([]);
  const [commands, setCommands] = useState({});
  const [prompts, setPrompts] = useState({});
  const [visualStatus, setVisualStatus] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState(null);
  const [confidence, setConfidence] = useState(0.45);
  const [saveHistory, setSaveHistory] = useState(false);

  const [detections, setDetections] = useState([]);
  const [detectionAvailable, setDetectionAvailable] = useState(false);
  const [ocrText, setOcrText] = useState("");
  const [ocrRecords, setOcrRecords] = useState([]);
  const [gestureSnapshot, setGestureSnapshot] = useState({});

  const [question, setQuestion] = useState("");
  const [device, setDevice] = useState("Auto");
  const [maxTokens, setMaxTokens] = useState(128);
  const [visualConversation, setVisualConversation] = useState([]);

  const [command, setCommand] = useState("");
  const [response, setResponse] = useState(null);
  const [transcription, setTranscription] = useState(null);
  const [language, setLanguage] = useState("auto");
  const [audioFile, setAudioFile] = useState(null);
  const [recording, setRecording] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [rate, setRate] = useState(165);
  const [volume, setVolume] = useState(1);

  const [cameraOn, setCameraOn] = useState(false);
  const [cameras, setCameras] = useState([]);
  const [cameraId, setCameraId] = useState("");
  const [swap, setSwap] = useState(false);
  const [gestureVoice, setGestureVoice] = useState(false);
  const [liveResult, setLiveResult] = useState(null);

  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const recorderRef = useRef(null);
  const audioStreamRef = useRef(null);
  const runningRef = useRef(false);
  const generationRef = useRef(0);
  const timerRef = useRef(null);
  const pageRef = useRef(page);
  const captureRef = useRef(null);
  const cameraPendingRef = useRef(false);
  const lastGestureRef = useRef({ text: "", time: 0 });

  function showError(err) {
    const detail = err?.response?.data?.detail;

    setError(
      typeof detail === "string"
        ? detail
        : detail
          ? JSON.stringify(detail)
          : err.message || "Something went wrong."
    );
  }

  async function refreshData() {
    try {
      const [sys, stats, records] = await Promise.all([
        api.get("/api/system"),
        api.get("/api/analytics"),
        api.get("/api/history")
      ]);

      setDemoMode(sys.headers["x-omnivision-demo"] === "1");
      setSystem(sys.data);
      setAnalytics(stats.data);
      setHistory(records.data.history);
      setOnline(true);

    } catch {
      setOnline(false);
    }
  }

  useEffect(() => {
    refreshData();

    api.get("/api/gestures/supported")
      .then(r => setSupported(r.data.gestures))
      .catch(() => {});

    api.get("/api/voice/commands")
      .then(r => setCommands(r.data.groups))
      .catch(() => {});

    api.get("/api/visual/prompts")
      .then(r => setPrompts(r.data))
      .catch(() => {});

    const interval = setInterval(refreshData, 5000);

    return () => {
      clearInterval(interval);
      runningRef.current = false;
      clearTimeout(timerRef.current);
      streamRef.current?.getTracks().forEach(t => t.stop());
      audioStreamRef.current?.getTracks().forEach(t => t.stop());
    };
  }, []);

  useEffect(() => {
    if (page === "Visual AI") {
      api.get("/api/visual/status")
        .then(r => setVisualStatus(r.data))
        .catch(showError);
    }
  }, [page]);

  useEffect(() => {
    if (!file) {
      setPreview("");
      return;
    }

    const url = URL.createObjectURL(file);
    setPreview(url);

    return () => URL.revokeObjectURL(url);
  }, [file]);

  function stopCamera() {
    runningRef.current = false;
    generationRef.current += 1;

    clearTimeout(timerRef.current);

    streamRef.current?.getTracks().forEach(t => t.stop());
    streamRef.current = null;

    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }

    setCameraOn(false);
  }

  function navigate(nextPage) {
    if (busy || recording) {
      setNotice("Finish the current operation first.");
      return;
    }

    stopCamera();

    pageRef.current = nextPage;

    setPage(nextPage);
    setFile(null);
    setResult(null);
    setLiveResult(null);
    setError("");
    setNotice("");
  }

  async function runTask(task) {
    setBusy(true);
    setError("");
    setNotice("");

    try {
      await task();
    } catch (err) {
      showError(err);
    } finally {
      setBusy(false);
    }
  }

    async function speak(text, selectedRate = rate) {
    if (!text) return;

    try {
      if (!("speechSynthesis" in window)) {
        throw new Error(
          "Speech synthesis is not supported by this browser."
        );
      }

      window.speechSynthesis.cancel();

      const speech = new SpeechSynthesisUtterance(
        String(text).slice(0, 2000)
      );

      speech.lang = "en-IN";
      speech.rate = Math.max(
        0.5,
        Math.min(2, selectedRate / 165)
      );

      speech.volume = volume;
      speech.pitch = 1;

      speech.onerror = (event) => {
        if (
          event.error !== "canceled" &&
          event.error !== "interrupted"
        ) {
          setError("Speech playback failed: " + event.error);
        }
      };

      window.speechSynthesis.speak(speech);

      setError("");
      setNotice("Speaking on your device.");

    } catch (err) {
      showError(err);
    }
  }

  function selectFile(event) {
    setFile(event.target.files?.[0] || null);
    setResult(null);
    setVisualConversation([]);
  }

  async function analyzeImage(endpoint) {
    if (!file) {
      setError("Please upload an image first.");
      return;
    }

    await runTask(async () => {
      const form = new FormData();

      form.append("file", file);
      form.append("confidence", confidence);
      form.append("save", saveHistory);

      if (endpoint === "/api/visual/analyze") {
        if (!question.trim()) {
          throw new Error("Enter a visual question.");
        }

        form.append("question", question);
        form.append("device", device);
        form.append("max_tokens", maxTokens);
      }

      if (endpoint !== "/api/visual/analyze") {
        await api.post("/api/visual/release");
      }

      const { data } = await api.post(endpoint, form);

      setResult(data);

      if (endpoint === "/api/detect") {
        setDetections(data.detections || []);
        setDetectionAvailable(true);
      }

      if (endpoint === "/api/ocr") {
        setOcrText(data.text);
        setOcrRecords(data.records || []);
      }

      if (endpoint === "/api/visual/analyze") {
        setVisualConversation(old => [
          ...old,
          { question, answer: data.answer }
        ].slice(-20));

        if (autoSpeak) await speak(data.answer);

        const status = await api.get("/api/visual/status");
        setVisualStatus(status.data);
      }

      await refreshData();
    });
  }

  async function listCameras() {
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();

      setCameras(
        devices.filter(d => d.kind === "videoinput")
      );
    } catch (err) {
      showError(err);
    }
  }

  async function startCamera() {
    if (cameraPendingRef.current || runningRef.current) return;

    cameraPendingRef.current = true;
    lastGestureRef.current = { text: "", time: 0 };
    setError("");

    const generation = ++generationRef.current;
    const mode = page;

    try {
      await api.post("/api/visual/release");

      if (mode === "Hand Gestures") {
        await api.post("/api/gestures/reset");
        setGestureHistory([]);
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          ...(cameraId ? {
            deviceId: { exact: cameraId }
          } : {}),
          width: { ideal: 640 },
          height: { ideal: 480 }
        },
        audio: false
      });

      if (
        generation !== generationRef.current ||
        pageRef.current !== mode
      ) {
        stream.getTracks().forEach(t => t.stop());
        return;
      }

      streamRef.current = stream;

      videoRef.current.srcObject = stream;
      await videoRef.current.play();

      runningRef.current = true;
      setCameraOn(true);

      await listCameras();

      captureRef.current = document.createElement("canvas");

      async function processFrame() {
        if (
          !runningRef.current ||
          generation !== generationRef.current
        ) return;

        try {
          const video = videoRef.current;
          const canvas = captureRef.current;

          if (!video?.videoWidth) {
            timerRef.current = setTimeout(processFrame, 200);
            return;
          }

          canvas.width = 640;
          canvas.height = Math.round(
            640 * video.videoHeight / video.videoWidth
          );

          canvas.getContext("2d").drawImage(
            video, 0, 0, canvas.width, canvas.height
          );

          const blob = await new Promise(resolve =>
            canvas.toBlob(resolve, "image/jpeg", 0.8)
          );

          if (!blob) throw new Error("Camera capture failed.");

          const form = new FormData();

          form.append("file", blob, "frame.jpg");

          let endpoint = "/api/detect";

          if (mode === "Hand Gestures") {
            endpoint = "/api/gestures/frame";

            form.append("swap", swap);
            form.append("voice", false);
            form.append("rate", rate);
            form.append("volume", volume);
          } else {
            form.append("confidence", confidence);
            form.append("save", false);
          }

          const { data } = await api.post(endpoint, form);

          if (
            !runningRef.current ||
            generation !== generationRef.current
          ) return;

          setLiveResult(data);

          if (mode === "Hand Gestures") {
            setGestureSnapshot(data);
            if (gestureVoice) {
              const text = data.combined || (data.hands || []).filter(h => h.gesture !== 'Custom Gesture').map(h => h.hand + ' hand, ' + h.gesture).join(', ');
              const now = Date.now();
              if (!text) {
                lastGestureRef.current.text = '';
              } else if (text !== lastGestureRef.current.text && now - lastGestureRef.current.time >= 2500) {
                lastGestureRef.current = { text, time: now };
                speak(text);
              }
            }

            setGestureHistory(data.history || []);
          } else {
            setDetections(data.detections || []);
            setDetectionAvailable(true);
          }

          timerRef.current = setTimeout(processFrame, 300);

        } catch (err) {
          if (!runningRef.current || generation !== generationRef.current) return;
          if (err?.response?.status === 429) {
            setNotice('AI is busy. Retrying automatically...');
            timerRef.current = setTimeout(processFrame, 2000);
            return;
          }
          showError(err);
          stopCamera();
        }
      }
      processFrame();
    } catch (err) {
      showError(err);
      stopCamera();
    } finally {
      cameraPendingRef.current = false;
    }
  }

  async function capturePhoto() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: cameraId
          ? { deviceId: { exact: cameraId } }
          : true,
        audio: false
      });

      try {
        const video = document.createElement("video");

        video.srcObject = stream;
        video.muted = true;

        await video.play();

        const canvas = document.createElement("canvas");

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        canvas.getContext("2d").drawImage(video, 0, 0);

        const blob = await new Promise(resolve =>
          canvas.toBlob(resolve, "image/jpeg", 0.9)
        );

        if (!blob) throw new Error("Photo capture failed.");

        setFile(new File([blob], "capture.jpg", {
          type: "image/jpeg"
        }));

        setResult(null);
        setVisualConversation([]);

      } finally {
        stream.getTracks().forEach(t => t.stop());
      }

    } catch (err) {
      showError(err);
    }
  }

  async function startRecording() {
    setError("");

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true
      });

      audioStreamRef.current = stream;

      const recorder = new MediaRecorder(stream);
      recorderRef.current = recorder;

      const chunks = [];

      recorder.ondataavailable = event => {
        if (event.data.size) chunks.push(event.data);
      };

      recorder.onstop = () => {
        const type = recorder.mimeType || "audio/webm";
        const extension = type.includes("ogg") ? "ogg"
          : type.includes("mp4") ? "m4a" : "webm";

        const blob = new Blob(chunks, { type });

        setAudioFile(new File(
          [blob],
          `recording.${extension}`,
          { type }
        ));

        stream.getTracks().forEach(t => t.stop());
        audioStreamRef.current = null;

        setRecording(false);
      };

      recorder.start();
      setRecording(true);

    } catch (err) {
      audioStreamRef.current?.getTracks().forEach(t => t.stop());
      showError(err);
    }
  }

  function stopRecording() {
    if (recorderRef.current?.state === "recording") {
      recorderRef.current.stop();
    }
  }

  async function transcribeAudio() {
    if (!audioFile) {
      setError("Record or upload audio first.");
      return;
    }

    await runTask(async () => {
      const form = new FormData();

      form.append("file", audioFile);
      form.append("language", language);
      form.append("save", saveHistory);

      const { data } = await api.post(
        "/api/transcribe", form
      );

      setTranscription(data);

      if (page === "Visual AI") {
        setQuestion(data.text);
      } else {
        setCommand(data.text);
      }

      await refreshData();
    });
  }

  async function executeCommand(text = command) {
    if (!text.trim()) {
      setError("Enter a command first.");
      return;
    }

    await runTask(async () => {
      const { data } = await api.post(
        "/api/voice/command",
        {
          command: text,
          save: saveHistory,
          context: {
            detections,
            detection_available: detectionAvailable,
            ocr_text: ocrText,
            ocr_records: ocrRecords,
            gesture_snapshot: gestureSnapshot,
            gesture_history: gestureHistory,
            last_response: response?.response || ""
          }
        }
      );

      setResponse(data);

      setVoiceHistory(old => [
        ...old,
        {
          timestamp: new Date().toLocaleString(),
          command: text,
          intent: data.intent,
          response: data.response
        }
      ].slice(-500));

      let nextRate = rate;

      if (data.action === "change_rate") {
        nextRate = Math.max(
          100,
          Math.min(220, rate + Number(data.value || 0))
        );

        setRate(nextRate);
      }

      if (data.action === "stop_speech") {
        window.speechSynthesis.cancel();
      } else if (autoSpeak || data.action === "repeat") {
        await speak(data.response, nextRate);
      }

      if (data.action === "navigate") {
        const mapping = {
          "Home": "Dashboard",
          "Hand Gesture Recognition": "Hand Gestures",
          "Gesture Recognition": "Hand Gestures",
          "Voice History": "Voice Assistant"
        };

        const target = mapping[data.value] || data.value;

        if (pages.some(([name]) => name === target)) {
          stopCamera();
          pageRef.current = target;
          setPage(target);
          setFile(null);
          setResult(null);
        }
      }

      await refreshData();
    });
  }

  async function releaseModel() {
    await runTask(async () => {
      const { data } = await api.post("/api/visual/release");

      setNotice(data.message);

      const status = await api.get("/api/visual/status");
      setVisualStatus(status.data);
    });
  }

  async function saveGestures() {
    await runTask(async () => {
      await api.post("/api/gestures/save");
      setNotice("Gesture history saved.");
      await refreshData();
    });
  }

  async function clearGestures() {
    if (!window.confirm("Clear current gesture history?")) return;

    await runTask(async () => {
      await api.delete("/api/gestures/history");
      setGestureHistory([]);
      setNotice("Gesture history cleared.");
    });
  }

  async function deleteRecord(id) {
    if (!window.confirm("Delete this analysis?")) return;

    await runTask(async () => {
      await api.delete(`/api/history/${id}`);
      await refreshData();
    });
  }

  async function clearAllHistory() {
    if (!window.confirm("Permanently delete all saved analyses?")) return;

    await runTask(async () => {
      await api.delete("/api/history?confirm=true");
      await refreshData();
    });
  }

  const uploadBox = (
    <div className="upload-box">
      <Upload size={30} />

      <label>
        Select an image
        <input
          type="file"
          accept="image/jpeg,image/png,image/webp"
          onChange={selectFile}
          disabled={busy}
        />
      </label>

      <button
        className="secondary"
        disabled={busy}
        onClick={() => runTask(capturePhoto)}
      >
        <Camera size={16} /> Capture Photo
      </button>

      {preview && (
        <img className="preview" src={preview} alt="Selected image" />
      )}
    </div>
  );

  const saveOption = (
    <label className="check-label">
      <input
        type="checkbox"
        checked={saveHistory}
        onChange={e => setSaveHistory(e.target.checked)}
      />
      Save analysis to SQLite history
    </label>
  );

  const confidenceControl = (
    <label>
      Confidence: {Math.round(confidence * 100)}%
      <input
        type="range"
        min="0.1"
        max="0.95"
        step="0.05"
        value={confidence}
        disabled={cameraOn || busy}
        onChange={e => setConfidence(Number(e.target.value))}
      />
    </label>
  );

  const audioControls = (
    <div className="audio-controls">
      <label>
        Audio language
        <select value={language} onChange={e => setLanguage(e.target.value)}>
          <option value="auto">Automatic</option>
          <option value="en">English</option>
          <option value="hi">Hindi</option>
        </select>
      </label>

      <div className="actions">
        <button
          disabled={busy || recording}
          onClick={startRecording}
        >
          <Mic size={17} /> Record Audio
        </button>

        <button
          className="danger"
          disabled={!recording}
          onClick={stopRecording}
        >
          <Square size={17} /> Stop Recording
        </button>
      </div>

      {recording && <p className="recording">● Recording...</p>}

      <input
        type="file"
        accept="audio/*"
        disabled={recording || busy}
        onChange={e => setAudioFile(e.target.files?.[0] || null)}
      />

      {audioFile && <p>{audioFile.name}</p>}

      <button
        disabled={busy || recording || !audioFile}
        onClick={transcribeAudio}
      >
        Transcribe Audio
      </button>

      {transcription && (
        <>
          <p>{transcription.text}</p>
          <p className="muted">
            Language: {transcription.language} |
            Time: {transcription.processing_time}s
          </p>
          <button
            className="secondary"
            onClick={() => downloadFile(
              "transcription.txt", transcription.text
            )}
          >
            Download Transcript
          </button>
        </>
      )}
    </div>
  );

  return (
    <div className="app-shell">

      <aside className={`sidebar ${sidebar ? "" : "collapsed"}`}>

        <div className="brand">
          <div className="brand-icon">
            <ScanEye size={30} />
          </div>

          <div>
            <h2>OmniVision AI</h2>
            <small>Intelligence Platform</small>
          </div>
        </div>

        <div className="version">{demoMode ? "GUEST DEMO MODE" : "VERSION 5.0"}</div>

        <nav>
          {pages.filter(([name]) => !demoMode || !["History","Advanced Analytics","Gesture Analytics","Analytics","System Information"].includes(name)).map(([name, Icon]) => (
            <button
              key={name}
              className={`nav-button ${page === name ? "active" : ""}`}
              onClick={() => navigate(name)}
            >
              <Icon size={19} />
              <span>{name}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <ShieldCheck size={19} />
          <span>Local AI Processing</span>
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">
          <div className="topbar-left">
            <button
              className="icon-button"
              onClick={() => setSidebar(!sidebar)}
            >
              <Menu />
            </button>

            <div>
              <h1>{page}</h1>
              <p>OmniVision AI Command Center</p>
            </div>
          </div>

          <div className={`status ${online ? "online" : "offline"}`}>
            ● {online ? "Backend Online" : "Backend Offline"}
          </div>
        </header>

        {error && (
          <div className="error-box">
            {error}
            <button onClick={() => setError("")}>×</button>
          </div>
        )}

        {notice && (
          <div className="notice-box">
            {notice}
            <button onClick={() => setNotice("")}>×</button>
          </div>
        )}

        {busy && (
          <div className="loading">
            <RefreshCw size={20} className="spin" />
            AI processing... Please wait.
          </div>
        )}

        {page === "Dashboard" && (
          <>
            <div className="hero">
              <div>
                <div className="eyebrow">MULTIMODAL ARTIFICIAL INTELLIGENCE</div>
                <h1>See. Understand. Interact.</h1>
                <p>
                  Computer vision, hand gestures, speech recognition
                  and visual intelligence in one local AI platform.
                </p>

                <button onClick={() => navigate("Live Camera")}>
                  <Camera size={19} /> Launch AI Vision
                </button>
              </div>

              <ScanEye className="hero-eye" size={140} />
            </div>

            <div className="metrics-grid">
              <Metric label="Object Classes" value="80" Icon={ImageIcon} />
              <Metric label="Hand Gestures" value={supported.length || "21"} Icon={Hand} />
              <Metric label="Voice Commands" value="62" Icon={Mic} />
              <Metric label="AI Device" value={system.device} Icon={Cpu} />
              <Metric label="Saved Analyses" value={analytics.total || 0} Icon={History} />
              <Metric label="Average Time" value={`${analytics.average_time || 0}s`} />
            </div>

            <Panel title="AI Modules">
              <div className="module-grid">
                {pages.slice(1, 7).map(([name, Icon]) => (
                  <button
                    className="module-card"
                    key={name}
                    onClick={() => navigate(name)}
                  >
                    <Icon size={30} />
                    <h3>{name}</h3>
                    <span>Open Module →</span>
                  </button>
                ))}
              </div>
            </Panel>
          </>
        )}

        {(page === "Live Camera" || page === "Hand Gestures") && (
          <>
            <Panel title="Camera Controls">

              <label>
                Camera device
                <select
                  value={cameraId}
                  disabled={cameraOn}
                  onChange={e => setCameraId(e.target.value)}
                >
                  <option value="">Default Camera</option>

                  {cameras.map((camera, i) => (
                    <option
                      key={camera.deviceId || i}
                      value={camera.deviceId}
                    >
                      {camera.label || `Camera ${i + 1}`}
                    </option>
                  ))}
                </select>
              </label>

              <button className="secondary" onClick={listCameras}>
                <RefreshCw size={16} /> Refresh Cameras
              </button>

              {page === "Live Camera" && confidenceControl}

              {page === "Hand Gestures" && (
                <>
                  <label className="check-label">
                    <input
                      type="checkbox"
                      checked={swap}
                      disabled={cameraOn}
                      onChange={e => setSwap(e.target.checked)}
                    />
                    Correct reversed hand labels
                  </label>

                  <label className="check-label">
                    <input
                      type="checkbox"
                      checked={gestureVoice}
                      disabled={cameraOn}
                      onChange={e => setGestureVoice(e.target.checked)}
                    />
                    Enable gesture voice announcements
                  </label>
                </>
              )}

              <div className="actions">
                <button disabled={cameraOn || busy} onClick={startCamera}>
                  <Play size={17} /> Start Camera
                </button>

                <button className="danger" onClick={stopCamera}>
                  <Square size={17} /> Stop Camera
                </button>
              </div>
            </Panel>

            <div className="two-column">
              <Panel title="Camera Input">
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  playsInline
                  className="camera-video"
                />
              </Panel>

              <Panel title="AI Processed Output">
                {liveResult?.annotated_image ? (
                  <img
                    className="preview"
                    src={liveResult.annotated_image}
                    alt="AI processed frame"
                  />
                ) : (
                  <div className="placeholder">
                    <ScanEye size={60} />
                    <p>Waiting for camera frames</p>
                  </div>
                )}
              </Panel>
            </div>

            {page === "Live Camera" && (
              <Panel title="Detected Objects">
                <div className="metrics-grid">
                  <Metric label="Objects" value={liveResult?.total_objects || 0} />
                  <Metric label="Processing Time" value={`${liveResult?.processing_time || 0}s`} />
                </div>

                <DataTable rows={liveResult?.detections || []} />

                <div className="actions">
                  <button onClick={() => speak(
                    detections.length
                      ? detections.map(d => d.object).join(", ")
                      : "No objects detected."
                  )}>
                    <Volume2 size={17} /> Speak Objects
                  </button>

                  <button onClick={() => downloadCSV(
                    "live_detections.csv", detections
                  )}>
                    <Download size={17} /> Export CSV
                  </button>
                </div>
              </Panel>
            )}

            {page === "Hand Gestures" && (
              <>
                <div className="metrics-grid">
                  <Metric label="Hands" value={liveResult?.total_hands || 0} Icon={Hand} />
                  <Metric label="Fingers" value={liveResult?.total_fingers || 0} />
                  <Metric label="Engine FPS" value={liveResult?.fps || 0} />
                  <Metric label="Combined Gesture" value={liveResult?.combined || "None"} />
                </div>

                <Panel title="Recognized Gestures">
                  <DataTable rows={liveResult?.hands || []} />

                  <div className="actions">
                    <button onClick={() => speak(
                      liveResult?.combined ||
                      (liveResult?.hands || []).map(
                        h => `${h.hand} hand: ${h.gesture}`
                      ).join(", ") ||
                      "No gesture detected."
                    )}>
                      <Volume2 size={17} /> Speak Gesture
                    </button>

                    <button disabled={demoMode || cameraOn || busy} onClick={saveGestures}>
                      Save Gesture History
                    </button>
                  </div>
                </Panel>

                <Panel title="Recent Gesture Events">
                  <DataTable rows={gestureHistory.slice(-10).reverse()} />
                </Panel>

                <Panel title="Supported Gestures">
                  <div className="tag-grid">
                    {supported.map(name => (
                      <span className="tag" key={name}>{name}</span>
                    ))}
                  </div>
                </Panel>
              </>
            )}
          </>
        )}

        {page === "Image Detection" && (
          <>
            <div className="two-column">
              <Panel title="Upload Image">
                {uploadBox}
                {confidenceControl}
                {!demoMode && saveOption}

                <button
                  disabled={busy || !file}
                  onClick={() => analyzeImage("/api/detect")}
                >
                  <ScanEye size={18} /> Detect Objects
                </button>
              </Panel>

              <Panel title="Detection Result">
                {result?.annotated_image ? (
                  <img className="preview" src={result.annotated_image} alt="Detection result" />
                ) : (
                  <div className="placeholder">Upload and analyze an image.</div>
                )}
              </Panel>
            </div>

            {result && (
              <Panel title="Detection Statistics">
                <div className="metrics-grid">
                  <Metric label="Objects" value={result.total_objects} />
                  <Metric label="Device" value={result.device} />
                  <Metric label="Time" value={`${result.processing_time}s`} />
                </div>

                <DataTable rows={result.detections} />

                <FrequencyChart data={frequency(result.detections || [], "object")} />

                <div className="actions">
                  <button onClick={() => speak(
                    (result.detections || []).map(d => d.object).join(", ")
                    || "No objects detected."
                  )}>
                    <Volume2 size={17} /> Speak Objects
                  </button>

                  <button onClick={() => downloadCSV(
                    "detections.csv", result.detections
                  )}>
                    <Download size={17} /> Download CSV
                  </button>
                </div>
              </Panel>
            )}
          </>
        )}

        {page === "Document OCR" && (
          <>
            <div className="two-column">
              <Panel title="Document Input">
                {uploadBox}
                {confidenceControl}
                {!demoMode && saveOption}

                <button
                  disabled={busy || !file}
                  onClick={() => analyzeImage("/api/ocr")}
                >
                  <ScanText size={18} /> Extract Text
                </button>
              </Panel>

              <Panel title="OCR Output">
                {result?.annotated_image && (
                  <img className="preview" src={result.annotated_image} alt="OCR output" />
                )}

                <textarea
                  rows={10}
                  value={ocrText}
                  placeholder="Extracted text appears here..."
                  onChange={e => setOcrText(e.target.value)}
                />
              </Panel>
            </div>

            <div className="metrics-grid">
              <Metric label="Words" value={ocrText.trim() ? ocrText.trim().split(/\s+/).length : 0} />
              <Metric label="Characters" value={ocrText.length} />
              <Metric label="Lines" value={ocrText ? ocrText.split("\n").length : 0} />
            </div>

            <Panel title="Document Tools">
              <div className="actions">
                <button onClick={() => speak(ocrText)}>
                  <Volume2 size={17} /> Read Document Aloud
                </button>

                <button onClick={() => downloadFile("document.txt", ocrText)}>
                  <Download size={17} /> Download TXT
                </button>

                <button onClick={() => downloadCSV("ocr_records.csv", ocrRecords)}>
                  Download CSV
                </button>
              </div>

              <DataTable rows={ocrRecords} />
            </Panel>
          </>
        )}

        {page === "Voice Assistant" && (
          <>
            <div className="metrics-grid">
              <Metric label="Voice Commands" value="62" Icon={Mic} />
              <Metric label="Command Groups" value={Object.keys(commands).length} />
              <Metric label="Session Commands" value={voiceHistory.length} />
            </div>

            <div className="two-column">
              <Panel title="Microphone and Audio">
                {audioControls}
              </Panel>

              <Panel title="AI Voice Command">
                <textarea
                  rows={5}
                  value={command}
                  placeholder="Example: What can you see?"
                  onChange={e => setCommand(e.target.value)}
                />

                {!demoMode && saveOption}

                <button disabled={busy} onClick={() => executeCommand()}>
                  <Play size={17} /> Execute Command
                </button>

                {response && (
                  <div className="answer">
                    <small>{response.intent}</small>
                    <p>{response.response}</p>

                    <button onClick={() => speak(response.response)}>
                      <Volume2 size={17} /> Speak Again
                    </button>
                  </div>
                )}
              </Panel>
            </div>

            <Panel title="Command Library">
              {Object.entries(commands).map(([group, items]) => (
                <details key={group}>
                  <summary>{group}</summary>

                  <div className="tag-grid">
                    {items.map(item => (
                      <button
                        className="secondary"
                        key={item}
                        onClick={() => setCommand(item)}
                      >
                        {item}
                      </button>
                    ))}
                  </div>
                </details>
              ))}
            </Panel>

            <Panel title="Voice Command History">
              <div className="actions">
                <button onClick={() => downloadCSV("voice_history.csv", voiceHistory)}>
                  Download CSV
                </button>

                <button
                  className="danger"
                  onClick={() => setVoiceHistory([])}
                >
                  Clear Session History
                </button>
              </div>

              <DataTable rows={voiceHistory.slice().reverse()} />
            </Panel>
          </>
        )}

        {page === "Visual AI" && (
          <>
            <div className="metrics-grid">
              <Metric label="Visual Model" value="SmolVLM 500M" Icon={Brain} />
              <Metric label="Model Status" value={visualStatus.loaded ? "Loaded" : "Ready"} />
              <Metric label="Device" value={visualStatus.active_device || device} />
            </div>

            <div className="two-column">
              <Panel title="Visual Input">
                {uploadBox}

                <label>
                  Processing device
                  <select value={device} onChange={e => setDevice(e.target.value)}>
                    <option>Auto</option>
                    <option>CPU</option>
                  </select>
                </label>

                <label>
                  Answer length
                  <select
                    value={maxTokens}
                    onChange={e => setMaxTokens(Number(e.target.value))}
                  >
                    <option value={64}>Short</option>
                    <option value={128}>Medium</option>
                    <option value={256}>Detailed</option>
                  </select>
                </label>

                {!demoMode && saveOption}
              </Panel>

              <Panel title="Ask Visual AI">
                <textarea
                  rows={5}
                  value={question}
                  placeholder="What is happening in this image?"
                  onChange={e => setQuestion(e.target.value)}
                />

                <div className="tag-grid">
                  {Object.entries(prompts).map(([name, text]) => (
                    <button
                      className="secondary"
                      key={name}
                      onClick={() => setQuestion(text)}
                    >
                      {name}
                    </button>
                  ))}
                </div>

                <div className="actions">
                  <button
                    disabled={busy || !file}
                    onClick={() => analyzeImage("/api/visual/analyze")}
                  >
                    <Brain size={17} /> Analyze Image
                  </button>

                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={releaseModel}
                  >
                    Release Model Memory
                  </button>
                </div>

                {result?.answer && (
                  <div className="answer">
                    <p>{result.answer}</p>

                    <small>
                      {result.device} | {result.processing_time}s
                    </small>

                    <div className="actions">
                      <button onClick={() => speak(result.answer)}>
                        Speak Answer
                      </button>

                      <button onClick={() => downloadFile(
                        "visual_report.txt",
                        `Question: ${result.question}\n\nAnswer: ${result.answer}`
                      )}>
                        Download TXT
                      </button>
                    </div>
                  </div>
                )}
              </Panel>
            </div>

            <Panel title="Ask a Question Using Voice">
              {audioControls}
            </Panel>

            <Panel title="Visual Question History">
              <DataTable rows={visualConversation} />

              <button className="secondary" onClick={() => setVisualConversation([])}>
                Clear Conversation
              </button>

              <p className="muted">
                Each visual question is analyzed independently.
                AI answers may be inaccurate.
              </p>
            </Panel>
          </>
        )}

        {page === "Gesture Analytics" && (
          <>
            <div className="metrics-grid">
              <Metric label="Total Events" value={gestureHistory.length} />
              <Metric label="Unique Gestures" value={frequency(gestureHistory, "gesture").length} />
              <Metric label="Supported Gestures" value={supported.length} />
            </div>

            <Panel title="Gesture Frequency">
              <FrequencyChart data={frequency(gestureHistory, "gesture")} />
            </Panel>

            <Panel title="Gesture History">
              <div className="actions">
                <button onClick={() => downloadCSV("gesture_history.csv", gestureHistory)}>
                  Download CSV
                </button>

                <button onClick={saveGestures} disabled={busy}>
                  Save to Database
                </button>

                <button className="danger" onClick={clearGestures} disabled={busy}>
                  Clear History
                </button>
              </div>

              <DataTable rows={gestureHistory.slice().reverse()} />
            </Panel>
          </>
        )}

        {page === "Analytics" && (
          <>
            <div className="metrics-grid">
              <Metric label="Saved Analyses" value={analytics.total || 0} />
              <Metric label="Average Time" value={`${analytics.average_time || 0}s`} />
              <Metric label="Active Modules" value={analytics.modules?.length || 0} />
            </div>

            <div className="two-column">
              <Panel title="Analysis by Module">
                <FrequencyChart data={
                  (analytics.modules || []).map(m => ({
                    name: m.module,
                    count: m.count
                  }))
                } />
              </Panel>

              <Panel title="Processing Devices">
                <ResponsiveContainer width="100%" height={280}>
                  <PieChart>
                    <Pie
                      data={analytics.devices || []}
                      dataKey="count"
                      nameKey="device"
                      outerRadius={90}
                      label
                    >
                      {(analytics.devices || []).map((_, i) => (
                        <Cell key={i} fill={COLORS[i % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Panel>
            </div>

            <Panel title="Analysis Timeline">
              <ResponsiveContainer width="100%" height={280}>
                <LineChart data={analytics.timeline || []}>
                  <CartesianGrid stroke="#263449" strokeDasharray="3 3" />
                  <XAxis dataKey="date" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" allowDecimals={false} />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey="count"
                    stroke="#22d3ee"
                    strokeWidth={3}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Panel>
          </>
        )}
        
        {page === "Advanced Analytics" && (
  <AdvancedAnalytics />
)}

        {page === "History" && (
          <Panel title="Permanent Analysis History">
            <div className="actions">
              <a className="button" href={`${BASE}/api/reports/csv`}>
                <Download size={17} /> Export CSV
              </a>

              <a className="button" href={`${BASE}/api/reports/json`}>
                Export JSON
              </a>

              <button className="secondary" onClick={refreshData}>
                Refresh
              </button>

              <button className="danger" disabled={busy} onClick={clearAllHistory}>
                Clear All History
              </button>
            </div>

            {!history.length && <p>No saved analyses yet.</p>}

            {history.map(record => (
              <div className="history-card" key={record.id}>
                <h3>{record.module}</h3>

                <p className="muted">
                  {record.created_at} | {record.device} |
                  {record.processing_time}s
                </p>

                {record.question && <p>{record.question}</p>}

                <details>
                  <summary>View Analysis Result</summary>
                  <pre>{JSON.stringify(record.result, null, 2)}</pre>
                </details>

                <div className="actions">
                  <a className="button" href={`${BASE}/api/reports/txt/${record.id}`}>
                    Download TXT
                  </a>

                  <button
                    className="danger"
                    disabled={busy}
                    onClick={() => deleteRecord(record.id)}
                  >
                    <Trash2 size={17} /> Delete
                  </button>
                </div>
              </div>
            ))}
          </Panel>
        )}

        {page === "System Information" && (
          <>
            <div className="metrics-grid">
              <Metric label="CPU Usage" value={`${system.cpu_usage || 0}%`} Icon={Cpu} />
              <Metric label="RAM Usage" value={`${system.ram_usage || 0}%`} />
              <Metric label="GPU Memory Usage" value={`${system.gpu_usage || 0}%`} />
              <Metric label="CUDA" value={system.cuda_available ? "Available" : "Unavailable"} />
            </div>

            <Panel title="Hardware Information">
              {[
                ["CPU Usage", system.cpu_usage],
                ["RAM Usage", system.ram_usage],
                ["GPU Memory Usage", system.gpu_usage]
              ].map(([label, value]) => (
                <div className="usage-item" key={label}>
                  <div>{label}: {value || 0}%</div>

                  <div className="progress-track">
                    <div style={{ width: `${value || 0}%` }} />
                  </div>
                </div>
              ))}

              <DataTable rows={
                Object.entries(system).map(([property, value]) => ({
                  property: property.replaceAll("_", " "),
                  value
                }))
              } />
            </Panel>
          </>
        )}

        {page === "Settings" && (
          <>
            <Panel title="Voice Settings">
              <label>
                Speech rate: {rate}
                <input
                  type="range"
                  min="80"
                  max="250"
                  value={rate}
                  onChange={e => setRate(Number(e.target.value))}
                />
              </label>

              <label>
                Volume: {Math.round(volume * 100)}%
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={volume}
                  onChange={e => setVolume(Number(e.target.value))}
                />
              </label>

              <label className="check-label">
                <input
                  type="checkbox"
                  checked={autoSpeak}
                  onChange={e => setAutoSpeak(e.target.checked)}
                />
                Automatically speak AI responses
              </label>

              <div className="actions">
                <button onClick={() => speak(
                  "Assalamu Alaikum. OmniVision AI is ready."
                )}>
                  Test Speaker
                </button>

                <button
                  className="danger"
                  onClick={() => runTask(async () => {
                    window.speechSynthesis.cancel();
                    setNotice("Pending speech cleared.");
                  })}
                >
                  Clear Pending Speech
                </button>
              </div>
            </Panel>

            <Panel title="Privacy and Memory">
              {!demoMode && saveOption}

              <p className="muted">
                History is optional. Raw camera images and audio
                are not stored in the analysis database.
                Saved text and results may contain personal information.
              </p>

              <button disabled={busy} onClick={releaseModel}>
                Release Visual AI Memory
              </button>
            </Panel>
          </>
        )}

        <footer>
          OmniVision AI v5.0 · Local Multimodal Intelligence
        </footer>

      </main>
    </div>
  );
}
