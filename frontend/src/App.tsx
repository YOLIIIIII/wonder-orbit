import { useCallback, useEffect, useRef, useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Check,
  Compass,
  Heart,
  CircleHelp,
  Home,
  Network,
  Plus,
  RefreshCw,
  Settings2,
  Sparkles,
  Star as StarIcon,
  X,
  Activity,
} from "lucide-react";
import { api, ApiError } from "./api";
import { StarHistory } from "./StarHistory";
import {
  Empty,
  ListInput,
  OrbitArt,
  ProposalEditor,
  ProposalFacts,
  StarCard,
  StarDetails,
  StarEditor,
  energyNames,
  numeric,
  split,
  statusNames,
} from "./components";
import type {
  AgentRequest,
  ExplorationDirection,
  Energy,
  PreferenceData,
  Proposal,
  Quest,
  Relation,
  Run,
  Star,
  StarInput,
  Stats,
} from "./types";

const autonomousStopNames: Record<string, string> = {
  completed: "探索完成",
  context_budget_exhausted:
    "本次上下文超过长度保护，已停止；请缩短材料或问题后重试。",
  search_budget_exhausted: "本次搜索额度不足，已停止检索。",
  insufficient_sources: "检索资料不足以支持可靠回答，可以换个问法或补充材料。",
  clarification_required: "需要你补充一点信息",
  model_request_limit: "已达到本次决策上限，没有继续执行工具或生成最终建议",
  tool_execution_limit: "已达到本次工具执行上限",
  model_failure: "模型请求失败，本次已停止",
  model_timeout: "模型请求超时，本次已停止",
  invalid_tool_call: "模型工具调用不符合协议，本次已停止",
  invalid_arguments: "工具参数未通过校验，本次已停止",
  unknown_tool: "模型请求了未授权工具，已拒绝",
  repeated_call: "检测到重复工具请求，已停止循环",
  tool_error: "工具执行失败，本次已停止",
  session_budget_exhausted: "本次剩余额度不足，已停止真实请求。",
  web_search_unavailable:
    "联网搜索不可用或已停止，本次未伪造资料。可稍后重试或使用材料探索。",
  invalid_external_evidence: "外部引用未通过实际来源校验，本次未保留知识解释。",
  invalid_evidence: "最终依据未通过校验，没有保留建议",
};
const directionOptions = [
  { value: "", title: "交给星屿", text: "让星屿根据好奇与条件决定。" },
  {
    value: "knowledge",
    title: "想了解一点知识",
    text: "弄清一个问题，找到可核实的学习线索。",
  },
  {
    value: "hands_on",
    title: "想动手试试看",
    text: "做一个符合当前条件的小尝试。",
  },
  {
    value: "creative",
    title: "想发挥一点创意",
    text: "通过构思、设计或表达继续探索。",
  },
] as const;

type Page =
  | "home"
  | "collect"
  | "archive"
  | "relations"
  | "explore"
  | "quests"
  | "runs"
  | "preferences";
const pages = [
  { id: "home", name: "我的星屿", icon: Home },
  { id: "collect", name: "收集星星", icon: Plus },
  { id: "archive", name: "星星档案", icon: BookOpen },
  { id: "relations", name: "兴趣轨道", icon: Network },
  { id: "explore", name: "微型探索", icon: Compass },
  { id: "quests", name: "体验手记", icon: Heart },
  { id: "runs", name: "Agent 足迹", icon: Activity },
  { id: "preferences", name: "我的偏好", icon: Settings2 },
] as const;
const blankStar: StarInput = {
  title: "",
  original_text: "",
  description: "",
  category: "未分类",
  tags: [],
  interest_reason: null,
  source_type: "manual",
  source_reference: null,
  estimated_minutes: null,
  estimated_budget: null,
  energy_level: null,
  status: "collected",
};
const draftFieldNames: Record<string, string> = {
  title: "标题",
  original_text: "原始文字",
  description: "整理后的描述",
  category: "兴趣类别",
  tags: "标签",
  interest_reason: "兴趣原因",
  source_type: "内容来源",
  source_reference: "参考链接",
  estimated_minutes: "预计时间",
  estimated_budget: "预计预算",
  energy_level: "所需精力",
  status: "收藏状态",
};
const initialPreferences: PreferenceData = {
  explicit: {
    categories: [],
    min_minutes: 1,
    max_minutes: 30,
    max_budget: null,
    energy_level: null,
    constraints: [],
  },
  candidates: [],
};
const hasId = (id: unknown): id is string =>
  typeof id === "string" && id.trim().length > 0;
function hasPendingResult(run: Run) {
  if (run.status !== "awaiting_decision") return false;
  if (run.request_type === "collect")
    return !!run.state.draft && !run.decisions.star;
  return (
    ["explore", "autonomous"].includes(run.request_type) &&
    !!run.state.proposals?.some((_, i) => !run.decisions[String(i)])
  );
}
export function clarificationQuestions(run: Run) {
  const question =
    run.state.autonomous?.stop_reason === "clarification_required"
      ? run.state.autonomous.question
      : undefined;
  return [
    ...new Set([
      ...(run.state.questions || []),
      ...(question ? [question] : []),
    ]),
  ];
}
function hasClarification(run: Run) {
  return !run.state.learning_card && !!clarificationQuestions(run).length;
}
function canRetry(run: Run) {
  return (
    run.status === "failed" &&
    ["collect", "explore"].includes(run.request_type) &&
    !Object.keys(run.decisions).length &&
    run.state.request?.request_type === run.request_type
  );
}

