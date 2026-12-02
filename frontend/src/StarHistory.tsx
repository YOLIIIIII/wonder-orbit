import { useEffect, useState } from "react";
import { api } from "./api";

interface Entry {
  kind: string;
  created_at?: string;
  run_id?: string;
  quest_id?: string;
  question?: string;
  summary?: string;
  title?: string;
  feedback?: string;
  status: string;
}
export function StarHistory({
  starId,
  onRun,
  onQuest,
  onResume,
}: {
  starId: string;
  onRun: (id: string) => void;
  onQuest: (id: string) => void;
  onResume: (question: string) => void;
}) {
  const [entries, setEntries] = useState<Entry[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    setEntries([]);
    setError("");
    api<Entry[]>(`/stars/${encodeURIComponent(starId)}/history`)
      .then((rows) => {
        if (active) setEntries(rows);
      })
      .catch(() => {
        if (active) setError("暂时读不到探索记录。");
      });
    return () => {
      active = false;
    };
  }, [starId]);
  return (
    <section aria-label="这颗星星的探索记录">
      <h3>曾经在这里停留</h3>
      <p className="field-hint">旧 AI 回答只是讨论线索，不是新的科学依据。</p>
      {error && <p>{error}</p>}
      {!entries.length && !error && <p>还没有关联的探索记录。</p>}
      {entries.map((entry, i) => (
        <details key={entry.run_id || entry.quest_id || i}>
          <summary>
            {entry.kind === "ai_discussion"
              ? "此前讨论"
              : entry.kind === "knowledge_discovery"
                ? "知识发现"
                : entry.kind === "user_feedback"
                  ? "你的体验反馈"
                  : "已接受的体验"}{" "}
            · {(entry.title || "探索记录").slice(0, 48)}
          </summary>
          {entry.created_at && (
            <time dateTime={entry.created_at}>
              {new Date(
                /Z|[+]\d\d:\d\d$/.test(entry.created_at)
                  ? entry.created_at
                  : entry.created_at + "Z",
              ).toLocaleString("zh-CN")}
            </time>
          )}
          <p>{entry.feedback || entry.summary}</p>
          {entry.run_id && (
            <button
              type="button"
              className="secondary"
              onClick={() => onRun(entry.run_id!)}
            >
              查看原探索
            </button>
          )}
          {entry.quest_id && (
            <button
              type="button"
              className="secondary"
              onClick={() => onQuest(entry.quest_id!)}
            >
              查看体验
            </button>
          )}
          <button
            type="button"
            className="secondary"
            onClick={() => onResume(entry.question || entry.title || "")}
          >
            重新拾起
          </button>
        </details>
      ))}
    </section>
  );
}
