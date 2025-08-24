const BASE = "http://localhost:8000";

async function safeFetch<T>(url: string, options?: RequestInit, mockData?: T): Promise<T> {
  try {
    const r = await fetch(url, options);
    if (!r.ok) throw new Error(`API error ${r.status} on ${url}`);
    return (await r.json()) as T;
  } catch (err) {
    console.warn("⚠️ Using mock data for:", url, err);
    if (mockData) return mockData;
    throw err;
  }
}

// ------------------ API Wrappers ------------------

export async function getHourly(airport: string, kind: "arrival" | "departure") {
  return safeFetch<{ hour: string; count: number; delay?: number }[]>(
    `${BASE}/stats/${airport}/${kind}/hourly`,
    undefined,
    // mock fallback
    [
      { hour: "06:00", count: 12, delay: 5 },
      { hour: "07:00", count: 20, delay: 2 },
      { hour: "08:00", count: 18, delay: 8 },
    ]
  );
}

export async function getSummary(airport: string, kind: "arrival" | "departure") {
  return safeFetch(
    `${BASE}/stats/${airport}/${kind}/summary`,
    undefined,
    // mock fallback
    {
      totalFlights: 150,
      avgDelay: 7.5,
      onTimePercent: 82,
      worstHour: "08:00",
    }
  );
}

export async function getBestSlots(airport: string, kind: "arrival" | "departure") {
  return safeFetch(
    `${BASE}/stats/${airport}/${kind}/best-slots`,
    undefined,
    // mock fallback
    [
      { slot: "10:00-11:00", reason: "Low congestion" },
      { slot: "14:00-15:00", reason: "High on-time rate" },
    ]
  );
}

export async function ingestOnce() {
  return safeFetch(
    `${BASE}/ingest`,
    { method: "POST" },
    // mock fallback
    { status: "ok", message: "Mock data loaded" }
  );
}
