/**
 * 라우트 진입만. 화면 조립은 `src/views/*`.
 * (BTSS-FE의 `src/pages` + routes.tsx 수동 연결과 같은 역할 — Next는 `src/pages`를 Pages Router 전용이라 여기선 `views` 사용.)
 */
import { HomePage } from "@/views/home-page";

export default function HomeRoutePage() {
  return <HomePage />;
}
