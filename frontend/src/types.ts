export interface HourPoint {
  hour: string;
  count: number;
  avg_delay_min?: number; // make optional so no type error
}
