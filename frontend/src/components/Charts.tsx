import { useEffect, useState } from "react";
import { HourPoint } from "../types";
import { getHourly } from "../api";
import {
  LineChart, Line, CartesianGrid, XAxis, YAxis, Tooltip, 
  BarChart, Bar, Legend
} from "recharts";

function HAxis() {
  return <XAxis dataKey="hour" tickFormatter={(h: string) => `${h}:00`} />;
}

export function HourlyCountChart({ airport, kind }: { airport: string; kind: "arrival" | "departure" }) {
  const [data, setData] = useState<HourPoint[]>([]);

  useEffect(() => {
    getHourly(airport, kind).then((res) => {
      // Normalize data so TS always sees `avg_delay_min`
      const mapped: HourPoint[] = res.map((d: any) => ({
        hour: d.hour,
        count: d.count,
        avg_delay_min: d.avg_delay_min ?? d.delay ?? 0,
      }));
      setData(mapped);
    });
  }, [airport, kind]);

  return (
    <div className="card">
      <div className="h2 mb-2">
        {airport} {kind} — Hourly Volume
      </div>
      <BarChart width={600} height={260} data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <HAxis />
        <YAxis />
        <Tooltip />
        <Legend />
        <Bar dataKey="count" name="Flights" fill="#6366f1" />
      </BarChart>
    </div>
  );
}

export function HourlyDelayChart({ airport, kind }: { airport: string; kind: "arrival" | "departure" }) {
  const [data, setData] = useState<HourPoint[]>([]);

  useEffect(() => {
    getHourly(airport, kind).then((res) => {
      const mapped: HourPoint[] = res.map((d: any) => ({
        hour: d.hour,
        count: d.count,
        avg_delay_min: d.avg_delay_min ?? d.delay ?? 0,
      }));
      setData(mapped);
    });
  }, [airport, kind]);

  return (
    <div className="card">
      <div className="h2 mb-2">
        {airport} {kind} — Avg Delay (min)
      </div>
      <LineChart width={600} height={260} data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <HAxis />
        <YAxis />
        <Tooltip />
        <Line
          type="monotone"
          dataKey="avg_delay_min"
          name="Avg Delay (min)"
          stroke="#f43f5e"
        />
      </LineChart>
    </div>
  );
}