export default function App() {
  const [page, updatePage] = useState<Page>("home");
  const navigation = useRef(0);
  const activePage = useRef<Page>("home");
  const operationActive = useRef(false);
  const displayedRunIds = useRef<Record<string, string | null>>({});
  const [focusTarget, setFocusTarget] = useState<{
    page: Page;
    id: string;
  } | null>(null);
  function setPage(next: Page) {
    setHomeHelpOpen(false);
    navigation.current += 1;
    activePage.current = next;
    setFocusTarget(null);
    updatePage(next);
  }
  const [stars, setStars] = useState<Star[]>([]);
  const [quests, setQuests] = useState<Quest[]>([]);
  const [runs, setRuns] = useState<Run[]>([]);
  const [relations, setRelations] = useState<Relation[]>([]);
  const [stats, setStats] = useState<Stats>({
    stars: 0,
    quests: 0,
    completed: 0,
    categories: [],
  });
  const [preferences, setPreferences] = useState(initialPreferences);
  const [mock, setMock] = useState<boolean | null>(null);
  const [guideOpen, setGuideOpen] = useState(false);
  const [continuation, setContinuation] = useState<Run | null>(null);
  const [continuationQuestion, setContinuationQuestion] = useState("");
  function startContinuation(run: Run) {
    setError("");
    setContinuation(run);
    setContinuationQuestion(run.state.learning_card?.follow_up_question || "");
  }
  const [homeHelpOpen, setHomeHelpOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [errorRunId, setErrorRunId] = useState<string | null>(null);
  const [notice, setNotice] = useState("");
  const [text, setText] = useState("");
  const [source, setSource] = useState<"manual" | "paste" | "link">("paste");
  const [reference, setReference] = useState("");
  const [manual, setManual] = useState(false);
  const [draftRun, updateDraftRun] = useState<Run | null>(null);
  const [savedStarId, setSavedStarId] = useState<string | null>(null);
  const [exploreRun, updateExploreRun] = useState<Run | null>(null);
  const [selectedRun, updateSelectedRun] = useState<Run | null>(null);
  const [visibleStars, setVisibleStars] = useState(3);
  const [autonomousRun, setAutonomousRun] = useState<Run | null>(null);
  const [historicalEvidence, setHistoricalEvidence] = useState(false);
  const [personalBudgetEnabled, setPersonalBudgetEnabled] = useState(false);
  const [personalMode, setPersonalMode] = useState(false);
  const [unifiedLive, setUnifiedLive] = useState(false);
  const [requestLimit, setRequestLimit] = useState(3);
  const [webAvailable, setWebAvailable] = useState(false);
  const [autonomousMode, setAutonomousMode] = useState("mock");
  const [liveBudget, setLiveBudget] = useState<{
    runs: number;
    requests: number;
    max_runs: number;
    max_requests: number;
    development_batch?: { requests: number; remaining: number; limit: number };
  } | null>(null);
  const autonomousKey = useRef<string | null>(null);
  const [autonomousGoal, setAutonomousGoal] = useState(
    "今天只有十分钟，不想花钱，帮我找点有意思的东西。",
  );
  const [autonomousMinutes, setAutonomousMinutes] = useState("10");
  const [autonomousBudget, setAutonomousBudget] = useState("0");
  function setDraftRun(run: Run | null) {
    displayedRunIds.current.collect = run?.run_id || null;
    updateDraftRun(run);
  }
  function setExploreRun(run: Run | null) {
    displayedRunIds.current.explore = run?.run_id || null;
    updateExploreRun(run);
  }
  function setSelectedRun(run: Run | null) {
    displayedRunIds.current.selected = run?.run_id || null;
    updateSelectedRun(run);
  }
  const [selectedStar, updateSelectedStar] = useState<Star | null>(null);
  const [starEditing, setStarEditing] = useState(false);
  const starViewVersion = useRef(0);
  const starContent = useRef<HTMLDivElement>(null);
  const wasEditingStar = useRef(false);
  const starOpener = useRef<HTMLElement | null>(null);
  function setSelectedStar(star: Star | null, opener?: HTMLElement) {
    if (star && selectedStar?.id !== star.id)
      starOpener.current = opener || (document.activeElement as HTMLElement);
    starViewVersion.current += 1;
    setStarEditing(false);
    updateSelectedStar(star);
  }
  const [minutes, setMinutes] = useState("");
  const [budget, setBudget] = useState("");
  const [material, setMaterial] = useState("");
  const [materialLabel, setMaterialLabel] = useState("");
  const [materialUrl, setMaterialUrl] = useState("");
  const [explorationMode, setExplorationMode] = useState<
    "star" | "inspiration" | "free"
  >("star");
  const [selectedStarId, setSelectedStarId] = useState("");
  const [direction, setDirection] = useState<ExplorationDirection | "">("");
  const [energy, setEnergy] = useState<Energy | "">("");
  const [replenishing, setReplenishing] = useState<Run | null>(null);
  const exploreQuestion = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (page === "explore" && replenishing) exploreQuestion.current?.focus();
  }, [page, replenishing]);
  function startReplenishing(run: Run) {
    const request = run.state.request;
    setText(request.text);
    setSelectedStarId(request.selected_star_id || "");
    setExplorationMode(
      request.exploration_mode || (request.selected_star_id ? "star" : "free"),
    );
    setMaterial(request.learning_source?.text || "");
    setMaterialLabel(request.learning_source?.label || "");
    setMaterialUrl(request.learning_source?.url || "");
    setMinutes(
      request.available_minutes == null
        ? ""
        : String(request.available_minutes),
    );
    setBudget(request.budget == null ? "" : String(request.budget));
    setEnergy(request.energy_level || "");
    setDirection("knowledge");
    setExploreRun(null);
    setError("");
    setNotice("");
    setReplenishing(run);
    setPage("explore");
  }
  const [exploreQuery, setExploreQuery] = useState("");
  const [exploreMatches, setExploreMatches] = useState<string[] | null>(null);
  function beginExploration(
    id = "",
    question = "",
    mode: "star" | "free" | "inspiration" = "star",
  ) {
    setSelectedStarId(id);
    setExploreQuery("");
    setExploreMatches(null);
    setExplorationMode(mode);
    setText(question);
    setMaterial("");
    setMaterialLabel("");
    setMaterialUrl("");
    setDirection("");
    setExploreRun(null);
    setReplenishing(null);
    setError("");
    setNotice("");
    setSelectedStar(null);
    setPage("explore");
  }
  const [query, setQuery] = useState("");
  const [searchIds, setSearchIds] = useState<string[] | null>(null);
  const [category, setCategory] = useState("");
  const [starStatus, setStarStatus] = useState("");
  const [editingProposal, setEditingProposal] = useState<{
    proposal: Proposal;
    run?: Run;
    index?: number;
    quest?: Quest;
  } | null>(null);
  const [feedbackQuest, setFeedbackQuest] = useState<Quest | null>(null);
  const [feedback, setFeedback] = useState("");
  const [liked, setLiked] = useState("");
  const [disliked, setDisliked] = useState("");
  const [outcome, setOutcome] = useState<"completed" | "skipped">("completed");

  const refresh = useCallback(async () => {
    const [s, q, r, links, counts, pref, health] = await Promise.all([
      api<Star[]>("/stars"),
      api<Quest[]>("/quests"),
      api<Run[]>("/agent/runs"),
      api<Relation[]>("/relations"),
      api<Stats>("/stats"),
      api<PreferenceData>("/preferences"),
      api<{
        personal_mode?: boolean;
        personal_budget_enabled?: boolean;
        mock_mode: boolean;
        unified_live?: boolean;
        request_limit?: number;
        web_search_available?: boolean;
        historical_evidence?: boolean;
        autonomous_mode?: string;
        live_budget?: {
          runs: number;
          requests: number;
          max_runs: number;
          max_requests: number;
          development_batch?: {
            requests: number;
            remaining: number;
            limit: number;
          };
        } | null;
      }>("/health"),
    ]);
    // 列表最多 50 项；较旧但仍在查看的运行也要读取真实服务器状态。
    const missingIds = [
      ...new Set(Object.values(displayedRunIds.current)),
    ].filter((id): id is string => !!id && !r.some((run) => run.run_id === id));
    const currentRuns = [
      ...r,
      ...(await Promise.all(
        missingIds.map((id) =>
          api<Run>("/agent/runs/" + encodeURIComponent(id)),
        ),
      )),
    ];
    setStars(s);
    setQuests(q);
    setRuns(r);
    updateDraftRun((previous) =>
      previous
        ? currentRuns.find((run) => run.run_id === previous.run_id) || null
        : null,
    );
    updateExploreRun((previous) =>
      previous
        ? currentRuns.find((run) => run.run_id === previous.run_id) || null
        : null,
    );
    updateSelectedRun((previous) =>
      previous
        ? currentRuns.find((run) => run.run_id === previous.run_id) || null
        : null,
    );
    setRelations(links);
    setStats(counts);
    setPreferences(pref);
    setPersonalMode(health.personal_mode || false);
    setPersonalBudgetEnabled(health.personal_budget_enabled || false);
    setMock(health.mock_mode);
    setAutonomousMode(health.autonomous_mode || "mock");
    setUnifiedLive(health.unified_live || false);
    setRequestLimit(health.request_limit || 3);
    setWebAvailable(health.web_search_available || false);
    setHistoricalEvidence(health.historical_evidence || false);
    setLiveBudget(health.live_budget || null);
  }, []);
  useEffect(() => {
    refresh().catch((e) => setError(e.message));
  }, [refresh]);
  useEffect(() => {
    if (wasEditingStar.current !== starEditing) {
      starContent.current
        ?.querySelector<HTMLElement>(
          starEditing ? "input" : "[data-star-title]",
        )
        ?.focus();
    }
    wasEditingStar.current = starEditing;
  }, [starEditing]);
  useEffect(() => {
    if (!focusTarget || focusTarget.page !== page || busy) return;
    const target = document.getElementById(focusTarget.id);
    setFocusTarget(null);
    if (
      !target ||
      guideOpen ||
      selectedStar ||
      editingProposal ||
      feedbackQuest
    )
      return;
    target.focus({ preventScroll: true });
    target.scrollIntoView({
      behavior: window.matchMedia?.("(prefers-reduced-motion: reduce)").matches
        ? "auto"
        : "smooth",
      block: "start",
    });
  }, [
    focusTarget,
    page,
    busy,
    guideOpen,
    selectedStar,
    editingProposal,
    feedbackQuest,
  ]);
  async function act(operation: () => Promise<void>) {
    if (operationActive.current) return;
    operationActive.current = true;
    setBusy(true);
    setError("");
    setErrorRunId(null);
    setNotice("");
    try {
      await operation();
      await refresh();
    } catch (e) {
      setError(e instanceof Error ? e.message : "请求失败");
      if (e instanceof ApiError && hasId(e.runId)) setErrorRunId(e.runId);
    } finally {
      operationActive.current = false;
      setBusy(false);
    }
  }
  function openRun(run: Run) {
    viewRun(run.run_id);
  }
  function viewRun(id: string) {
    const version = navigation.current;
    act(async () => {
      const current = await api<Run>("/agent/runs/" + encodeURIComponent(id));
      if (version !== navigation.current) return;
      setSelectedRun(current);
      setPage("runs");
    });
  }
  function presentRun(run: Run, navigate: boolean) {
    const destination = run.request_type === "collect" ? "collect" : "explore";
    if (destination === "collect") {
      setDraftRun(run);
      setSavedStarId(null);
      setManual(false);
    } else setExploreRun(run);
    if (navigate) setPage(destination);
    if (
      activePage.current === destination &&
      (hasPendingResult(run) ||
        hasClarification(run) ||
        !!run.state.learning_card)
    )
      setFocusTarget({
        page: destination,
        id: destination + "-result-" + run.run_id,
      });
  }
  function restoreRun(run: Run) {
    const version = navigation.current;
    act(async () => {
      const current = await api<Run>(
        "/agent/runs/" + encodeURIComponent(run.run_id),
      );
      if (version !== navigation.current) return;
      setSelectedRun(current);
      if (!hasPendingResult(current) && !hasClarification(current))
        throw new Error("这次运行已无待确认结果，请查看最新运行状态。");
      presentRun(current, true);
    });
  }
  function retryRun(run: Run) {
    const version = navigation.current;
    act(async () => {
      const current = await api<Run>(
        "/agent/runs/" + encodeURIComponent(run.run_id),
      );
      if (version !== navigation.current) return;
      setSelectedRun(current);
      if (!canRetry(current))
        throw new Error("运行状态已变化，当前不能重试生成。请刷新后查看。");
      const retried = await api<Run>(
        "/agent/runs/" + encodeURIComponent(current.run_id) + "/retry",
        "POST",
      );
      if (!hasId(retried.run_id) || retried.run_id === current.run_id)
        throw new Error("未取得新的生成运行，请刷新足迹核对结果。");
      if (version !== navigation.current) return;
      setSelectedRun(retried);
      if (hasPendingResult(retried) || hasClarification(retried))
        presentRun(retried, true);
    });
  }
  function viewStar(id: string, navigate = true) {
    const version = navigation.current;
    const opener = document.activeElement as HTMLElement;
    act(async () => {
      const star = await api<Star>("/stars/" + encodeURIComponent(id));
      if (version !== navigation.current) return;
      if (star.id !== id) throw new Error("暂未找到这颗星星，请刷新后重试。");
      if (navigate) {
        setQuery("");
        setSearchIds(null);
        setCategory("");
        setStarStatus("");
        setPage("archive");
      }
      setSelectedStar(star, opener);
    });
  }
  function viewQuest(id: string) {
    const version = navigation.current;
    act(async () => {
      // 后端现有只读列表已包含完整 Quest；不新增单项路由。
      const current = await api<Quest[]>("/quests");
      if (version !== navigation.current) return;
      if (!current.some((quest) => quest.id === id))
        throw new Error(
          "暂未找到这次体验，请刷新后再次点击查看。不会重新接受候选。",
        );
      setQuests(current);
      setPage("quests");
      setFocusTarget({ page: "quests", id: "quest-" + id });
    });
  }
  async function generate(request: AgentRequest) {
    const version = navigation.current;
    setFocusTarget(null);
    if (request.request_type === "collect") {
      setDraftRun(null);
      setSavedStarId(null);
    } else setExploreRun(null);
    const run = await api<Run>(
      "/agent/runs",
      "POST",
      request,
      crypto.randomUUID(),
    );
    if (version === navigation.current) presentRun(run, false);
  }
  async function decision(
    run: Run,
    index: number,
    approved: boolean,
    edited?: Proposal | StarInput,
  ) {
    const isStar = run.request_type === "collect";
    await api("/agent/runs/" + run.run_id + "/decision", "POST", {
      approved,
      index,
      ...(edited
        ? isStar
          ? { edited_star: edited }
          : { edited_proposal: edited }
        : {}),
    });
    const updated = await api<Run>("/agent/runs/" + run.run_id);
    if (isStar) {
      setDraftRun(updated);
      if (
        approved &&
        updated.decisions.star?.approved &&
        updated.decisions.star.star_id
      ) {
        setSavedStarId(updated.decisions.star.star_id);
        setText("");
        setNotice("这份好奇已加入星星档案。");
      }
    } else {
      setExploreRun(updated);
      setNotice(
        approved &&
          updated.decisions[String(index)]?.approved &&
          hasId(updated.decisions[String(index)].quest_id)
          ? "已接受。可以在体验手记中记录结果。"
          : !approved && updated.decisions[String(index)]?.approved === false
            ? "已放下这个候选，随时可以重新探索。"
            : "审批结果尚未确认，请刷新运行状态查看。",
      );
    }
    setEditingProposal(null);
  }
  const filteredStars = stars.filter(
    (s) =>
      (!searchIds || searchIds.includes(s.id)) &&
      (!category || s.category === category) &&
      (!starStatus || s.status === starStatus),
  );
  const connected = mock !== null;
  const hasStars = stars.length > 0;
  const canExplore = stars.some((star) => star.status !== "archived");
  const draftDecision = draftRun?.decisions.star;
  const draftPending =
    draftRun?.request_type === "collect" &&
    draftRun.status === "awaiting_decision" &&
    !!draftRun.state.draft &&
    !draftDecision;
  const header = pages.find((p) => p.id === page)!;
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <button className="brand" onClick={() => setPage("home")}>
          <span className="brand-symbol">
            <Sparkles size={26} />
          </span>
          <span>
            WonderOrbit<small>星屿 · 好奇心档案馆</small>
          </span>
        </button>
        <span className="nav-caption">YOUR LITTLE UNIVERSE</span>
        <nav aria-label="主导航">
          {pages.map((item) => (
            <button
              key={item.id}
              className={page === item.id ? "active" : ""}
              onClick={() => {
                setPage(item.id);
                setError("");
                setNotice("");
              }}
            >
              <item.icon size={19} />
              {item.name}
              {item.id === "collect" && <span className="nav-plus">+</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-note">
          <div className="companion" aria-hidden="true">
            <i />
            <i />
            <span>⌣</span>
            <b>✦</b>
          </div>
          <p>让好奇慢慢长大。</p>
          <small>不必赶路，也不用完成所有事。</small>
        </div>
        <div className="sidebar-bottom">
          <span
            className={
              mock === null ? "connection-dot offline" : "connection-dot"
            }
          />
          {mock === null
            ? "等待后端连接"
            : mock
              ? "Mock 模式 · 规则生成"
              : "模型服务已连接"}
        </div>
      </aside>
      <main>
        <header className="topbar">
          <span>
            {header.name}
            <small>A Personal Curiosity Agent</small>
          </span>
          <div className="topbar-actions">
            <span className="mode-label">
              {mock === null
                ? "未连接"
                : personalMode
                  ? "个人档案 · Live"
                  : historicalEvidence
                    ? "历史 Live 证据"
                    : autonomousMode === "live"
                      ? unifiedLive
                        ? "全功能 Live"
                        : "实时 Live · 其他生成 Mock"
                      : mock
                        ? "Mock"
                        : "Live"}
            </span>
            <button
              className="quiet guide-button"
              aria-label="使用指南"
              aria-haspopup="dialog"
              onClick={() => setGuideOpen(true)}
            >
              <CircleHelp size={18} />
              <span>使用指南</span>
            </button>
            <button
              className="quiet"
              disabled={busy}
              onClick={() =>
                act(async () => {
                  await refresh();
                  setNotice("档案已刷新。");
                })
              }
              aria-label="刷新后端数据"
            >
              <RefreshCw size={17} />
            </button>
          </div>
        </header>
        <div className="main-content">
          {error && (
            <div className="alert" role="alert">
              <div>
                {error}
                {errorRunId && (
                  <p>
                    本次运行：
                    <button
                      className="text-button"
                      disabled={busy}
                      onClick={() => viewRun(errorRunId)}
                    >
                      {errorRunId} · 查看运行详情
                    </button>
                  </p>
                )}
              </div>
              <button aria-label="关闭错误" onClick={() => setError("")}>
                <X size={16} />
              </button>
            </div>
          )}
          {notice && (
            <div className="notice" role="status">
              <Check size={17} />
              {notice}
            </div>
          )}
          {busy && (
            <div className="loading" role="status">
              正在处理，请稍候…
            </div>
          )}
          {page === "runs" && (
            <button
              className="secondary"
              onClick={() => setHomeHelpOpen(!homeHelpOpen)}
            >
              自主 Agent 诊断
            </button>
          )}
          {page === "runs" && homeHelpOpen && (
            <section
              className="panel autonomous-home"
              id="inspiration-agent"
              aria-label="自主探索"
            >
              {connected && (
                <form
                  className="autonomous-form"
                  aria-busy={busy}
                  onSubmit={(event) => {
                    event.preventDefault();
                    void act(async () => {
                      const run = await api<Run>(
                        "/agent/autonomous",
                        "POST",
                        {
                          text: autonomousGoal,
                          exploration_mode: "inspiration",
                          available_minutes:
                            autonomousMinutes === ""
                              ? null
                              : Number(autonomousMinutes),
                          budget:
                            autonomousBudget === ""
                              ? null
                              : Number(autonomousBudget),
                        },
                        (autonomousKey.current ??= crypto.randomUUID()),
                      );
                      setAutonomousRun(run);
                      autonomousKey.current = null;
                    });
                  }}
                >
                  <h2>从一个好奇，开始自主探索</h2>
                  <strong>
                    {autonomousMode === "live"
                      ? "实时 Live · Qwen"
                      : "Mock 模拟 · 非真实模型"}
                  </strong>
                  <p className="field-hint">
                    {webAvailable
                      ? "可自主搜索公开资料；来源仍需核实。"
                      : "联网搜索不可用：需要Tavily Key及启动时启用；不会伪造搜索结果。"}
                  </p>
                  <details>
                    <summary>额度与技术说明</summary>
                    {liveBudget?.development_batch && (
                      <p className="field-hint">
                        开发批次：已用
                        {liveBudget.development_batch.requests}/
                        {liveBudget.development_batch.limit}次Qwen，剩余
                        {liveBudget.development_batch.remaining}
                        次；重启不恢复。
                      </p>
                    )}
                    {liveBudget && (
                      <p>
                        本次启动：已用 {liveBudget.runs}/{liveBudget.max_runs}{" "}
                        个 Run，{liveBudget.requests}/{liveBudget.max_requests}{" "}
                        次模型请求。可能产生费用；重启服务会重置额度。
                        {(liveBudget.runs >= liveBudget.max_runs ||
                          liveBudget.requests >= liveBudget.max_requests) &&
                          "本次启动额度已用完，已停止真实模型调用。"}
                      </p>
                    )}
                  </details>
                  <div className="button-row">
                    {[
                      "想从音乐兴趣找一个放松的方向",
                      "想了解海洋发光，档案里有什么线索？",
                      "没想好主题，帮我发现一个创作方向",
                    ].map((example) => (
                      <button
                        type="button"
                        className="secondary"
                        disabled={busy}
                        key={example}
                        onClick={() => {
                          setAutonomousGoal(example);
                          autonomousKey.current = null;
                        }}
                      >
                        {example}
                      </button>
                    ))}
                  </div>

                  <label>
                    本次开放目标
                    <textarea
                      aria-label="本次开放目标"
                      required
                      maxLength={2000}
                      value={autonomousGoal}
                      onChange={(e) => {
                        setAutonomousGoal(e.target.value);
                        autonomousKey.current = null;
                      }}
                    />
                  </label>
                  <details>
                    <summary>时间与预算设置</summary>
                    <div className="autonomous-constraints">
                      <label>
                        可用分钟
                        <input
                          aria-label="可用分钟"
                          type="number"
                          min="1"
                          max="1440"
                          value={autonomousMinutes}
                          onChange={(e) => (
                            setAutonomousMinutes(e.target.value),
                            (autonomousKey.current = null)
                          )}
                        />
                      </label>
                      <label>
                        预算上限
                        <input
                          aria-label="预算上限"
                          type="number"
                          min="0"
                          max="100000"
                          step="0.01"
                          value={autonomousBudget}
                          onChange={(e) => (
                            setAutonomousBudget(e.target.value),
                            (autonomousKey.current = null)
                          )}
                        />
                      </label>
                    </div>
                    <p>
                      约束以这两个明确字段为准；修改目标里的时间或预算时，请同步修改字段。
                    </p>
                  </details>
                  <button
                    className="primary"
                    disabled={
                      busy ||
                      !!(
                        liveBudget &&
                        (liveBudget.runs >= liveBudget.max_runs ||
                          liveBudget.requests >= liveBudget.max_requests)
                      )
                    }
                    type="submit"
                    aria-busy={busy}
                  >
                    <Compass size={17} aria-hidden="true" />
                    {busy ? "正在寻找灵感…" : "帮我找点灵感"}
                  </button>
                  {busy && (
                    <p role="status">
                      正在等待本次执行结果，最多{requestLimit}
                      次模型请求；尚未提供实时步骤推送。
                    </p>
                  )}
                </form>
              )}
              {autonomousRun && (
                <section
                  className="panel"
                  aria-label="本次自主探索结果"
                  aria-live="polite"
                >
                  <h3>
                    {autonomousRun.mode === "live"
                      ? "实时 Live 结果"
                      : "Mock 模拟结果"}
                  </h3>
                  <p>
                    {!autonomousRun.state.learning_card &&
                      (autonomousRun.state.autonomous?.final?.direction ||
                        autonomousRun.state.autonomous?.question ||
                        (autonomousRun.status === "failed"
                          ? "本次探索已停止，请查看执行记录。"
                          : "暂时没有足够资料回答这个问题。"))}
                  </p>
                  <p>
                    {autonomousStopNames[
                      autonomousRun.state.autonomous?.stop_reason || ""
                    ] ||
                      autonomousStopNames[autonomousRun.error_type || ""] ||
                      "本次探索已结束"}
                  </p>
                  <details>
                    <summary>本次运行信息</summary>{" "}
                    <p>
                      模型：{autonomousRun.model_name} · 请求{" "}
                      {autonomousRun.state.autonomous?.model_requests ?? 0}/
                      {autonomousRun.state.autonomous?.request_limit ?? 3} ·
                      Token{" "}
                      {autonomousRun.state.autonomous?.usage?.total_tokens ??
                        "未返回"}{" "}
                      · 耗时 {autonomousRun.elapsed_ms ?? "未知"} ms
                    </p>
                  </details>
                  <button
                    className="secondary"
                    onClick={() => openRun(autonomousRun)}
                  >
                    查看本次执行过程
                  </button>
                  <div className="explore-stars">
                    {autonomousRun.state.autonomous?.final?.star_ids
                      .map((id) => stars.find((s) => s.id === id))
                      .filter((s): s is Star => !!s && s.status !== "archived")
                      .map((s) => (
                        <article key={s.id}>
                          <h3>{s.title}</h3>
                          <p className="result-meta">关联档案</p>
                          <button onClick={() => viewStar(s.id)}>
                            查看这颗星星
                          </button>
                          <button
                            className="primary"
                            onClick={() =>
                              beginExploration(
                                s.id,
                                autonomousRun.state.autonomous?.final
                                  ?.direction || "",
                              )
                            }
                          >
                            从这颗星星开始探索
                          </button>
                          <button onClick={() => setAutonomousRun(null)}>
                            暂时放下
                          </button>
                        </article>
                      ))}
                  </div>
                  {!stars.some((s) => s.status !== "archived") && (
                    <button
                      className="secondary"
                      onClick={() => beginExploration("", "", "free")}
                    >
                      探索新的好奇
                    </button>
                  )}
                  <LearningResult
                    run={autonomousRun}
                    onContinue={startContinuation}
                  />
                </section>
              )}
            </section>
          )}
          {page === "home" && (
            <>
              <section className="hero">
                <div className="hero-copy">
                  <span className="eyebrow">
                    <span /> A SPACE FOR YOUR CURIOSITY
                  </span>
                  <h1>
                    欢迎回到<span>星屿</span>
                  </h1>
                  <p>今天有什么想法吗？或者，我们看看以前留下的星星。</p>
                  <div
                    className="hero-actions"
                    role="group"
                    aria-label="首页核心功能"
                  >
                    <button
                      className="home-entry hero-core-action"
                      aria-labelledby="home-new-title"
                      aria-describedby="home-new-description"
                      onClick={() => setPage("collect")}
                    >
                      <Plus
                        className="home-entry-icon"
                        size={20}
                        aria-hidden="true"
                      />
                      <span className="home-entry-copy">
                        <strong id="home-new-title">我有一个新念头</strong>
                        <span id="home-new-description">
                          先把它留在这里，不需要马上做点什么。
                        </span>
                      </span>
                      <ArrowUpRight
                        className="home-entry-arrow"
                        size={17}
                        aria-hidden="true"
                      />
                    </button>
                    <button
                      className="home-entry hero-core-action"
                      aria-labelledby="home-archive-title"
                      aria-describedby="home-archive-description"
                      onClick={() => setPage("archive")}
                    >
                      <BookOpen
                        className="home-entry-icon"
                        size={20}
                        aria-hidden="true"
                      />
                      <span className="home-entry-copy">
                        <strong id="home-archive-title">
                          我想看看以前的星星
                        </strong>
                        <span id="home-archive-description">
                          翻翻曾经留下的想法，挑一颗今天想靠近的。
                        </span>
                      </span>
                      <ArrowUpRight
                        className="home-entry-arrow"
                        size={17}
                        aria-hidden="true"
                      />
                    </button>
                    <button
                      className="home-entry hero-core-action"
                      aria-labelledby="home-inspire-title"
                      aria-describedby="home-inspire-description"
                      onClick={() => beginExploration("", "", "inspiration")}
                    >
                      <Sparkles
                        className="home-entry-icon"
                        size={20}
                        aria-hidden="true"
                      />
                      <span className="home-entry-copy">
                        <strong id="home-inspire-title">今天想找点灵感</strong>
                        <span id="home-inspire-description">
                          还没想好做什么？先从最近留下的星星里找找可能。
                        </span>
                      </span>
                      <ArrowUpRight
                        className="home-entry-arrow"
                        size={17}
                        aria-hidden="true"
                      />
                    </button>
                  </div>
                </div>
                <OrbitArt />
              </section>
              <section className="stat-row">
                <div>
                  <StarIcon />
                  <span>
                    <strong>{connected ? stats.stars : "—"}</strong>颗兴趣星星
                  </span>
                </div>
                <div>
                  <Network />
                  <span>
                    <strong>{connected ? stats.categories.length : "—"}</strong>
                    个兴趣类别
                  </span>
                </div>
                <div>
                  <Compass />
                  <span>
                    <strong>{connected ? stats.completed : "—"}</strong>
                    次完成的体验
                  </span>
                </div>
                <p>所有数字来自你的真实档案。</p>
              </section>
              <div className="section-title">
                <div>
                  <span className="eyebrow">RECENT SPARKS</span>
                  <h2>最近落在星屿的光</h2>
                </div>
                <button
                  className="text-button"
                  onClick={() => setPage("archive")}
                >
                  查看全部
                  <ArrowUpRight size={17} />
                </button>
              </div>
              {connected &&
                (hasStars ? (
                  <div className="star-grid">
                    {stars.slice(0, 3).map((s) => (
                      <StarCard
                        key={s.id}
                        star={s}
                        onOpen={() => setSelectedStar(s)}
                      />
                    ))}
                  </div>
                ) : (
                  <Empty
                    title="这里可以安放你的好奇"
                    text="一闪而过的念头也值得留下；以后想起来，再回来看看。"
                  />
                ))}
              <div className="home-footer">
                ✦ 好奇没有标准答案，探索也不需要打卡。
              </div>
            </>
          )}
          {page === "collect" && (
            <>
              <PageTitle
                eyebrow="CATCH A LITTLE SPARK"
                title="把一闪而过的好奇，留下来。"
                text="先留下原始文字，再由你确认整理后的内容。未知字段可以留空。"
              />
              <div className="two-column">
                <section className="panel">
                  <div className="panel-heading">
                    <h3>一份新的好奇</h3>
                    <button
                      className="text-button"
                      onClick={() => setManual(!manual)}
                    >
                      {manual ? "自然语言整理" : "手动填写"}
                    </button>
                  </div>
                  {manual ? (
                    <StarEditor
                      initial={blankStar}
                      disabled={busy}
                      onSave={(v) =>
                        act(async () => {
                          setSavedStarId(null);
                          setDraftRun(null);
                          const saved = await api<Star>("/stars", "POST", v);
                          setSavedStarId(hasId(saved.id) ? saved.id : null);
                          setManual(false);
                          setNotice(
                            hasId(saved.id)
                              ? "星星已保存。"
                              : "保存结果尚未确认，请刷新档案查看。",
                          );
                        })
                      }
                    />
                  ) : (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault();
                        act(() =>
                          generate({
                            request_type: "collect",
                            text,
                            source_type: source,
                            source_reference: reference || null,
                          }),
                        );
                      }}
                    >
                      <label>
                        你最近对什么感到好奇？（必填）
                        <textarea
                          className="idea-input"
                          required
                          maxLength={12000}
                          value={text}
                          onChange={(e) => setText(e.target.value)}
                          aria-label="你最近对什么感到好奇？"
                          aria-describedby="collect-draft-hint"
                          placeholder="例如：我想了解深海生物为什么会发光，想先记下几个好奇的问题。"
                        />
                      </label>
                      <p className="field-hint" id="collect-draft-hint">
                        一次整理生成一张可编辑草稿，确认后才会加入正式档案。建议每次围绕一个兴趣填写。
                      </p>
                      <div className="field-grid">
                        <label>
                          内容来源
                          <select
                            value={source}
                            onChange={(e) =>
                              setSource(e.target.value as typeof source)
                            }
                          >
                            <option value="paste">粘贴文字</option>
                            <option value="manual">手动输入</option>
                            <option value="link">链接引用</option>
                          </select>
                        </label>
                        <label>
                          参考链接（可选）
                          <input
                            type="url"
                            pattern="[Hh][Tt][Tt][Pp][Ss]?://.+"
                            aria-describedby="collect-reference-hint"
                            value={reference}
                            onChange={(e) => setReference(e.target.value)}
                            placeholder="https://example.com/notes"
                          />
                        </label>
                      </div>
                      <p className="field-hint" id="collect-reference-hint">
                        填写完整 http/https
                        地址。链接仅保存来源，不读取网页；选择链接引用后，仍需填写上方的兴趣原始文字。
                      </p>
                      <button className="primary" disabled={busy}>
                        <Sparkles size={16} />
                        整理成草稿
                      </button>
                    </form>
                  )}
                </section>
                <aside className="gentle-panel">
                  <StarIcon size={28} />
                  <h3>每种喜欢，都值得被记住。</h3>
                  <p>
                    一条兴趣不必完整，也不必特别。星屿会保留你的原话，让你随时修改整理结果。
                  </p>
                  <div className="note-line">01 留下原始想法</div>
                  <div className="note-line">02 预览与编辑草稿</div>
                  <div className="note-line">03 确认后加入档案</div>
                </aside>
              </div>
              {draftRun && (
                <section
                  className="panel result-panel"
                  id={"collect-result-" + draftRun.run_id}
                  tabIndex={-1}
                  role="region"
                  aria-label="本次收集结果"
                >
                  <ResultHeading
                    run={draftRun}
                    title={
                      draftDecision
                        ? draftDecision.approved
                          ? "保存结果"
                          : "已放下的草稿"
                        : draftPending
                          ? "草稿待确认"
                          : "整理状态"
                    }
                    onView={() => openRun(draftRun)}
                  />
                  {draftDecision ? (
                    <>
                      <p>
                        {draftDecision.approved && draftDecision.star_id
                          ? "这张草稿已保存到档案。"
                          : draftDecision.approved
                            ? "保存结果尚未确认，请刷新档案查看。"
                            : "这张草稿已放下，没有加入正式档案。"}
                      </p>
                      {hasId(draftDecision.star_id) &&
                        draftDecision.approved && (
                          <SavedStarNextStep
                            disabled={busy}
                            onView={() => viewStar(draftDecision.star_id!)}
                            onExplore={() =>
                              beginExploration(draftDecision.star_id!)
                            }
                          />
                        )}
                    </>
                  ) : draftPending ? (
                    <>
                      <p className="flow-note" role="status">
                        草稿已经生成，还没有加入正式档案。请检查、修改后确认保存，也可以暂不保存。
                      </p>
                      <div className="soft-note">
                        {draftRun.state.draft?.questions.join(" ")}
                        {!!draftRun.state.draft?.missing_fields.length && (
                          <p className="draft-fields">
                            尚不清楚：
                            {[
                              ...new Set(
                                draftRun.state.draft.missing_fields.map(
                                  (field) =>
                                    Object.hasOwn(draftFieldNames, field)
                                      ? draftFieldNames[field]
                                      : "其他待补充信息",
                                ),
                              ),
                            ].join("、")}
                            。这不表示整理出错，可选信息可补充或留空。
                          </p>
                        )}
                      </div>
                      {draftRun.state.draft && (
                        <StarEditor
                          key={draftRun.run_id}
                          initial={draftRun.state.draft.draft}
                          sourceLocked
                          disabled={busy}
                          onSave={(v) =>
                            act(() => decision(draftRun, 0, true, v))
                          }
                        />
                      )}
                      <button
                        className="text-button"
                        disabled={busy}
                        onClick={() => act(() => decision(draftRun, 0, false))}
                      >
                        暂不保存
                      </button>
                    </>
                  ) : (
                    <p>本次整理尚无可确认的草稿，请查看运行状态。</p>
                  )}
                </section>
              )}
              {hasId(savedStarId) && !draftRun && (
                <section className="panel result-panel">
                  <p>星星已保存到档案。</p>
                  <SavedStarNextStep
                    disabled={busy}
                    onView={() => viewStar(savedStarId)}
                    onExplore={() => beginExploration(savedStarId)}
                  />
                </section>
              )}
            </>
          )}
          {page === "archive" && (
            <>
              <PageTitle
                eyebrow="YOUR CURIOSITY ARCHIVE"
                title="星星档案"
                text="所有喜欢都有来处。搜索、编辑，或让一颗星星暂时休息。"
              />
              <form
                className="filter-bar"
                onSubmit={(e) => {
                  e.preventDefault();
                  act(async () => {
                    const found = await api<Star[]>(
                      "/stars?q=" + encodeURIComponent(query),
                    );
                    setSearchIds(query ? found.map((s) => s.id) : null);
                  });
                }}
              >
                <input
                  aria-label="搜索星星"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="搜索标题、文字或标签…"
                />
                <select
                  aria-label="兴趣类别筛选"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                >
                  <option value="">所有类别</option>
                  {stats.categories.map((c) => (
                    <option key={c.name}>{c.name}</option>
                  ))}
                </select>
                <select
                  aria-label="星星状态筛选"
                  value={starStatus}
                  onChange={(e) => setStarStatus(e.target.value)}
                >
                  <option value="">所有状态</option>
                  <option value="collected">已收藏</option>
                  <option value="exploring">探索中</option>
                  <option value="archived">已归档</option>
                </select>
                <button className="secondary" disabled={busy}>
                  搜索
                </button>
              </form>
              <div className="star-grid">
                {filteredStars.map((s) => (
                  <StarCard
                    key={s.id}
                    star={s}
                    onOpen={() => setSelectedStar(s)}
                  />
                ))}
              </div>
              {!filteredStars.length && (
                <Empty
                  title="这里还没有匹配的星星"
                  text="试试其他关键词，或收藏一份新的好奇。"
                  action={
                    <button
                      className="primary"
                      onClick={() => setPage("collect")}
                    >
                      去收集
                    </button>
                  }
                />
              )}
            </>
          )}
          {page === "relations" && (
            <>
              <PageTitle
                eyebrow="FOLLOW THE THREADS"
                title="喜欢之间，自有轨道。"
                text="以真实的共同标签和兴趣类别连接星星。这里不会编造你的历史。"
              />
              {!relations.length && (
                <Empty
                  title="轨道会随着收藏慢慢出现"
                  text="至少两颗星星拥有相同标签或明确类别时，这里会展示它们的连接。"
                />
              )}
              <div className="relation-list">
                {relations.map((link) => (
                  <section
                    className="relation-card"
                    key={link.from_id + link.to_id}
                  >
                    <button
                      disabled={busy}
                      onClick={() => viewStar(link.from_id, false)}
                    >
                      <StarIcon size={20} />
                      {link.from_title}
                    </button>
                    <div className="relation-thread">
                      <span>✦</span>
                      {link.reasons.map((r) => (
                        <small key={r}>{r}</small>
                      ))}
                    </div>
                    <button
                      disabled={busy}
                      onClick={() => viewStar(link.to_id, false)}
                    >
                      <StarIcon size={20} />
                      {link.to_title}
                    </button>
                  </section>
                ))}
              </div>
            </>
          )}
          {page === "explore" && (
            <>
              <PageTitle
                eyebrow="MAKE ROOM FOR WONDER"
                title="一次刚刚好的微型探索"
                text="从真实兴趣出发，让时间、预算和精力决定这次探索的大小。"
              />
              {connected && !canExplore && (
                <section className="panel flow-note" aria-label="探索前的准备">
                  <p>
                    {hasStars
                      ? "归档星星不会用于推荐。请在档案中将一颗星星改为已收藏，或继续收集。"
                      : "你可以先收藏一颗星星，也可以选择新的好奇，直接自由探索。"}
                  </p>
                  <button
                    className="secondary"
                    onClick={() => setPage(hasStars ? "archive" : "collect")}
                  >
                    {hasStars ? "查看星星档案" : "去收集第一颗星星"}
                  </button>
                </section>
              )}
              <section className="panel">
                {replenishing && (
                  <div
                    className="flow-note"
                    role="region"
                    aria-label="补充材料再探索"
                  >
                    <h2>补充材料再探索</h2>
                    <p>
                      已带入原问题和用户材料，可以修改后再提交。下方问题、材料来源与约束将用于一次独立探索，原运行保持不变。
                    </p>
                    <p className="field-hint">
                      材料由用户提供，未经独立核实；补充后仍可能无法形成答案。URL
                      仅记录，不访问。
                    </p>
                    <button
                      type="button"
                      className="secondary"
                      disabled={busy}
                      onClick={() => {
                        const original = replenishing;
                        setReplenishing(null);
                        openRun(original);
                      }}
                    >
                      取消补充，返回原运行
                    </button>
                  </div>
                )}
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    if (
                      (explorationMode === "free" && !text.trim()) ||
                      (explorationMode === "star" &&
                        !selectedStarId &&
                        !text.trim()) ||
                      (replenishing && !material.trim())
                    ) {
                      setError("请填写问题，并补充非空白的原始材料后再探索。");
                      return;
                    }
                    if (replenishing) {
                      const length = (value: string) =>
                        Array.from(value).length;
                      if (
                        length(text.trim()) > 12000 ||
                        length(material) > 5000 ||
                        length(materialLabel) > 200 ||
                        length(materialUrl) > 2000
                      ) {
                        setError(
                          "问题最多 12000 字符，材料最多 5000 字符，来源名称最多 200 字符，URL 最多 2000 字符。",
                        );
                        return;
                      }
                      if (materialUrl) {
                        try {
                          const url = new URL(materialUrl);
                          if (
                            !["http:", "https:"].includes(url.protocol) ||
                            !url.host
                          )
                            throw new Error();
                        } catch {
                          setError(
                            "参考 URL 请填写完整的 http/https 地址；这里只记录，不会访问。",
                          );
                          return;
                        }
                      }
                    }
                    act(async () => {
                      await generate({
                        request_type: "explore",
                        text:
                          text.trim() ||
                          (explorationMode === "inspiration"
                            ? "请从我的兴趣档案选一个有意思的探索方向。"
                            : "从这颗星星出发，自主选择一个有意思的切入点。"),
                        exploration_mode:
                          selectedStarId && explorationMode === "star"
                            ? "star"
                            : explorationMode === "star"
                              ? "free"
                              : explorationMode,
                        ...(selectedStarId && explorationMode === "star"
                          ? { selected_star_id: selectedStarId }
                          : {}),
                        ...(direction
                          ? { exploration_direction: direction }
                          : {}),
                        ...(direction === "knowledge" && material.trim()
                          ? {
                              learning_source: {
                                text: material,
                                label: materialLabel || null,
                                url: materialUrl || null,
                              },
                            }
                          : {}),
                        available_minutes: numeric(minutes),
                        budget: numeric(budget),
                        energy_level: energy || null,
                      });
                      setReplenishing(null);
                    });
                  }}
                >
                  <div
                    className="button-row exploration-modes"
                    aria-label="探索方式"
                  >
                    <button
                      type="button"
                      className="secondary"
                      disabled={busy}
                      aria-pressed={explorationMode === "star"}
                      onClick={() => beginExploration("", "", "star")}
                    >
                      我的星星
                    </button>
                    <button
                      type="button"
                      disabled={busy}
                      aria-pressed={explorationMode === "inspiration"}
                      onClick={() => beginExploration("", "", "inspiration")}
                    >
                      帮我找点灵感
                    </button>
                    <button
                      type="button"
                      disabled={busy}
                      className="secondary"
                      aria-pressed={explorationMode === "free"}
                      onClick={() => beginExploration("", "", "free")}
                    >
                      新的好奇
                    </button>
                  </div>
                  {personalMode && !personalBudgetEnabled && (
                    <p className="field-hint">
                      个人模型预算尚未启用。可以先手动收藏；明确设置预算后即可自由探索。
                    </p>
                  )}
                  {explorationMode === "inspiration" && (
                    <p className="field-hint">
                      {stars.some((s) => s.status !== "archived")
                        ? "从真实收藏中找一个值得靠近的方向。可留空，也可给一个主题；点击开始才使用模型额度。"
                        : "档案还是空的。先收藏第一个好奇，或选择“新的好奇”自由探索。"}
                    </p>
                  )}
                  {explorationMode === "star" && (
                    <>
                      <div className="explore-search">
                        <label>
                          找一颗星星
                          <input
                            aria-label="搜索探索星星"
                            value={exploreQuery}
                            onChange={(e) => {
                              setExploreQuery(e.target.value);
                              setExploreMatches(null);
                            }}
                          />
                        </label>
                        <button
                          type="button"
                          disabled={busy}
                          onClick={() =>
                            act(async () => {
                              const matches = await api<{ star_id: string }[]>(
                                "/search?q=" + encodeURIComponent(exploreQuery),
                              );
                              setExploreMatches(matches.map((m) => m.star_id));
                            })
                          }
                        >
                          搜索档案
                        </button>
                      </div>
                      <div className="explore-stars" aria-label="探索星星卡片">
                        {stars
                          .filter(
                            (s) =>
                              s.status !== "archived" &&
                              (exploreMatches
                                ? exploreMatches.includes(s.id)
                                : !exploreQuery ||
                                  (
                                    s.title +
                                    s.description +
                                    s.category
                                  ).includes(exploreQuery)),
                          )
                          .sort(
                            (a, b) =>
                              Number(b.id === selectedStarId) -
                              Number(a.id === selectedStarId),
                          )
                          .slice(0, visibleStars)
                          .map((s) => (
                            <button
                              type="button"
                              key={s.id}
                              aria-pressed={selectedStarId === s.id}
                              disabled={busy}
                              onClick={() => beginExploration(s.id)}
                            >
                              <strong>{s.title}</strong>
                              <span>{s.description.slice(0, 100)}</span>
                              <small>
                                {s.category} ·{" "}
                                {selectedStarId === s.id
                                  ? "已选中"
                                  : "选择这颗星星"}
                              </small>
                            </button>
                          ))}
                      </div>
                      {stars.filter((s) => s.status !== "archived").length >
                        visibleStars && (
                        <button
                          type="button"
                          className="secondary"
                          onClick={() => setVisibleStars(visibleStars + 3)}
                        >
                          查看更多星星
                        </button>
                      )}
                      <details>
                        <summary>按名称选择星星</summary>
                        <label>
                          选择一颗星星
                          <select
                            aria-label="选择一颗星星"
                            value={selectedStarId}
                            onChange={(e) => beginExploration(e.target.value)}
                          >
                            <option value="">选择一颗星星</option>
                            {stars
                              .filter((s) => s.status !== "archived")
                              .map((s) => (
                                <option key={s.id} value={s.id}>
                                  {s.title}
                                </option>
                              ))}
                          </select>
                        </label>
                      </details>
                    </>
                  )}
                  <label>
                    {selectedStarId
                      ? "关于这颗星星，有没有特别想知道的？（可留空）"
                      : "今天想靠近哪份好奇？"}
                    <input
                      required={explorationMode === "free"}
                      value={text}
                      onChange={(e) => setText(e.target.value)}
                      aria-label="今天想靠近哪份好奇？"
                      ref={exploreQuestion}
                      maxLength={12000}
                      placeholder={
                        selectedStarId
                          ? "也可以留空，让星屿从收藏本身出发"
                          : "说说此刻的好奇…"
                      }
                    />
                  </label>
                  {!replenishing && (
                    <fieldset className="exploration-direction">
                      <legend>这次想收获什么？（可选）</legend>
                      <p className="field-hint">
                        只用于本次探索，不会记为长期偏好，随时可以先放下。
                      </p>
                      <div className="direction-options">
                        {directionOptions.map((option) => (
                          <label key={option.value}>
                            <input
                              type="radio"
                              name="exploration-direction"
                              value={option.value}
                              checked={direction === option.value}
                              onChange={() => setDirection(option.value)}
                            />
                            <span>
                              <strong>{option.title}</strong>
                              <small>{option.text}</small>
                            </span>
                          </label>
                        ))}
                      </div>
                      {direction === "knowledge" && (
                        <p className="field-hint" id="knowledge-boundary">
                          {unifiedLive && webAvailable
                            ? "可以直接提问，由 Agent 搜索公开资料；也可以提供材料。来源与结论仍需核实。"
                            : "当前未启用联网知识检索；可以提供材料一起探索，来源与结论仍需核实。"}
                        </p>
                      )}
                    </fieldset>
                  )}
                  {direction === "knowledge" && (
                    <details className="learning-input" open={!!replenishing}>
                      <summary>自带材料（选填）</summary>
                      <label>
                        {replenishing
                          ? "本次一起看的材料（必填）"
                          : "有想一起看的材料吗？（选填）"}
                        <textarea
                          value={material}
                          required={!!replenishing}
                          onChange={(e) => setMaterial(e.target.value)}
                          maxLength={5000}
                          rows={5}
                          aria-describedby="material-retention"
                        />
                      </label>
                      <p className="field-hint" id="material-retention">
                        最多 5000 字符。提交后材料随本次 Agent Run
                        记录保存，直到相应记录被清理；不会自动存为星星、偏好或知识库。当前没有材料清理入口，请勿提交敏感内容。
                      </p>
                      <label>
                        这段材料来自哪里？（选填）
                        <input
                          value={materialLabel}
                          onChange={(e) => setMaterialLabel(e.target.value)}
                          maxLength={200}
                        />
                      </label>
                      <label>
                        参考 URL（选填，仅记录，不访问）
                        <input
                          type="url"
                          value={materialUrl}
                          onChange={(e) => setMaterialUrl(e.target.value)}
                          maxLength={2000}
                          pattern="https?://.+"
                        />
                      </label>
                      {material && (
                        <details>
                          <summary>
                            预览本次材料（{material.length}/5000）
                          </summary>
                          <p className="material-preview">{material}</p>
                        </details>
                      )}
                    </details>
                  )}
                  <details>
                    <summary>
                      探索条件：{minutes || preferences.explicit.max_minutes}{" "}
                      分钟 ·{" "}
                      {budget ||
                        (preferences.explicit.max_budget == null
                          ? "预算未限定"
                          : `${preferences.explicit.max_budget} 元`)}{" "}
                      · {energy ? energyNames[energy] : "沿用偏好精力"}
                    </summary>
                    <div className="field-grid three">
                      <label>
                        可用时间（分钟，可选）
                        <input
                          aria-label="可用时间（分钟，可选）"
                          aria-describedby="explore-minutes-hint"
                          type="number"
                          min={1}
                          max={1440}
                          value={minutes}
                          onChange={(e) => setMinutes(e.target.value)}
                        />
                        <span className="field-hint" id="explore-minutes-hint">
                          留空用偏好最长时间；填写本次可用上限。
                        </span>
                      </label>
                      <label>
                        本次预算（元，可选）
                        <input
                          aria-label="本次预算（元，可选）"
                          aria-describedby="explore-budget-hint"
                          type="number"
                          min={0}
                          max={100000}
                          step="0.01"
                          value={budget}
                          onChange={(e) => setBudget(e.target.value)}
                        />
                        <span className="field-hint" id="explore-budget-hint">
                          留空仍遵守偏好上限；0 元为零预算；同时设置取更低上限。
                        </span>
                      </label>
                      <label>
                        当前精力（可选）
                        <select
                          aria-label="当前精力（可选）"
                          aria-describedby="explore-energy-hint"
                          value={energy}
                          onChange={(e) =>
                            setEnergy(e.target.value as Energy | "")
                          }
                        >
                          <option value="">未设置，沿用偏好</option>
                          {Object.entries(energyNames).map(([k, v]) => (
                            <option key={k} value={k}>
                              {v}
                            </option>
                          ))}
                        </select>
                        <span className="field-hint" id="explore-energy-hint">
                          按本次与偏好中的较低精力上限推荐。
                        </span>
                      </label>
                    </div>
                    <details className="form-help">
                      <summary>查看时间、预算和精力规则</summary>
                      <ul>
                        <li>
                          时间为 1–1440
                          分钟，同时设置时取较短上限，仍需达到偏好最短时间；时间冲突会要求澄清。
                        </li>
                        <li>
                          预算为 0–100000
                          元；本次和偏好均留空时不额外限制，有上限时未知成本无法通过检查。
                        </li>
                        <li>
                          精力按低、中、高比较；偏好未设置时只采用本次选择，不把未设置当作低精力。
                        </li>
                      </ul>
                    </details>
                  </details>
                  <button className="primary" disabled={busy} aria-busy={busy}>
                    <Compass size={17} />
                    {busy ? "正在探索…" : "开始探索"}
                  </button>
                  {busy && <p role="status">星屿正在整理线索，请稍候。</p>}
                </form>
              </section>
              {exploreRun && (
                <section
                  className="result-panel"
                  id={"explore-result-" + exploreRun.run_id}
                  tabIndex={-1}
                  role="region"
                  aria-label="本次探索结果"
                >
                  <ResultHeading
                    run={exploreRun}
                    title={
                      hasClarification(exploreRun)
                        ? "还需要一点信息"
                        : "探索结果"
                    }
                    onView={() => openRun(exploreRun)}
                  />
                  {exploreRun.status === "failed" && (
                    <p role="alert" className="soft-note">
                      {autonomousStopNames[exploreRun.error_type || ""] ||
                        exploreRun.summary ||
                        "本次探索未能完成，请查看记录或调整问题后重新探索。"}
                    </p>
                  )}
                  <LearningResult
                    key={exploreRun.run_id}
                    run={exploreRun}
                    onContinue={startContinuation}
                    onReplenish={startReplenishing}
                  />
                  {!exploreRun.state.learning_card &&
                    !exploreRun.state.proposals?.length &&
                    !exploreRun.state.autonomous?.final?.activity &&
                    !exploreRun.state.autonomous?.final?.creative_response &&
                    exploreRun.state.autonomous?.final?.direction && (
                      <section
                        className="exploration-result"
                        aria-label="兴趣探索方向"
                      >
                        <h3>
                          {exploreRun.state.autonomous.final.direction.includes(
                            "\n\n",
                          )
                            ? exploreRun.state.autonomous.final.direction.split(
                                "\n\n",
                              )[0]
                            : "值得靠近的方向"}
                        </h3>
                        <div className="result-prose">
                          {exploreRun.state.autonomous.final.direction
                            .split(/\n\s*\n/)
                            .slice(
                              exploreRun.state.autonomous.final.direction.includes(
                                "\n\n",
                              )
                                ? 1
                                : 0,
                            )
                            .filter(Boolean)
                            .map((part, i) => (
                              <p key={i}>{part}</p>
                            ))}
                        </div>
                        <div className="explore-stars">
                          {exploreRun.state.autonomous.final.star_ids
                            .map((id) => stars.find((s) => s.id === id))
                            .filter(
                              (s): s is Star => !!s && s.status !== "archived",
                            )
                            .map((s) => (
                              <article key={s.id}>
                                <h4>{s.title}</h4>
                                <p className="result-meta">关联档案</p>
                                <button onClick={() => viewStar(s.id)}>
                                  查看这颗星星
                                </button>
                                <button
                                  onClick={() =>
                                    beginExploration(
                                      s.id,
                                      exploreRun.state.autonomous?.final
                                        ?.direction || "",
                                    )
                                  }
                                >
                                  继续探索
                                </button>
                              </article>
                            ))}
                        </div>
                        <button onClick={() => setExploreRun(null)}>
                          暂时放下
                        </button>
                        <p className="field-hint">
                          继续探索会预填问题；主动点击开始才消耗模型额度。
                        </p>
                      </section>
                    )}
                  {exploreRun.state.autonomous?.insufficient_reason && (
                    <p className="soft-note">
                      {exploreRun.state.autonomous.insufficient_reason}
                    </p>
                  )}
                  {exploreRun.state.autonomous?.final?.creative_response && (
                    <p className="exploration-result result-prose">
                      {exploreRun.state.autonomous.final.creative_response}
                    </p>
                  )}
                  {hasClarification(exploreRun) && (
                    <div className="button-row">
                      <button
                        onClick={() => {
                          const r = exploreRun.state.request;
                          setText(r.text);
                          setSelectedStarId(r.selected_star_id || "");
                          setExplorationMode(r.exploration_mode || "free");
                          setDirection(r.exploration_direction || "");
                          setMinutes(
                            r.available_minutes == null
                              ? ""
                              : String(r.available_minutes),
                          );
                          setBudget(r.budget == null ? "" : String(r.budget));
                          setEnergy(r.energy_level || "");
                          exploreQuestion.current?.focus();
                        }}
                      >
                        补充方向后重新提交
                      </button>
                      <button
                        onClick={() => {
                          const r = exploreRun.state.request;
                          act(() =>
                            generate({
                              ...r,
                              request_type: "explore",
                              parent_run_id: undefined,
                              text:
                                r.text +
                                "。让星屿帮我选一个有意思的切入点，不必再次澄清。",
                            }),
                          );
                        }}
                      >
                        让星屿帮我选
                      </button>
                    </div>
                  )}
                  {exploreRun.state.request?.parent_run_id && (
                    <p className="field-hint">
                      接续自运行 {exploreRun.state.request.parent_run_id}
                    </p>
                  )}
                  {clarificationQuestions(exploreRun).map((q) => (
                    <p className="soft-note" key={q}>
                      {q}
                    </p>
                  ))}
                  {!exploreRun.state.proposals?.length &&
                    !clarificationQuestions(exploreRun).length &&
                    !exploreRun.state.autonomous?.final &&
                    !exploreRun.state.learning_card && (
                      <p className="soft-note">
                        {exploreRun.status === "failed"
                          ? autonomousStopNames[
                              exploreRun.state.autonomous?.stop_reason ||
                                exploreRun.error_type ||
                                ""
                            ] || "本次探索未完成，请查看足迹后调整方向。"
                          : "当前资料不足以生成结果，可以补充方向或材料后再次提交。"}
                      </p>
                    )}
                  <div className="proposal-grid">
                    {exploreRun.state.proposals?.map((proposal, i) => (
                      <section
                        className="panel proposal exploration-result"
                        key={i}
                      >
                        <span className="eyebrow">
                          EXPLORATION {String(i + 1).padStart(2, "0")}
                        </span>
                        <h3>{proposal.title}</h3>
                        <p>{proposal.description}</p>
                        <ProposalFacts proposal={proposal} />
                        <ol>
                          {proposal.steps.map((step, n) => (
                            <li key={n}>{step}</li>
                          ))}
                        </ol>
                        <div className="rationale">
                          <strong>为什么推荐</strong>
                          <p>{proposal.rationale}</p>
                          <div className="tags">
                            {proposal.based_on_star_ids.map((id) => (
                              <button
                                key={id}
                                className="chip"
                                disabled={busy}
                                onClick={() => viewStar(id, false)}
                              >
                                {stars.find((s) => s.id === id)?.title || id}
                              </button>
                            ))}
                          </div>
                        </div>
                        <details>
                          <summary>仍然不确定的事</summary>
                          {proposal.uncertainties.map((u) => (
                            <p key={u}>{u}</p>
                          ))}
                        </details>
                        {exploreRun.decisions[String(i)] ? (
                          <div className="decision-label">
                            {exploreRun.decisions[String(i)].approved &&
                            hasId(exploreRun.decisions[String(i)].quest_id)
                              ? "✓ 已接受，可以开始这次体验"
                              : exploreRun.decisions[String(i)].approved
                                ? "审批结果尚未确认，请刷新运行状态查看。"
                                : "已放下这个候选"}
                            {exploreRun.decisions[String(i)].approved &&
                              hasId(
                                exploreRun.decisions[String(i)].quest_id,
                              ) && (
                                <button
                                  className="secondary"
                                  disabled={busy}
                                  onClick={() =>
                                    viewQuest(
                                      exploreRun.decisions[String(i)].quest_id!,
                                    )
                                  }
                                >
                                  查看这次体验
                                </button>
                              )}
                          </div>
                        ) : (
                          <div className="button-row">
                            <button
                              className="primary"
                              disabled={busy}
                              onClick={() =>
                                act(() => decision(exploreRun, i, true))
                              }
                            >
                              接受这个体验
                            </button>
                            <button
                              className="quiet"
                              disabled={busy}
                              onClick={() =>
                                setEditingProposal({
                                  proposal,
                                  run: exploreRun,
                                  index: i,
                                })
                              }
                            >
                              修改
                            </button>
                            <button
                              className="quiet"
                              disabled={busy}
                              onClick={() =>
                                act(() => decision(exploreRun, i, false))
                              }
                            >
                              放下
                            </button>
                          </div>
                        )}
                      </section>
                    ))}
                  </div>
                </section>
              )}
            </>
          )}
          {page === "quests" && (
            <>
              <PageTitle
                eyebrow="LITTLE FIELD NOTES"
                title="体验手记"
                text="留下一点真实的感受。完成或跳过，都只是这次体验的结果。"
              />
              {!quests.length && (
                <Empty
                  title="给自己一次小体验"
                  text="接受探索页中的候选后，体验会出现在这里。"
                  action={
                    <button
                      className="primary"
                      onClick={() => setPage("explore")}
                    >
                      寻找小体验
                    </button>
                  }
                />
              )}
              <div className="quest-list">
                {quests.map((quest) => (
                  <section
                    className="panel quest-target"
                    key={quest.id}
                    id={"quest-" + quest.id}
                    tabIndex={-1}
                    role="region"
                    aria-label={quest.title}
                  >
                    <div className="panel-heading">
                      <h3>{quest.title}</h3>
                      <span className="chip">{statusNames[quest.status]}</span>
                    </div>
                    <p>{quest.description}</p>
                    <ProposalFacts proposal={quest} />
                    {quest.based_on_star_ids
                      ?.filter((id) =>
                        stars.some(
                          (s) => s.id === id && s.status !== "archived",
                        ),
                      )
                      .slice(0, 1)
                      .map((id) => (
                        <button key={id} onClick={() => beginExploration(id)}>
                          继续探索这颗星星
                        </button>
                      ))}
                    <ol>
                      {quest.steps.map((s, i) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ol>
                    <p className="soft-note">{quest.rationale}</p>
                    {quest.status === "accepted" ? (
                      <div className="button-row">
                        <button
                          className="primary"
                          disabled={busy}
                          onClick={() => {
                            setFeedbackQuest(quest);
                            setFeedback("");
                            setLiked("");
                            setDisliked("");
                            setOutcome("completed");
                          }}
                        >
                          记录体验感受
                        </button>
                        <button
                          className="quiet"
                          onClick={() =>
                            setEditingProposal({ proposal: quest, quest })
                          }
                        >
                          修改体验
                        </button>
                      </div>
                    ) : (
                      <div className="reflection">
                        <strong>你的真实反馈</strong>
                        <p>
                          {quest.reflection?.user_feedback ||
                            "没有填写文字反馈。"}
                        </p>
                        <p>
                          喜欢：
                          {quest.reflection?.liked_aspects.join("、") ||
                            "未填写"}{" "}
                          · 不喜欢：
                          {quest.reflection?.disliked_aspects.join("、") ||
                            "未填写"}
                        </p>
                      </div>
                    )}
                  </section>
                ))}
              </div>
            </>
          )}
          {page === "runs" && (
            <>
              <PageTitle
                eyebrow="VISIBLE AGENT STEPS"
                title="Agent 足迹"
                text="查看实际执行的节点、工具、耗时和错误。这里只记录可审计步骤，不保存隐藏推理。"
              />
              <div className="runs-layout">
                <div className="run-list">
                  {runs.map((run) => (
                    <button
                      className={
                        selectedRun?.run_id === run.run_id ? "selected" : ""
                      }
                      key={run.run_id}
                      data-run-id={run.run_id}
                      disabled={busy}
                      onClick={() => openRun(run)}
                    >
                      <span className="chip">
                        {run.mode === "mock" ? "Mock" : "模型"}
                      </span>
                      <strong>
                        {(
                          run.state.request?.text ||
                          run.state.autonomous?.goal.text ||
                          run.summary ||
                          run.request_type
                        ).slice(0, 60)}
                      </strong>
                      <small>{run.summary}</small>
                      <small>
                        {statusNames[run.status]} ·{" "}
                        {new Date(run.started_at).toLocaleString("zh-CN")}
                      </small>
                    </button>
                  ))}
                </div>
                <section className="panel run-detail">
                  {selectedRun ? (
                    <>
                      <div className="panel-heading">
                        <h3>运行详情</h3>
                        <span className="chip">
                          {statusNames[selectedRun.status]}
                        </span>
                      </div>
                      <p className="mono">{selectedRun.run_id}</p>
                      <p>
                        {selectedRun.model_name} ·{" "}
                        {selectedRun.elapsed_ms ?? "—"} ms
                      </p>
                      {selectedRun.error_type && (
                        <p className="alert">{selectedRun.error_type}</p>
                      )}
                      {selectedRun.request_type === "explore" && (
                        <p>
                          本次探索方向：
                          {directionOptions.find(
                            (option) =>
                              option.value ===
                              (selectedRun.state.request
                                ?.exploration_direction ?? ""),
                          )?.title ?? "还没想好"}
                        </p>
                      )}
                      <p>
                        模型请求：
                        {selectedRun.state.model_requests ??
                          selectedRun.state.autonomous?.model_requests ??
                          "未记录"}{" "}
                        /{" "}
                        {selectedRun.state.request_limit ??
                          selectedRun.state.autonomous?.request_limit ??
                          3}{" "}
                        · Token：
                        {selectedRun.state.usage?.total_tokens ??
                          selectedRun.state.autonomous?.usage?.total_tokens ??
                          "未返回"}
                      </p>
                      {selectedRun.state.autonomous && (
                        <section className="panel" aria-label="自主探索结果">
                          <h3>
                            自主探索 ·{" "}
                            {selectedRun.mode === "mock"
                              ? "Mock 模拟决策"
                              : personalMode
                                ? "个人档案 · Live"
                                : historicalEvidence ||
                                    selectedRun.state.evidence_source
                                  ? "历史 Live 证据 · 非本次实时调用"
                                  : "实时 Live"}
                          </h3>
                          <p>{selectedRun.state.autonomous.goal.text}</p>
                          <p>
                            明确约束：最多{" "}
                            {selectedRun.state.autonomous.constraints
                              .available_minutes ?? "未限定"}{" "}
                            分钟 · 预算{" "}
                            {selectedRun.state.autonomous.constraints.budget ===
                            null
                              ? "未限定"
                              : `${selectedRun.state.autonomous.constraints.budget} 元以内`}
                          </p>
                          <p>
                            决策请求{" "}
                            {selectedRun.state.autonomous.model_requests} /{" "}
                            {selectedRun.state.autonomous.request_limit ?? 3} ·
                            工具执行{" "}
                            {selectedRun.state.autonomous.tool_executions} /{" "}
                            {selectedRun.state.autonomous.request_limit ?? 3}
                          </p>
                          <p>
                            Token usage：
                            {selectedRun.state.autonomous.usage
                              ? JSON.stringify(
                                  selectedRun.state.autonomous.usage,
                                )
                              : "unknown"}
                          </p>
                          <p className="exploration-result result-prose">
                            {selectedRun.state.autonomous.final
                              ?.creative_response ??
                              selectedRun.state.autonomous.final?.direction ??
                              selectedRun.state.autonomous.question ??
                              "本次安全停止，没有建议。"}
                          </p>
                          <p>
                            停止原因：
                            {autonomousStopNames[
                              selectedRun.state.autonomous.stop_reason
                            ] ?? selectedRun.state.autonomous.stop_reason}
                          </p>
                          <ul>
                            {selectedRun.state.autonomous.evidence.map(
                              (star) => (
                                <li key={star.star_id}>
                                  {star.title} · {star.star_id}
                                </li>
                              ),
                            )}
                          </ul>
                          {selectedRun.state.autonomous.final && (
                            <p>
                              最终依据：
                              {selectedRun.state.autonomous.final.star_ids.join(
                                "、",
                              )}
                            </p>
                          )}
                        </section>
                      )}
                      <ol className="timeline">
                        {selectedRun.events.map((event, i) => (
                          <li key={i}>
                            <span
                              className={
                                event.status === "succeeded"
                                  ? "step-dot"
                                  : "step-dot failed"
                              }
                            />
                            <div>
                              <small>
                                {event.kind === "tool"
                                  ? "工具"
                                  : event.kind === "model"
                                    ? "模型请求"
                                    : event.kind === "decision"
                                      ? "决策"
                                      : "节点"}
                              </small>
                              <strong>{event.name}</strong>
                              {event.model_tool_name && (
                                <p className="field-hint">
                                  模型提交协议：{event.model_tool_name}
                                  ；执行操作：{event.name}
                                </p>
                              )}
                              {event.arguments !== undefined && (
                                <small>
                                  参数：{JSON.stringify(event.arguments)}
                                </small>
                              )}
                              {event.result !== undefined && (
                                <details>
                                  <summary>实际工具结果与 Star ID</summary>
                                  <pre>
                                    {JSON.stringify(event.result, null, 2)}
                                  </pre>
                                </details>
                              )}
                              {event.usage !== undefined && (
                                <small>
                                  Token：
                                  {event.usage
                                    ? JSON.stringify(event.usage)
                                    : "unknown"}
                                </small>
                              )}
                            </div>
                            <span>
                              {statusNames[event.status]}
                              <small>{event.elapsed_ms} ms</small>
                            </span>
                          </li>
                        ))}
                      </ol>
                      {canRetry(selectedRun) && (
                        <button
                          className="secondary"
                          disabled={busy}
                          onClick={() => retryRun(selectedRun)}
                        >
                          重试生成
                        </button>
                      )}
                      {selectedRun.status === "running" && (
                        <p className="soft-note">
                          运行可能仍在执行，请稍后刷新状态。这里不会自动重试。
                        </p>
                      )}
                      {(hasPendingResult(selectedRun) ||
                        hasClarification(selectedRun)) && (
                        <button
                          className="primary"
                          disabled={busy}
                          onClick={() => restoreRun(selectedRun)}
                        >
                          {hasClarification(selectedRun)
                            ? "查看澄清提示"
                            : "打开待确认结果"}
                        </button>
                      )}
                      <LearningResult
                        key={selectedRun.run_id}
                        run={selectedRun}
                        onContinue={startContinuation}
                        onReplenish={startReplenishing}
                      />
                      {selectedRun.state.request?.parent_run_id && (
                        <p className="field-hint">
                          接续自运行 {selectedRun.state.request.parent_run_id}
                        </p>
                      )}
                      {clarificationQuestions(selectedRun).map((q) => (
                        <p className="soft-note" key={q}>
                          {q}
                        </p>
                      ))}
                      <details>
                        <summary>结构化状态与验证结果</summary>
                        <pre>{JSON.stringify(selectedRun.state, null, 2)}</pre>
                      </details>
                    </>
                  ) : (
                    <Empty
                      title="每一步，都可以查看"
                      text="选择左侧运行记录查看详情。"
                    />
                  )}
                </section>
              </div>
            </>
          )}
          {page === "preferences" && (
            <>
              <PageTitle
                eyebrow="YOUR OWN PACE"
                title="按你的节奏探索"
                text="明确偏好由你设置。反馈带来的候选摘要，只有在你确认后才会成为明确偏好。"
              />
              <section className="panel">
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    act(async () => {
                      await api("/preferences", "PUT", preferences.explicit);
                      setNotice("明确偏好已保存。");
                    });
                  }}
                >
                  <div className="field-grid">
                    <label className="wide">
                      兴趣类别（可选，用于候选排序）
                      <ListInput
                        label="兴趣类别（可选）"
                        value={preferences.explicit.categories}
                        onChange={(categories) =>
                          setPreferences({
                            ...preferences,
                            explicit: { ...preferences.explicit, categories },
                          })
                        }
                      />
                    </label>
                    <label>
                      最短时间（分钟，必填）
                      <input
                        required
                        type="number"
                        min={1}
                        max={1440}
                        aria-label="最短时间（分钟，必填）"
                        aria-describedby="preferences-time-hint"
                        value={preferences.explicit.min_minutes}
                        onChange={(e) =>
                          setPreferences({
                            ...preferences,
                            explicit: {
                              ...preferences.explicit,
                              min_minutes: Number(e.target.value),
                            },
                          })
                        }
                      />
                      <span className="field-hint" id="preferences-time-hint">
                        每次体验的时间范围，最长不能小于最短。
                      </span>
                    </label>
                    <label>
                      最长时间（分钟，必填）
                      <input
                        required
                        type="number"
                        min={1}
                        max={1440}
                        aria-describedby="preferences-time-hint"
                        value={preferences.explicit.max_minutes}
                        onChange={(e) =>
                          setPreferences({
                            ...preferences,
                            explicit: {
                              ...preferences.explicit,
                              max_minutes: Number(e.target.value),
                            },
                          })
                        }
                      />
                    </label>
                    <label>
                      预算上限（元，可选）
                      <input
                        type="number"
                        min={0}
                        max={100000}
                        step="0.01"
                        aria-label="预算上限（元，可选）"
                        aria-describedby="preferences-budget-hint"
                        value={preferences.explicit.max_budget ?? ""}
                        onChange={(e) =>
                          setPreferences({
                            ...preferences,
                            explicit: {
                              ...preferences.explicit,
                              max_budget: numeric(e.target.value),
                            },
                          })
                        }
                      />
                      <span className="field-hint" id="preferences-budget-hint">
                        留空不额外限制；0 元仅限无需花费的体验。
                      </span>
                    </label>
                    <label>
                      精力偏好（可选）
                      <select
                        aria-label="精力偏好（可选）"
                        aria-describedby="preferences-energy-hint"
                        value={preferences.explicit.energy_level || ""}
                        onChange={(e) =>
                          setPreferences({
                            ...preferences,
                            explicit: {
                              ...preferences.explicit,
                              energy_level: (e.target.value as Energy) || null,
                            },
                          })
                        }
                      >
                        <option value="">未设置（不额外限制）</option>
                        {Object.entries(energyNames).map(([k, v]) => (
                          <option key={k} value={k}>
                            {v}
                          </option>
                        ))}
                      </select>
                      <span className="field-hint" id="preferences-energy-hint">
                        所需精力上限；未设置不额外限制，也不代表低精力。
                      </span>
                    </label>
                    <label className="wide">
                      明确约束（可选）
                      <ListInput
                        label="明确约束（可选）"
                        describedBy="preferences-constraints-hint"
                        value={preferences.explicit.constraints}
                        onChange={(constraints) =>
                          setPreferences({
                            ...preferences,
                            explicit: { ...preferences.explicit, constraints },
                          })
                        }
                        placeholder="仅室内，不购买，不外出"
                      />
                      <span
                        className="field-hint"
                        id="preferences-constraints-hint"
                      >
                        支持“仅室内、不购买、不外出”；其他约束需澄清。
                      </span>
                    </label>
                  </div>
                  <details className="form-help">
                    <summary>查看偏好填写规则</summary>
                    <ul>
                      <li>
                        时间为 1–1440 分钟，预算为 0–100000
                        元；探索时仍需符合偏好时间范围，本次可用时间不足时会要求澄清。
                      </li>
                      <li>
                        本次探索与偏好同时设置时，时间、预算、精力均取更严格的上限；预算均留空时不额外限制。有预算上限时，未知成本无法通过检查。
                      </li>
                      <li>
                        约束请按“仅室内”“不购买”“不外出”原词填写，目前只支持免费的室内文字记录步骤；其他约束尚不能自动验证。
                      </li>
                      <li>
                        兴趣类别最多 30 项，每项不超过 80 字；明确约束最多 20
                        项。列表支持中英文逗号及换行解析，单行框建议用逗号。
                      </li>
                    </ul>
                  </details>
                  <div className="button-row">
                    <button className="primary" disabled={busy}>
                      保存明确偏好
                    </button>
                    <button
                      type="button"
                      className="danger quiet"
                      disabled={busy}
                      onClick={() =>
                        act(async () => {
                          await api("/preferences", "DELETE");
                          setNotice("偏好数据已清空。");
                        })
                      }
                    >
                      删除全部偏好数据
                    </button>
                  </div>
                </form>
              </section>
              <h2 className="spaced-title">来自反馈的候选偏好</h2>
              {!preferences.candidates.length && (
                <p className="muted">
                  暂无候选。体验反馈中明确填写的喜欢，会作为待确认摘要出现在这里。
                </p>
              )}
              {preferences.candidates.map((c) => (
                <section key={c.id} className="panel candidate">
                  <div>
                    <span className="chip">未确认</span>
                    <p>{c.summary}</p>
                    <small>反馈依据：{c.reflection_id}</small>
                  </div>
                  <div className="button-row">
                    <button
                      className="secondary"
                      disabled={busy}
                      onClick={() =>
                        act(async () => {
                          await api(
                            "/preferences/candidates/" +
                              encodeURIComponent(c.id) +
                              "/confirm",
                            "POST",
                          );
                          setNotice("已加入明确兴趣类别，可继续编辑。");
                        })
                      }
                    >
                      确认加入类别
                    </button>
                    <button
                      className="quiet"
                      disabled={busy}
                      onClick={() =>
                        act(async () => {
                          await api(
                            "/preferences/candidates/" +
                              encodeURIComponent(c.id),
                            "DELETE",
                          );
                        })
                      }
                    >
                      删除
                    </button>
                  </div>
                </section>
              ))}
            </>
          )}
        </div>
      </main>
      {selectedStar && (
        <Modal
          returnFocusId={"star-card-" + selectedStar.id}
          returnFocusTo={starOpener.current}
          error={starEditing ? error : undefined}
          title={starEditing ? "编辑兴趣星星" : "星星详情"}
          onClose={() => setSelectedStar(null)}
        >
          <div ref={starContent}>
            {starEditing ? (
              <>
                <StarEditor
                  key={selectedStar.id}
                  initial={
                    Object.fromEntries(
                      Object.entries(selectedStar).filter(
                        ([key]) =>
                          !["id", "created_at", "updated_at"].includes(key),
                      ),
                    ) as unknown as StarInput
                  }
                  disabled={busy}
                  onSave={(v) =>
                    act(async () => {
                      const version = starViewVersion.current;
                      const id = selectedStar.id;
                      const updated = await api<Star>(
                        "/stars/" + encodeURIComponent(id),
                        "PUT",
                        v,
                      );
                      if (updated.id !== id)
                        throw new Error("更新结果尚未确认，请刷新后查看。");
                      setStars((previous) =>
                        previous.map((star) =>
                          star.id === id ? updated : star,
                        ),
                      );
                      if (version === starViewVersion.current)
                        setSelectedStar(updated);
                      setNotice("星星已更新。");
                    })
                  }
                />
                <div className="button-row">
                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={() => {
                      setError("");
                      setStarEditing(false);
                    }}
                  >
                    取消编辑
                  </button>
                  <button
                    className="danger text-button"
                    disabled={busy}
                    onClick={() => {
                      if (
                        window.confirm(
                          "确定删除这颗星星？已被探索引用的星星需保留，可改为归档。",
                        )
                      )
                        act(async () => {
                          const version = starViewVersion.current;
                          await api(
                            "/stars/" + encodeURIComponent(selectedStar.id),
                            "DELETE",
                          );
                          if (version === starViewVersion.current)
                            setSelectedStar(null);
                          setNotice("星星已删除。");
                        });
                    }}
                  >
                    删除这颗星星
                  </button>
                </div>
              </>
            ) : (
              <>
                <StarDetails star={selectedStar} />
                <StarHistory
                  starId={selectedStar.id}
                  onRun={viewRun}
                  onQuest={viewQuest}
                  onResume={(q) => beginExploration(selectedStar.id, q)}
                />
                {selectedStar.status !== "archived" && (
                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={() => {
                      beginExploration(selectedStar.id);
                    }}
                  >
                    从这颗星星探索
                  </button>
                )}

                <button
                  className="primary"
                  data-edit-star
                  disabled={busy}
                  onClick={() => {
                    setError("");
                    setNotice("");
                    setStarEditing(true);
                  }}
                >
                  编辑星星
                </button>
              </>
            )}
          </div>
        </Modal>
      )}
      {editingProposal && (
        <Modal
          error={error}
          title="修改微型探索"
          onClose={() => setEditingProposal(null)}
        >
          <ProposalEditor
            initial={editingProposal.proposal}
            disabled={busy}
            onSave={(v) =>
              act(async () => {
                if (editingProposal.quest) {
                  await api("/quests/" + editingProposal.quest.id, "PUT", v);
                  setEditingProposal(null);
                  setNotice("体验已更新。");
                } else if (editingProposal.run)
                  await decision(
                    editingProposal.run,
                    editingProposal.index || 0,
                    true,
                    v,
                  );
              })
            }
          />
        </Modal>
      )}
      {continuation && (
        <Modal
          title="接着探索"
          onClose={() => {
            if (!busy) setContinuation(null);
          }}
          error={error}
        >
          <p className="field-hint">
            来自运行 {continuation.run_id}。
            {continuation.request_type === "autonomous"
              ? "沿用实际来源，可按需搜索新资料；不会将上次AI解释作为事实。"
              : "沿用原始用户材料，不会将上次AI的解释作为事实，也不会自动寻找新来源。"}
          </p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              act(async () => {
                if (continuation.request_type === "autonomous") {
                  const next = await api<Run>(
                    "/agent/autonomous",
                    "POST",
                    {
                      text: continuationQuestion.trim(),
                      parent_run_id: continuation.run_id,
                      selected_star_id:
                        continuation.state.request.selected_star_id,
                      exploration_mode:
                        continuation.state.request.exploration_mode,
                      exploration_direction:
                        continuation.state.request.exploration_direction,
                      energy_level: continuation.state.request.energy_level,
                      available_minutes:
                        continuation.state.request.available_minutes,
                      budget: continuation.state.request.budget,
                    },
                    crypto.randomUUID(),
                  );
                  setExploreRun(next);
                  setContinuation(null);
                  setPage("explore");
                  return;
                }
                await generate({
                  request_type: "explore",
                  exploration_direction: "knowledge",
                  parent_run_id: continuation.run_id,
                  selected_star_id: continuation.state.request.selected_star_id,
                  exploration_mode: continuation.state.request.exploration_mode,
                  text: continuationQuestion.trim(),
                  available_minutes:
                    continuation.state.request.available_minutes,
                  budget: continuation.state.request.budget,
                  energy_level: continuation.state.request.energy_level,
                });
                setContinuation(null);
                setPage("explore");
              });
            }}
          >
            <label>
              接着想了解什么？
              <textarea
                required
                maxLength={12000}
                value={continuationQuestion}
                onChange={(e) => setContinuationQuestion(e.target.value)}
              />
            </label>
            <p className="field-hint">
              可以修改或放弃。提交后会创建新运行；Live
              模式会请求模型，沿用原运行的时间、预算和精力限制。
            </p>
            <button
              type="submit"
              className="primary"
              disabled={busy || !continuationQuestion.trim()}
            >
              提交接续问题
            </button>
            <button
              type="button"
              className="quiet"
              disabled={busy}
              onClick={() => setContinuation(null)}
            >
              放弃接续
            </button>
          </form>
        </Modal>
      )}
      {guideOpen && (
        <Modal title="星屿怎么使用" onClose={() => setGuideOpen(false)}>
          <UsageGuide mock={mock} />
        </Modal>
      )}
      {feedbackQuest && (
        <Modal
          error={error}
          title="记录这次体验"
          onClose={() => setFeedbackQuest(null)}
        >
          <p>{feedbackQuest.title}</p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              act(async () => {
                await api(
                  "/quests/" + feedbackQuest.id + "/reflections",
                  "POST",
                  {
                    outcome,
                    user_feedback: feedback,
                    liked_aspects: split(liked),
                    disliked_aspects: split(disliked),
                  },
                  crypto.randomUUID(),
                );
                setFeedbackQuest(null);
                setNotice("真实感受已保存。跳过也没关系。");
              });
            }}
          >
            <label>
              这次的结果
              <select
                value={outcome}
                onChange={(e) => setOutcome(e.target.value as typeof outcome)}
              >
                <option value="completed">完成了</option>
                <option value="skipped">这次没有执行</option>
              </select>
            </label>
            <label>
              {outcome === "skipped"
                ? "没有执行的原因（可选）"
                : "感受（可选）"}
              <textarea
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
              />
            </label>
            <label>
              喜欢的方面（可选，最多 20 项，每项不超过 80 字）
              <input
                aria-describedby="feedback-list-hint"
                value={liked}
                onChange={(e) => setLiked(e.target.value)}
              />
            </label>
            <label>
              不喜欢的方面（可选，最多 20 项，每项不超过 80 字）
              <input
                aria-describedby="feedback-list-hint"
                value={disliked}
                onChange={(e) => setDisliked(e.target.value)}
              />
            </label>
            <p className="field-hint" id="feedback-list-hint">
              支持中英文逗号或换行分隔；单行输入建议用逗号。
            </p>
            <p className="muted">
              喜欢的方面会形成候选摘要，不会自动成为用户事实。
            </p>
            <button className="primary" disabled={busy}>
              保存真实反馈
            </button>
          </form>
        </Modal>
      )}
    </div>
  );
}
function UsageGuide({ mock }: { mock: boolean | null }) {
  return (
    <div className="usage-guide">
      <ol>
        <li>
          <strong>收集兴趣：</strong>
          星星是你收藏的兴趣或好奇，先写下一段原始想法。
        </li>
        <li>
          <strong>编辑并确认：</strong>
          整理先生成草稿，检查、修改后确认，才加入正式档案；也可以放下。
        </li>
        <li>
          <strong>微型探索：</strong>
          从未归档的星星和明确偏好出发，寻找小体验；候选需要你接受。
        </li>
        <li>
          <strong>记录真实感受：</strong>
          接受体验后到“体验手记”，记录完成或没有执行的感受。
        </li>
      </ol>
      <p>
        {mock === null
          ? "连接后可查看当前生成模式。"
          : mock
            ? "当前为 Mock 模式：内容由规则模拟生成，不代表真实大模型理解。"
            : "当前为模型模式：整理和候选仍需你检查、确认。"}
      </p>
    </div>
  );
}
function SavedStarNextStep({
  onView,
  onExplore,
  disabled,
}: {
  onView: () => void;
  onExplore: () => void;
  disabled: boolean;
}) {
  return (
    <div className="next-step" role="region" aria-label="保存后的下一步">
      <p>接下来，可以查看星星档案，或从已收藏的兴趣开始微型探索。</p>
      <div className="button-row">
        <button className="secondary" disabled={disabled} onClick={onView}>
          查看这颗星星
        </button>
        <button className="text-button" disabled={disabled} onClick={onExplore}>
          开始微型探索
          <ArrowRight size={16} />
        </button>
      </div>
    </div>
  );
}
function PageTitle({
  eyebrow,
  title,
  text,
}: {
  eyebrow: string;
  title: string;
  text: string;
}) {
  return (
    <div className="page-title">
      <span className="eyebrow">{eyebrow}</span>
      <h1>{title}</h1>
      <p>{text}</p>
    </div>
  );
}
function ResultHeading({
  run,
  onView,
  title = "待确认结果",
}: {
  run: Run;
  onView: () => void;
  title?: string;
}) {
  return (
    <div className="panel-heading">
      <h3>
        <Sparkles size={18} />
        {title}
        <span className="chip">
          {run.mode === "mock" ? "Mock · 规则生成" : "模型生成"}
        </span>
      </h3>
      <button className="text-button" onClick={onView}>
        查看 Agent 足迹
        <ArrowUpRight size={16} />
      </button>
    </div>
  );
}
function Modal({
  title,
  onClose,
  children,
  error,
  returnFocusId,
  returnFocusTo,
}: {
  title: string;
  onClose: () => void;
  children: React.ReactNode;
  error?: string;
  returnFocusId?: string;
  returnFocusTo?: HTMLElement | null;
}) {
  const ref = useRef<HTMLElement>(null);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null;
    ref.current
      ?.querySelector<HTMLElement>("input, textarea, select, button")
      ?.focus();
    return () => {
      const target = returnFocusTo || previous;
      if (target?.isConnected && target !== document.body) target.focus();
      else if (returnFocusId) document.getElementById(returnFocusId)?.focus();
    };
  }, [returnFocusId, returnFocusTo]);
  return (
    <div
      className="modal-backdrop"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <section
        ref={ref}
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onKeyDown={(e) => {
          if (e.key === "Escape") onClose();
          if (e.key === "Tab") {
            const items = Array.from(
              ref.current?.querySelectorAll<HTMLElement>(
                "a[href], button:not(:disabled), input:not(:disabled), textarea:not(:disabled), select:not(:disabled)",
              ) || [],
            );
            if (e.shiftKey && document.activeElement === items[0]) {
              e.preventDefault();
              items.at(-1)?.focus();
            } else if (!e.shiftKey && document.activeElement === items.at(-1)) {
              e.preventDefault();
              items[0]?.focus();
            }
          }
        }}
      >
        <div className="panel-heading">
          <h2>{title}</h2>
          <button className="quiet" aria-label="关闭弹窗" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        {error && (
          <div className="alert" role="alert">
            {error}
          </div>
        )}
        {children}
      </section>
    </div>
  );
}

