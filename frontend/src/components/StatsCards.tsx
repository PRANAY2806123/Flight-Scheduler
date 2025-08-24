import { useEffect, useState } from "react";
import { getSummary, getBestSlots } from "../api";
import { Summary } from "../types";

export default function StatsCards({airport}:{airport:"BOM"|"DEL"}) {
  const [arr,setArr] = useState<Summary | null>(null);
  const [dep,setDep] = useState<Summary | null>(null);
  const [bestArr,setBestArr] = useState<number[]>([]);
  const [bestDep,setBestDep] = useState<number[]>([]);

  useEffect(()=>{
    getSummary(airport,"arrival").then(setArr);
    getSummary(airport,"departure").then(setDep);
    getBestSlots(airport,"arrival").then(r=>setBestArr(r.hours||[]));
    getBestSlots(airport,"departure").then(r=>setBestDep(r.hours||[]));
  },[airport]);

  const Card = ({title,children}:{title:string; children:any}) => (
    <div className="card"><div className="h2 mb-2">{title}</div><div className="text-sm">{children}</div></div>
  );

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      <Card title={`${airport} Departures`}>
        <div>Total flights: {dep?.total_flights ?? 0}</div>
        <div>Avg delay: {dep?.avg_delay_min?.toFixed(1) ?? "—"} min</div>
        <div>On-time: {dep?.on_time_pct ?? 0}%</div>
        <div>Best hour(s): {bestDep.length?bestDep.join(", "):"—"}</div>
      </Card>
      <Card title={`${airport} Arrivals`}>
        <div>Total flights: {arr?.total_flights ?? 0}</div>
        <div>Avg delay: {arr?.avg_delay_min?.toFixed(1) ?? "—"} min</div>
        <div>On-time: {arr?.on_time_pct ?? 0}%</div>
        <div>Best hour(s): {bestArr.length?bestArr.join(", "):"—"}</div>
      </Card>
      <Card title="Worst Hour (Dep)">
        {dep?.worst_hour != null ? `${dep?.worst_hour}:00` : "—"}
      </Card>
      <Card title="Worst Hour (Arr)">
        {arr?.worst_hour != null ? `${arr?.worst_hour}:00` : "—"}
      </Card>
    </div>
  );
}
