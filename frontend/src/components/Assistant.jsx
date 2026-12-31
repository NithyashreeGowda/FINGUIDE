import { useEffect, useRef, useState } from "react";
import {
  ArrowUp,
  CheckCircle2,
  AlertTriangle,
} from "lucide-react";
import MyProfile from "./MyProfile";
import {
  addMessage,
  createConversation,
  getConversation,
  evaluateDecision,
} from "../api";

const SUGGESTED_QUERIES = [
  "Why was this recommended?",
  "What are the risks?",
  "Explain my risk profile",
  "What is diversification?",
];

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

export default function Assistant({ user, profileData, onProfileUpdated, openConvId }) {
  const [query, setQuery] = useState("");
  const [company, setCompany] = useState("");
  const [financialYear, setFinancialYear] = useState("");
  const [messages, setMessages] = useState([]);
  const [editing, setEditing] = useState(false);
  const [notice, setNotice] = useState("");
  const [convId, setConvId] = useState(openConvId || null);

  const [decisionResult, setDecisionResult] = useState(null);
  const [decisionLoading, setDecisionLoading] = useState(false);
  const [decisionError, setDecisionError] = useState("");

  const chatEndRef = useRef(null);

  const { profile, context } = profileData;
  const ready = context.status === "READY";
  const firstName = user.name.split(" ")[0];

  const openEditor = () => setEditing(true);

  // opened from History: load that saved conversation
  useEffect(() => {
    if (!openConvId) return;


    getConversation(openConvId)
      .then((c) =>
        setMessages(
          c.messages.map((m) => ({
            type: m.role === "user" ? "user" : "assistant",
            text: m.text,
          }))
        )
      )
      .catch(() => {
        // Keep the current screen if loading the conversation fails.
});
  }, [openConvId]);

  // keep the newest message in view
  useEffect(() => {
    if (messages.length) {
      chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);

  const handleAsk = async (text = query) => {
    const question = text.trim();
    if (!question) return;

    setMessages((prev) => [...prev, { type: "user", text: question }]);
    setQuery("");

    // save to the database (first question creates the conversation)
    try {
      if (!convId) {
        const created = await createConversation({ role: "user", text: question });
        setConvId(created.id);
      } else {
        await addMessage(convId, { role: "user", text: question });
      }
    } catch {
      /* chat still works if saving fails */
    }
  };
     const runDecisionCheck = async () => {
  setDecisionLoading(true);
  setDecisionError("");
  setDecisionResult(null);

  try {
    const result = await evaluateDecision(
      query.trim() || "Evaluate my financial decision readiness",
      {
    ...(company.trim() ? { company: company.trim() } : {}),
    ...(financialYear.trim()
      ? { financial_year: financialYear.trim() }
      : {}),
  }
    );
    setDecisionResult(result);
  } catch (error) {
    setDecisionError(
      error.message || "Could not evaluate decision readiness."
    );
  } finally {
    setDecisionLoading(false);
  }
};
  /* EDIT PROFILE â€” opens inside the Assistant */
  if (editing) {
    return (
      <div className="assistant-page">
        <MyProfile
          initial={profile}
          onBack={() => setEditing(false)}
          onSaved={(data) => {
            onProfileUpdated(data);
            setEditing(false);
            setNotice("Financial profile updated successfully.");
            setTimeout(() => setNotice(""), 3000);
          }}
        />
      </div>
    );
  }

  return (
    <div className="assistant-page">

      {notice && <div className="st-notice success">{notice}</div>}

      {/* TITLE + GREETING BOX + RECOMMENDATION */}
      <div className={`assistant-welcome ${messages.length > 0 ? "has-chat" : ""}`}>


        <div className="assistant-greeting">
          <h2>{greeting()}, {firstName}</h2>

          <div className="assistant-profile-status">
            <span className={`profile-status-text ${ready ? "" : "warn"}`}>
              {ready ? <CheckCircle2 size={15} /> : <AlertTriangle size={15} />}
              {ready
                ? "Financial context complete"
                : context.status === "CONFLICTING_CONTEXT"
                ? "Context needs review"
                : "More information needed"}
            </span>

            {ready && (
              <button type="button" className="btn-outline" onClick={openEditor}>
                Edit profile
              </button>
            )}
          </div>
        </div>

        {!ready ? (
          <div className="assistant-profile-prompt">
            <div className="assistant-prompt-title">
              {context.status === "CONFLICTING_CONTEXT"
                ? "Review your financial profile"
                : "Complete your financial profile"}
            </div>

            <p>
              {context.status === "CONFLICTING_CONTEXT"
                ? "Recommendations are paused until you review:"
                : context.message}
            </p>

            {context.status === "CONFLICTING_CONTEXT" && (
              <ul className="assistant-prompt-issues">
                {context.conflicts.map((c) => (
                  <li key={c.code}>{c.message}</li>
                ))}
              </ul>
            )}

            <button type="button" onClick={openEditor}>
              Edit Financial Profile
            </button>
          </div>
        ) : (
          <div className="assistant-recommendation">
  <div className="assistant-rec-header">
    <div>
      <div className="assistant-rec-label">DECISION ENGINE</div>
      <h2>Decision Readiness</h2>
    </div>
  </div>

  <p>
    Evaluate whether your financial decision has passed the required
    validation checks. A complete profile alone does not approve
    an investment recommendation.
  </p>

  <div className="decision-inputs">
  <label htmlFor="decision-company">Company (optional)</label>
  <input
    id="decision-company"
    type="text"
    value={company}
    placeholder="e.g. Tata Consultancy Services"
    onChange={(e) => setCompany(e.target.value)}
  />

  <label htmlFor="decision-financial-year">Financial Year (optional)</label>
  <input
    id="decision-financial-year"
    type="text"
    value={financialYear}
    placeholder="e.g. 2025-26"
    onChange={(e) => setFinancialYear(e.target.value)}
  />
</div>

<button
  type="button"
  onClick={runDecisionCheck}
  disabled={decisionLoading}
>
  {decisionLoading ? "Checking..." : "Evaluate Decision Readiness"}
</button>

{decisionError && <p role="alert">{decisionError}</p>}

{decisionResult && (
  <div className="assistant-rec-section">
    <h3>Status: {decisionResult.decision?.status || "UNKNOWN"}</h3>

    {typeof decisionResult.decision?.readiness_score === "number" && (
      <p>
        Readiness score: {decisionResult.decision.readiness_score.toFixed(1)} / 100
      </p>
    )}

    {decisionResult.decision?.reasons?.length > 0 && (
      <>
        <h4>Reasons</h4>
        <ul>
          {decisionResult.decision.reasons.map((reason, index) => (
            <li key={index}>
              {typeof reason === "string" ? reason : reason.message || JSON.stringify(reason)}
            </li>
          ))}
        </ul>
      </>
    )}

    <p>
      {decisionResult.message || "Evaluation completed. No recommendation was generated."}
    </p>

    {decisionResult.decision?.allow_llm !== true && (
      <p>Recommendation generation remains blocked until all required checks pass.</p>
    )}

    {decisionResult.decision?.allow_llm === true && (
      <p>Decision gates passed. Recommendation generation may proceed through the approved backend flow.</p>
    )}
  </div>
)}
</div>
        )}

      </div>

      {/* SUGGESTIONS (before chatting) OR CHAT (below the recommendation) */}
      {messages.length === 0 ? (
        <div className="assistant-suggestions">
          <div className="assistant-suggestions-title">Suggested Queries</div>

          <div className="assistant-query-list">
            {SUGGESTED_QUERIES.map((question) => (
              <button key={question} onClick={() => handleAsk(question)}>
                {question}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <div className="assistant-chat">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`assistant-message ${
                message.type === "user"
                  ? "assistant-user-message"
                  : "assistant-ai-message"
              }`}
            >
              {message.type === "user" && (
                <div className="assistant-message-label">You</div>
              )}

              <div className="assistant-message-text">{message.text}</div>
            </div>
          ))}

          <div ref={chatEndRef} />
        </div>
      )}

      {/* INPUT */}
      <div
        className={`assistant-input-wrapper ${
          messages.length > 0 ? "assistant-input-chat-mode" : ""
        }`}
      >
        <input
          type="text"
          value={query}
          placeholder="Ask anything about finance..."
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") handleAsk();
          }}
        />

        <button onClick={() => handleAsk()} aria-label="Send question">
          <ArrowUp size={17} />
        </button>
      </div>

      <div className="assistant-disclaimer">
        FinGuide can make mistakes. Please verify important information. © 2026 FinGuide
      </div>

    </div>
  );
}
