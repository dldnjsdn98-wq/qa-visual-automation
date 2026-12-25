"use client";
/** 시나리오 스텝 스토리보드: 끌어서(또는 ↑/↓로) 순서를 바꾸고 카드에서 바로 편집·복제·삭제합니다. 변경은 모두 부모에 위임합니다. */
import { useEffect, useId, useRef } from "react";
import {
  DndContext, KeyboardSensor, PointerSensor, closestCenter, useSensor, useSensors,
  type Announcements, type DragEndEvent, type UniqueIdentifier,
} from "@dnd-kit/core";
import { SortableContext, sortableKeyboardCoordinates, useSortable, verticalListSortingStrategy } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import { ArrowDown, ArrowUp, ChevronRight, Copy, Eye, GripVertical, Plus, Sparkles, Trash2 } from "lucide-react";
import { actionChipLabel } from "./scenario-action-kinds";
import type { ScenarioDocumentModel, ScenarioStateModel, ScenarioStepModel } from "./scenario-document";
import type { ScenarioStepSummary } from "./scenario-helpers";
import { ScenarioThumbnail } from "./scenario-thumbnail";

export interface ScenarioStoryboardProps {
  model: ScenarioDocumentModel;
  steps: readonly ScenarioStepSummary[];
  slug: string;
  onEdit: (index: number) => void;
  onAdd: () => void;
  onMove: (from: number, to: number) => void;
  onDuplicate: (index: number) => void;
  onRemove: (index: number) => void;
}

const sortableId = (index: number) => `step-${index}`;
const indexOfId = (id: UniqueIdentifier) => Number(String(id).slice("step-".length));
const positionOf = (id: UniqueIdentifier) => `${indexOfId(id) + 1}번`;

const ANNOUNCEMENTS: Announcements = {
  onDragStart: ({ active }) => `${positionOf(active.id)} 스텝을 집었습니다.`,
  onDragOver: ({ active, over }) => (over ? `${positionOf(active.id)} 스텝이 ${positionOf(over.id)} 자리 위에 있습니다.` : undefined),
  onDragEnd: ({ active, over }) => (over ? `${positionOf(active.id)} 스텝을 ${positionOf(over.id)} 자리로 옮겼습니다.` : "순서 변경을 취소했습니다."),
  onDragCancel: () => "순서 변경을 취소했습니다.",
};
const INSTRUCTIONS = { draggable: "스페이스바로 스텝을 집고 위아래 화살표로 옮긴 뒤 스페이스바로 놓습니다. Escape를 누르면 취소합니다." };

/** The button image when the step looks for one, otherwise the first image of the screen it should open. */
export function stepThumbnail(step: ScenarioStepModel, states: readonly ScenarioStateModel[]): { path: string; alt: string } | null {
  if (step.tapTargetTemplatePath) return { path: step.tapTargetTemplatePath, alt: `${step.name || "스텝"}에서 누를 버튼` };
  for (const name of step.expectedAfterStates) {
    const path = states.find(state => state.name === name)?.templatePath;
    if (path) return { path, alt: `${name} 화면 이미지` };
  }
  return null;
}

interface StepCardProps extends Pick<ScenarioStoryboardProps, "slug" | "onEdit" | "onMove" | "onDuplicate" | "onRemove"> {
  index: number;
  total: number;
  step: ScenarioStepModel;
  summary: ScenarioStepSummary;
  states: readonly ScenarioStateModel[];
}

