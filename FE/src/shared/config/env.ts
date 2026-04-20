/**
 * 서버 전용 백엔드 URL (Route Handler 프록시). 클라이언트 번들에 넣지 않습니다.
 */
export function getServerApiBaseUrl(): string | undefined {
  const url = process.env.API_BASE_URL?.trim();
  return url && url.length > 0 ? url.replace(/\/$/, "") : undefined;
}
