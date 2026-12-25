import type { Project } from "../lib/types";

/** Scope badge shared by Live QA and Scenarios: active project workspace vs. legacy shared root. */
export function ProjectScopeBadge({ project }: { project?: Project | null }) {
  return project
    ? <p className="scope-badge scope-badge-project" data-testid="project-scope-badge">{`프로젝트 공간 · ${project.name} (${project.slug})`}</p>
    : <p className="scope-badge scope-badge-legacy" data-testid="project-scope-badge" title="프로젝트를 선택하지 않아 공용 저장소를 사용합니다.">공용 공간</p>;
}