export function LearningResult({
  run,
  onContinue,
  onReplenish,
}: {
  run: Run;
  onContinue?: (run: Run) => void;
  onReplenish?: (run: Run) => void;
}) {
  const [revealed, setRevealed] = useState(false);
  const card = run.state.learning_card;
  if (!card) {
    const request = run.state.request;
    return onReplenish &&
      run.request_type === "explore" &&
      request?.request_type === "explore" &&
      request.exploration_direction === "knowledge" &&
      ["succeeded", "awaiting_decision", "decided", "failed"].includes(
        run.status,
      ) ? (
      <button
        type="button"
        className="secondary"
        onClick={() => onReplenish(run)}
      >
        补充材料再探索
      </button>
    ) : null;
  }
  if (
    !["user_supplied_unverified", "external_retrieved_unverified"].includes(
      card.source_kind,
    )
  )
    return null;
  return (
    <section
      className="panel learning-card exploration-result"
      aria-label="基于材料的知识微探索"
    >
      <h3>
        {card.source_kind === "external_retrieved_unverified"
          ? "从公开资料中发现"
          : "从材料中发现"}
      </h3>
      <div className="learning-takeaway">
        {card.takeaway
          .split(/\n\s*\n|\n(?=## )/)
          .filter(Boolean)
          .map((part, i) =>
            part.startsWith("## ") ? (
              <div key={i}>
                <h4>{part.slice(3).split("\n")[0]}</h4>
                {part.includes("\n") && (
                  <p>{part.split("\n").slice(1).join("\n")}</p>
                )}
              </div>
            ) : (
              <p key={i}>{part}</p>
            ),
          )}
      </div>
      {run.state.autonomous?.final?.star_ids.length ? (
        <p className="learning-relevance">{card.interest_relevance}</p>
      ) : null}
      {card.discovery && (
        <div className="learning-discovery">
          <p>{card.discovery.question}</p>
          <button
            type="button"
            className="secondary"
            aria-expanded={revealed}
            aria-controls={"discovery-" + run.run_id}
            onClick={() => setRevealed(!revealed)}
          >
            {revealed ? "收起答案" : "揭晓答案"}
          </button>
          <div id={"discovery-" + run.run_id} hidden={!revealed}>
            <p className="learning-reveal" role="status">
              {revealed ? card.discovery.reveal : ""}
            </p>
          </div>
        </div>
      )}
      <div className="learning-extension">
        <h4>还可以好奇</h4>
        <p>{card.follow_up_question}</p>
        {onContinue && !run.state.request?.parent_run_id && (
          <button
            type="button"
            className="secondary"
            onClick={() => onContinue(run)}
          >
            接着探索
          </button>
        )}
      </div>
      <p className="field-hint learning-source">
        来源：{card.source_label || "本次粘贴材料"} ·{" "}
        {card.source_kind === "external_retrieved_unverified"
          ? "联网检索，未经独立核实"
          : "用户提供，未经独立核实"}
      </p>
      {!!run.state.citations?.length && (
        <ul className="learning-source">
          {[...new Set(run.state.citations.map((ref) => ref.source_id))].map(
            (id) => {
              const ref = run.state.citations!.find(
                (ref) => ref.source_id === id,
              )!;
              return (
                <li key={id}>
                  <a href={ref.url} target="_blank" rel="noreferrer">
                    {ref.title}
                  </a>
                  {ref.source_note && <p>{ref.source_note}</p>}
                </li>
              );
            },
          )}
        </ul>
      )}
      <details className="learning-details">
        <summary>查看原文与说明</summary>
        {run.state.citations?.length ? (
          [...new Set(run.state.citations.map((ref) => ref.source_id))].map(
            (id) => {
              const refs = run.state.citations!.filter(
                (ref) => ref.source_id === id,
              );
              return (
                <div key={id}>
                  <h4>{refs[0].title}</h4>
                  <p>
                    {refs[0].text_kind === "search_summary"
                      ? "搜索摘要"
                      : "来源原文节选"}
                    ，与中文解释分开保留。
                  </p>
                  {[...new Set(refs.map((ref) => ref.quote))].map(
                    (quote, i) => (
                      <blockquote key={i}>{quote}</blockquote>
                    ),
                  )}
                </div>
              );
            },
          )
        ) : (
          <>
            <h4>原文依据</h4>
            <blockquote>{card.evidence_quote}</blockquote>
          </>
        )}
        <h4>关键未知与限制</h4>
        <ul>
          {card.uncertainties.map((item, i) => (
            <li key={i}>{item}</li>
          ))}
        </ul>
        <p className="field-hint">
          {card.source_kind === "external_retrieved_unverified"
            ? "来源由搜索服务实际返回，引用与已读文本逐字匹配；可能仅为摘要或节选，不等于全文，也不证明解释或科学事实已核实。"
            : "仅校验引用与所贴原文匹配；不证明解释正确或材料真实。来源名称与URL均为用户填写，产品未自动访问或验证粘贴内容。"}
        </p>
        <p className="field-hint">
          卡片仅随本次运行保存。批准体验不会将卡片存入体验手记。
        </p>
      </details>
    </section>
  );
}
