"use client";
/** 접이식 고급 옵션(점진적 공개). 실행·배치·앱 설치 패널과 시나리오 편집기가 공유합니다: 초보자는 요약만 보고, 숙련자는 펼쳐서 조정합니다. */
import type { ReactNode, Ref } from "react";

export interface AdvancedOptionsProps {
  title: string;
  /** 현재 설정 1줄 요약 조각. ` · `로 이어 붙여 표시합니다. */
  summary: readonly string[];
  /** 기본값에서 바뀐 설정이 있으면 접힌 상태에서도 요약을 강조합니다. */
  customized?: boolean;
  /** 처음부터 펼쳐 둡니다. 이후 접기/펼치기는 사용자가 결정합니다. */
  defaultOpen?: boolean;
  /** 부모가 특정 상황(예: 검증 오류)에서 직접 펼쳐야 할 때 사용합니다. */
  detailsRef?: Ref<HTMLDetailsElement>;
  children: ReactNode;
}

export function AdvancedOptions({ title, summary, customized = false, defaultOpen = false, detailsRef, children }: AdvancedOptionsProps) {
  return (
    <details className="live-advanced-options" ref={detailsRef} open={defaultOpen || undefined}>
      <summary>
        <strong>{title}</strong>
        {summary.length > 0 && (
          <span className={customized ? "live-advanced-summary is-customized" : "live-advanced-summary"}>
            {` · ${summary.join(" · ")}`}
          </span>
        )}
      </summary>
      <div className="live-advanced-body">{children}</div>
    </details>
  );
}
