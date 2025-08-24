import { HourlyCountChart, HourlyDelayChart } from "./Charts";
import StatsCards from "./StatsCards";
import DataTable from "./DataTable";
import { useEffect } from "react";
import { ingestOnce } from "../api";

export default function Dashboard() {
  // auto-ingest once (idempotent for SQLite demo)
  useEffect(()=>{ ingestOnce().catch(()=>{}); },[]);
  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      <div className="h1">Airport Scheduling Insights (BOM & DEL)</div>
      <StatsCards airport="BOM" />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <HourlyCountChart airport="BOM" kind="departure" />
        <HourlyDelayChart airport="BOM" kind="departure" />
        <HourlyCountChart airport="BOM" kind="arrival" />
        <HourlyDelayChart airport="BOM" kind="arrival" />
      </div>
      <DataTable airport="BOM" kind="departure" />
      <DataTable airport="BOM" kind="arrival" />

      <div className="h1 mt-12">Delhi (DEL)</div>
      <StatsCards airport="DEL" />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <HourlyCountChart airport="DEL" kind="departure" />
        <HourlyDelayChart airport="DEL" kind="departure" />
        <HourlyCountChart airport="DEL" kind="arrival" />
        <HourlyDelayChart airport="DEL" kind="arrival" />
      </div>
      <DataTable airport="DEL" kind="departure" />
      <DataTable airport="DEL" kind="arrival" />
    </div>
  );
}
