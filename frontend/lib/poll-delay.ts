// A missing or blank header is not an explicit zero-second server delay.
export function pollDelay(retryAfter: string | null, fallback: number): number {
  if (retryAfter === null || retryAfter.trim() === "") return fallback;
  const seconds = Number(retryAfter);
  return Number.isFinite(seconds) && seconds >= 0 ? seconds * 1000 : fallback;
}
