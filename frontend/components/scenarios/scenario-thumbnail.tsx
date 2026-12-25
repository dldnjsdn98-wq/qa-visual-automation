"use client";
/** 시나리오 템플릿 이미지 미리보기. 파일이 없거나 불러오지 못하면 깨진 아이콘 대신 아무것도 표시하지 않습니다. */
import { useState } from "react";
import { api } from "../../lib/api";

export interface ScenarioThumbnailProps { path: string | null; slug: string; alt: string; large?: boolean }

function templateUrl(path: string, slug: string): string | null {
  try { return api.scenarioTemplateUrl(path, slug); } catch { return null; }
}

export function ScenarioThumbnail({ path, slug, alt, large = false }: ScenarioThumbnailProps) {
  const [failedSrc, setFailedSrc] = useState<string | null>(null);
  const src = path ? templateUrl(path, slug) : null;
  if (!src || src === failedSrc) return null;
  return <img className={large ? "toss-thumb is-large" : "toss-thumb"} src={src} alt={alt} loading="lazy" draggable={false} onError={() => setFailedSrc(src)} />;
}
