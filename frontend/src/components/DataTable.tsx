import { useEffect, useState } from "react";
import { HourPoint } from "../types";
import { getHourly } from "../api";

export default function DataTable({airport, kind}:{airport:"BOM"|"DEL"; kind:"arrival"|"departure"}) {
  const [rows,setRows] = useState<HourPoint[]>([]);
  useEffect(()=>{ getHourly(airport,kind).then(setRows); },[airport,kind]);
  return (
    <div className="card">
      <div className="h2 mb-2">{airport} {kind} — Hourly Stats</div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead><tr className="text-left">
            <th className="p-2">Hour</th><th className="p-2">Flights</th><th className="p-2">Avg Delay (min)</th>
          </tr></thead>
          <tbody>
            {rows.map(r=>(
              <tr key={r.hour} className="border-t">
                <td className="p-2">{r.hour}:00</td>
                <td className="p-2">{r.count}</td>
                <td className="p-2">{r.avg_delay_min==null ? "—" : r.avg_delay_min.toFixed(1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
