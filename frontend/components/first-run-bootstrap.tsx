"use client";
import { useState } from "react";
import { api } from "../lib/api";
import type { Project } from "../lib/types";
import { ErrorBox } from "./common";

export interface FirstRunBootstrapCardProps {
  onCreated: (project: Project, summaryMessage: string) => void;
}

/**
 * UI-UX-08: 0-project first-run 1-click bootstrap card.
 * Creates a ready-to-use sample project, default Build/Locale/Category/Situation,
 * and default landscape_game project profile so new users can start QA immediately.
 */
export function FirstRunBootstrapCard({ onCreated }: FirstRunBootstrapCardProps) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);

  async function bootstrapSample() {
    if (busy) return;
    setBusy(true);
    setError(null);
    let createdProject: Project | null = null;
    try {
      createdProject = await api.create("projects", "", {
        slug: "sample-game",
        name: "Sample Game",
        description: "1-클릭 빠른 시작으로 생성된 샘플 프로젝트",
      });
      const warnings: string[] = [];
      try {
        await api.create("builds", createdProject.id, { label: "1.0.0", description: "초기 샘플 빌드" });
      } catch {
        warnings.push("Build");
      }
      try {
        await api.create("locales", createdProject.id, { code: "ko-KR", name: "한국어" });
      } catch {
        warnings.push("Locale");
      }
      try {
        const category = await api.create("categories", createdProject.id, { slug: "lobby", name: "로비" });
        await api.create("situations", createdProject.id, {
          category_id: category.id,
          slug: "main",
          name: "메인 화면",
          description: "기본 로비 화면",
        });
      } catch {
        warnings.push("Category/Situation");
      }
      try {
        await api.saveProjectProfile(createdProject.id, {
          preset: "landscape_game",
          platform: "both",
          default_ocr_language: "ko",
          reference_width: 1920,
          reference_height: 1080,
          expected_orientation: "landscape",
          visual_threshold: 0.98,
        });
      } catch {
        warnings.push("Profile");
      }
      const suffix = warnings.length > 0 ? ` (일부 기본 항목 생략: ${warnings.join(", ")})` : "";
      onCreated(
        createdProject,
        `샘플 프로젝트 '${createdProject.name}'와 기본 카탈로그(Build 1.0.0 · ko-KR · 로비/메인)를 생성했습니다.${suffix}`,
      );
    } catch (issue) {
      setError(issue);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="first-run-card" aria-labelledby="first-run-title">
      <div>
        <h2 id="first-run-title">처음이신가요? 1-클릭으로 샘플 프로젝트를 준비하세요</h2>
        <p className="muted">
          프로젝트(<code>sample-game</code>), 기본 Build(<code>1.0.0</code>), Locale(<code>ko-KR</code>),
          Category/Situation(<code>로비/메인</code>), 가로 게임 프로필을 한 번에 생성하고 바로 선택합니다.
        </p>
      </div>
      <div className="first-run-actions">
        <button type="button" className="primary" disabled={busy} onClick={() => void bootstrapSample()}>
          {busy ? "샘플 프로젝트 생성 중…" : "샘플 프로젝트 1-클릭 생성"}
        </button>
      </div>
      <ErrorBox error={error} />
    </section>
  );
}
