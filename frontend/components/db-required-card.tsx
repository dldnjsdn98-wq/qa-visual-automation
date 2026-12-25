"use client";
/** DB 전용 메뉴를 로컬 독립 모드(No-DB)에서 열었을 때 오류 대신 보여 주는 안내 카드. */
import { Database } from "lucide-react";

export function DbRequiredCard({ checking, onOpenLive, onOpenDiagnostics, onRetry }: { checking: boolean; onOpenLive: () => void; onOpenDiagnostics: () => void; onRetry: () => void }) {
  return <div className="db-required-card" role="status">
    <span className="db-required-icon"><Database size={26} aria-hidden="true" /></span>
    <h2>이 메뉴는 PostgreSQL DB 연결이 필요해요</h2>
    <p>지금은 Docker/DB 없이 바로 실행하는 로컬 독립 모드입니다. 실기기 라이브 QA·시나리오·녹화는 DB 없이도 바로 쓸 수 있고, 다국어 문자열·스크린샷 검수를 쓰려면 로컬 PostgreSQL을 켠 뒤 다시 확인해 주세요.</p>
    <div className="db-required-actions">
      <button type="button" className="primary" onClick={onOpenLive}>라이브 QA로 이동</button>
      <button type="button" onClick={onOpenDiagnostics}>환경 진단 보기</button>
      <button type="button" onClick={onRetry} disabled={checking} aria-busy={checking || undefined}>DB 연결 다시 확인</button>
    </div>
  </div>;
}