function StepCard({ index, total, step, summary, states, slug, onEdit, onMove, onDuplicate, onRemove }: StepCardProps) {
  const { attributes, listeners, setNodeRef, setActivatorNodeRef, transform, transition, isDragging } = useSortable({ id: sortableId(index) });
  const label = `${index + 1}번 스텝`;
  const thumbnail = stepThumbnail(step, states);
  return (
    <li ref={setNodeRef} className={isDragging ? "toss-step-card is-dragging" : "toss-step-card"} style={{ transform: CSS.Translate.toString(transform), transition }}>
      <button type="button" ref={setActivatorNodeRef} className="toss-drag-handle" {...attributes} {...listeners} aria-label={`${label} 끌어서 순서 바꾸기`}>
        <GripVertical size={18} aria-hidden />
      </button>
      <span className="toss-step-num" aria-hidden>{index + 1}</span>
      {/* 마우스 편의용 넓은 클릭 영역입니다. 키보드·스크린리더는 아래 "편집" 버튼을 사용합니다. */}
      <div className="toss-step-main" onClick={() => onEdit(index)}>
        <ScenarioThumbnail path={thumbnail?.path ?? null} slug={slug} alt={thumbnail?.alt ?? ""} />
        <div className="toss-step-text">
          <div className="toss-step-title">
            <span className="sr-only">Step {summary.index}</span>
            <strong>{step.name || "이름 없는 스텝"}</strong>
            <span className="toss-chip is-action">{actionChipLabel(step.action)}</span>
          </div>
          <div className="toss-chip-row">
            {step.hasTapTarget && <span className="toss-chip is-success"><Sparkles size={13} aria-hidden />이미지 찾아 누르기</span>}
            {step.watchRegions.length > 0 && <span className="toss-chip"><Eye size={13} aria-hidden />감시 영역 {step.watchRegions.length}곳</span>}
            <span className="toss-chip">{step.timeoutS === null ? <>대기 시간 <span>기본값</span></> : <>최대 <span>{step.timeoutS}초</span> 대기</>}</span>
          </div>
          <dl className="toss-step-facts">
            {step.expectedBeforeStates.length > 0 && <div><dt>시작 화면</dt><dd>{step.expectedBeforeStates.join(", ")}</dd></div>}
            <div><dt>다음 화면</dt><dd>{step.expectedAfterStates.join(", ") || "지정 안 됨"}</dd></div>
          </dl>
          <p className="toss-step-tech">
            <span>{summary.actionSummary}</span>
            {step.hasTapTarget && <span title="저장된 이미지와 같은 버튼을 화면에서 찾아 누릅니다.">시각 타깃 자동 탐색</span>}
            {step.watchRegions.length > 0 && <span>감시 ROI {step.watchRegions.length}개</span>}
          </p>
        </div>
      </div>
      <div className="toss-step-actions" role="group" aria-label={`${label} 작업`}>
        <button type="button" className="toss-icon-btn" data-move={`up-${index}`} aria-label={`${label} 위로 이동`} title="위로 이동" disabled={index === 0} onClick={() => onMove(index, index - 1)}><ArrowUp size={16} aria-hidden /></button>
        <button type="button" className="toss-icon-btn" data-move={`down-${index}`} aria-label={`${label} 아래로 이동`} title="아래로 이동" disabled={index === total - 1} onClick={() => onMove(index, index + 1)}><ArrowDown size={16} aria-hidden /></button>
        <button type="button" className="toss-icon-btn" aria-label={`${label} 복제`} title="복제" onClick={() => onDuplicate(index)}><Copy size={16} aria-hidden /></button>
        <button type="button" className="toss-icon-btn is-danger" aria-label={`${label} 삭제`} title="삭제" onClick={() => onRemove(index)}><Trash2 size={16} aria-hidden /></button>
        <button type="button" className="toss-edit-btn" aria-label={`${label} 편집`} onClick={() => onEdit(index)}>편집<ChevronRight size={15} aria-hidden /></button>
      </div>
    </li>
  );
}

export function ScenarioStoryboard({ model, steps, slug, onEdit, onAdd, onMove, onDuplicate, onRemove }: ScenarioStoryboardProps) {
  const dndId = useId();
  const listRef = useRef<HTMLOListElement>(null);
  const focusAfterMove = useRef<{ index: number; direction: "up" | "down" } | null>(null);
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );

  // Cards are keyed by position, so after an arrow move the focus has to follow the moved step.
  useEffect(() => {
    const target = focusAfterMove.current;
    if (!target) return;
    focusAfterMove.current = null;
    const find = (direction: string) => listRef.current?.querySelector<HTMLButtonElement>(`[data-move="${direction}-${target.index}"]:not(:disabled)`);
    (find(target.direction) ?? find(target.direction === "up" ? "down" : "up"))?.focus();
  }, [steps]);

  function moveWithArrow(from: number, to: number) {
    focusAfterMove.current = { index: to, direction: to < from ? "up" : "down" };
    onMove(from, to);
  }
  function handleDragEnd({ active, over }: DragEndEvent) {
    if (over && active.id !== over.id) onMove(indexOfId(active.id), indexOfId(over.id));
  }

  return (
    <div className="toss-storyboard">
      {steps.length === 0
        ? <p className="toss-empty">라이브 QA에서 화면을 클릭해 녹화하거나, 아래 버튼으로 첫 스텝을 추가하세요.</p>
        : (
          <DndContext id={dndId} sensors={sensors} collisionDetection={closestCenter} onDragEnd={handleDragEnd} accessibility={{ announcements: ANNOUNCEMENTS, screenReaderInstructions: INSTRUCTIONS }}>
            <SortableContext items={steps.map((_step, index) => sortableId(index))} strategy={verticalListSortingStrategy}>
              <ol className="toss-step-list" aria-label="스텝 흐름" ref={listRef}>
                {steps.map((summary, index) => (
                  <StepCard
                    key={sortableId(index)}
                    index={index}
                    total={steps.length}
                    step={model.steps[index]}
                    summary={summary}
                    states={model.states}
                    slug={slug}
                    onEdit={onEdit}
                    onMove={moveWithArrow}
                    onDuplicate={onDuplicate}
                    onRemove={onRemove}
                  />
                ))}
              </ol>
            </SortableContext>
          </DndContext>
        )}
      <button type="button" className="toss-add-step" onClick={onAdd}><Plus size={18} aria-hidden />새 스텝 추가하기</button>
    </div>
  );
}
