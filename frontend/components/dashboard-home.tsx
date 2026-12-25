"use client";
/** 홈: 처음 온 사용자가 바로 시작할 한 가지와, 필요할 때만 펼치는 문자열·스크린샷 검수 준비 순서를 보여 줍니다. */
import { Activity, ChevronRight, ListChecks, ScanSearch, type LucideIcon } from "lucide-react";
import type { View } from "../lib/navigation";
import { AdvancedOptions } from "./live/advanced-options";

const FLOW = ["기기 연결", "녹화", "실행", "결과"] as const;

const SHORTCUTS: ReadonlyArray<{ view: View; title: string; text: string; icon: LucideIcon }> = [
  { view: "scenarios", title: "시나리오 관리", text: "저장한 시나리오를 고치고 바로 실행해요.", icon: ListChecks },
  { view: "screenshots", title: "스크린샷 검수", text: "올린 화면의 번역과 글자를 확인해요.", icon: ScanSearch },
  { view: "diagnostics", title: "환경 진단", text: "기기 연결이 안 될 때 먼저 확인해요.", icon: Activity },
];

const REVIEW_SETUP: ReadonlyArray<{ view: View; title: string; text: string }> = [
  { view: "projects", title: "프로젝트 만들기", text: "검수할 게임을 등록해요." },
  { view: "builds", title: "기준 정보 등록", text: "빌드·언어·카테고리·상황을 정해요." },
  { view: "strings", title: "문자열 등록", text: "화면에 나와야 할 번역을 넣어요." },
  { view: "upload", title: "스크린샷 올리기", text: "이미지를 올리면 글자를 자동으로 비교해요." },
];

export function DashboardHome({ hrefFor, projectCount }: { hrefFor: (view: View) => string; projectCount?: number }) {
  return (
    <div className="home">
      <a className="home-hero" href={hrefFor("live")}>
        <span className="home-hero-copy">
          <strong>게임 화면 자동 QA 시작하기</strong>
          <span>기기를 연결하고 화면을 한 번 눌러 보면, 다음부터는 달라진 곳을 자동으로 찾아요.</span>
          <span className="home-flow">{FLOW.map((name, index) => <span key={name}><b>{index + 1}</b>{name}</span>)}</span>
        </span>
        <span className="home-hero-go">시작하기<ChevronRight size={18} aria-hidden /></span>
      </a>
      <div className="dashboard-grid">
        {SHORTCUTS.map(({ view, title, text, icon: Icon }) => (
          <a key={view} href={hrefFor(view)}><Icon size={22} aria-hidden /><h2>{title}</h2><p>{text}</p></a>
        ))}
      </div>
      <AdvancedOptions title="스크린샷 검수 준비 순서" summary={["처음 한 번만", ...(projectCount === undefined ? [] : [`등록된 프로젝트 ${projectCount}개`])]}>
        <ol className="home-setup">
          {REVIEW_SETUP.map((item, index) => (
            <li key={item.view}><a href={hrefFor(item.view)}><b>{index + 1}</b><span><strong>{item.title}</strong><small>{item.text}</small></span></a></li>
          ))}
        </ol>
      </AdvancedOptions>
    </div>
  );
}
