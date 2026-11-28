
import { useEffect, useState } from "react";
import axios from "axios";

import {
  Activity, Cpu, Zap, Timer,
  Download, RefreshCw, Database
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell
} from "recharts";

const BASE = "http://127.0.0.1:8000";

const COLORS = [
  "#818cf8",
  "#22d3ee",
  "#34d399",
  "#f59e0b",
  "#f472b6"
];

function Metric({ title, value, Icon }) {
  return (
    <div className="metric">
      <Icon size={23} />
      <span>{title}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ChartPanel({
  title,
  data = [],
  nameKey = "name",
  valueKey = "count"
}) {
  return (
    <section className="panel">
      <h2>{title}</h2>

      {!data.length ? (
        <p className="muted">
          No saved data available.
        </p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid
              stroke="#263449"
              strokeDasharray="3 3"
            />

            <XAxis
              dataKey={nameKey}
              stroke="#94a3b8"
              tick={{ fontSize: 10 }}
            />

            <YAxis stroke="#94a3b8" />

            <Tooltip
              contentStyle={{
                background: "#172033",
                border: "1px solid #334155",
                color: "#fff"
              }}
            />

            <Bar
              dataKey={valueKey}
              fill="#818cf8"
              radius={[6, 6, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      )}
    </section>
  );
}

export default function AdvancedAnalytics() {

  const [data, setData] = useState({});
  const [system, setSystem] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function refresh() {
    try {
      const [analytics, performance] =
        await Promise.all([
          axios.get(`${BASE}/api/advanced/analytics`),
          axios.get(`${BASE}/api/advanced/performance`)
        ]);

      setData(analytics.data);
      setSystem(performance.data);
      setError("");

    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {

    refresh();

    const interval = setInterval(refresh, 10000);

    return () => clearInterval(interval);

  }, []);

  async function optimize() {

    if (!window.confirm(
      "Stop all AI analysis and camera sessions before continuing. Release visual model memory?"
    )) return;

    setBusy(true);
    setError("");
    setMessage("");

    try {

      const { data } = await axios.post(
        `${BASE}/api/advanced/optimize`
      );

      setMessage(
        `Memory cleanup completed. GPU free memory change: ${data.gpu_memory_recovered_gb} GB`
      );

      await refresh();

    } catch (err) {

      setError(err.message);

    } finally {

      setBusy(false);

    }
  }

  const summary = data.summary || {};

  return (
    <>
      <section className="hero">
        <div>
          <div className="eyebrow">
            OMNIVISION AI PERFORMANCE LAB
          </div>

          <h1>Advanced Intelligence Analytics</h1>

          <p>
            Monitor AI performance, hardware usage
            and saved analysis statistics.
          </p>
        </div>

        <Activity size={90} className="hero-eye" />
      </section>

      {error && (
        <div className="error-box">{error}</div>
      )}

      {message && (
        <div className="notice-box">{message}</div>
      )}

      <div className="metrics-grid">

        <Metric
          title="Total Analyses"
          value={summary.total ?? "—"}
          Icon={Database}
        />

        <Metric
          title="Average Time"
          value={`${summary.average_time ?? "—"}s`}
          Icon={Timer}
        />

        <Metric
          title="Fastest Analysis"
          value={`${summary.fastest_time ?? "—"}s`}
          Icon={Zap}
        />

        <Metric
          title="Slowest Analysis"
          value={`${summary.slowest_time ?? "—"}s`}
          Icon={Activity}
        />

      </div>

      <section className="panel">

        <h2>Live Hardware Monitoring</h2>

        <p>{system.gpu_name}</p>

        {[
          ["CPU Usage", system.cpu_usage],
          ["RAM Usage", system.ram_usage],
          ["GPU Memory Usage", system.gpu_usage]
        ].map(([name, value]) => (

          <div className="usage-item" key={name}>

            <p>{name}: {value ?? "—"}%</p>

            <div className="progress-track">
              <div
                style={{
                  width: `${Math.min(
                    100, Math.max(0, value || 0)
                  )}%`
                }}
              />
            </div>

          </div>

        ))}

        <div className="metrics-grid">

          <Metric
            title="Total GPU Memory"
            value={`${system.gpu_total_gb ?? "—"} GB`}
            Icon={Cpu}
          />

          <Metric
            title="Free GPU Memory"
            value={`${system.gpu_free_gb ?? "—"} GB`}
            Icon={Cpu}
          />

          <Metric
            title="Total RAM"
            value={`${system.ram_total_gb ?? "—"} GB`}
            Icon={Database}
          />

        </div>

        <div className="actions">

          <button onClick={refresh}>
            <RefreshCw size={17} />
            Refresh Statistics
          </button>

          <button
            disabled={busy}
            onClick={optimize}
          >
            <Zap size={17} />
            Optimize Memory
          </button>

          <a
            className="button"
            href={`${BASE}/api/advanced/report`}
          >
            <Download size={17} />
            Download Report
          </a>

        </div>

      </section>

      <div className="two-column">

        <ChartPanel
          title="Analysis by Module"
          data={data.modules}
          nameKey="module"
        />

        <ChartPanel
          title="Average Processing Time (seconds)"
          data={data.modules}
          nameKey="module"
          valueKey="average_time"
        />

        <ChartPanel
          title="Most Detected Objects"
          data={data.objects}
        />

        <ChartPanel
          title="Gesture Frequency"
          data={data.gestures}
        />

      </div>

      <div className="two-column">

        <section className="panel">

          <h2>Processing Device Distribution</h2>

          <ResponsiveContainer width="100%" height={300}>

            <PieChart>

              <Pie
                data={data.devices || []}
                dataKey="count"
                nameKey="device"
                outerRadius={100}
                label
              >

                {(data.devices || []).map((_, i) => (

                  <Cell
                    key={i}
                    fill={COLORS[i % COLORS.length]}
                  />

                ))}

              </Pie>

              <Tooltip />

            </PieChart>

          </ResponsiveContainer>

        </section>

        <section className="panel">

          <h2>Daily Analysis Activity</h2>

          <ResponsiveContainer width="100%" height={300}>

            <LineChart data={data.timeline || []}>

              <CartesianGrid
                stroke="#263449"
                strokeDasharray="3 3"
              />

              <XAxis
                dataKey="date"
                stroke="#94a3b8"
              />

              <YAxis
                stroke="#94a3b8"
                allowDecimals={false}
              />

              <Tooltip />

              <Line
                type="monotone"
                dataKey="count"
                stroke="#22d3ee"
                strokeWidth={3}
              />

            </LineChart>

          </ResponsiveContainer>

        </section>

      </div>

      <p className="muted">
        Statistics are calculated from saved analyses.
        Hardware information refreshes every 10 seconds.
        GPU memory usage is not GPU compute utilization.
      </p>

    </>
  );
}
