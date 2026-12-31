import { useState } from "react";
import {
  FaBrain,
  FaCheck,
  FaChevronDown,
  FaChevronUp,
  FaCopy,
  FaLayerGroup,
  FaUser,
} from "react-icons/fa";
import SourceCard from "./SourceCard";

/**
 * Renders one chat message with avatar, streaming cursor, copy action,
 * latency chips, and collapsible source citations.
 */
function Message({ message, isStreaming = false }) {
  const isUser = message.role === "user";
  const [showSources, setShowSources] = useState(false);
  const [copied, setCopied] = useState(false);

  const sourceCount = message.sources?.length ?? 0;

  const handleCopy = async () => {
    if (!message.content) return;
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1600);
  };

  return (
    <div className={`kh-msg-row ${isUser ? "is-user" : ""}`}>
      <div className={`kh-avatar ${isUser ? "is-user" : "is-assistant"}`}>
        {isUser ? <FaUser size={13} /> : <FaBrain size={14} />}
      </div>

      <div className={`kh-bubble ${isUser ? "is-user" : "is-assistant"}`}>
        <div className="d-flex align-items-center justify-content-between gap-2 mb-1">
          <span
            className="fw-semibold"
            style={{ fontSize: "0.78rem", opacity: isUser ? 0.9 : 0.72 }}
          >
            {isUser ? "You" : "KnowledgeHub AI"}
          </span>

          {!isUser && message.content && !isStreaming && (
            <button
              type="button"
              className="kh-btn-ghost py-0 px-2"
              onClick={handleCopy}
              title="Copy answer"
            >
              {copied ? <FaCheck size={10} /> : <FaCopy size={10} />}
              <span>{copied ? "Copied" : "Copy"}</span>
            </button>
          )}
        </div>

        {/* Thinking indicator before the first streamed token arrives */}
        {!isUser && !message.content && isStreaming ? (
          <div className="d-flex align-items-center gap-2 py-1 text-muted small">
            <span className="kh-typing">
              <span />
              <span />
              <span />
            </span>
            <span>
              {sourceCount > 0
                ? "Generating answer..."
                : "Searching your documents..."}
            </span>
          </div>
        ) : (
          <div style={{ whiteSpace: "pre-wrap" }}>
            {message.content}
            {isStreaming && <span className="kh-cursor" />}
          </div>
        )}

        {/* Footer metadata: collapsible sources + retrieval/LLM latency */}
        {!isUser && (sourceCount > 0 || message.metrics) && (
          <div className="d-flex flex-wrap align-items-center gap-2 mt-3 pt-2 border-top">
            {sourceCount > 0 && (
              <button
                type="button"
                className="kh-btn-ghost"
                onClick={() => setShowSources((open) => !open)}
              >
                <FaLayerGroup size={11} />
                <span>
                  {sourceCount} {sourceCount === 1 ? "Source" : "Sources"}
                </span>
                {showSources ? (
                  <FaChevronUp size={10} />
                ) : (
                  <FaChevronDown size={10} />
                )}
              </button>
            )}

            {message.metrics && (
              <>
                <span className="kh-metric-chip">
                  Retrieval {message.metrics.retrieval_latency_ms} ms
                </span>
                <span className="kh-metric-chip">
                  LLM {message.metrics.llm_latency_ms} ms
                </span>
                <span className="kh-metric-chip fw-medium">
                  Total {message.metrics.total_latency_ms} ms
                </span>
              </>
            )}
          </div>
        )}

        {!isUser && showSources && sourceCount > 0 && (
          <div className="mt-2">
            {message.sources.map((source) => (
              <SourceCard key={source.chunk_id} source={source} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default Message;
