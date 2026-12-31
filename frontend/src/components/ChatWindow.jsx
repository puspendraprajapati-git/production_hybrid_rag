import { useEffect, useRef, useState } from "react";
import { FaBrain, FaPaperPlane, FaTrashAlt } from "react-icons/fa";
import { askQuestionStream } from "../services/api";
import Message from "./Message";

const SUGGESTED_QUESTIONS = [
  "Summarize the main topics in my documents",
  "What are the key takeaways?",
  "Explain the core architecture step by step",
];

/**
 * Main conversational interface with real-time token streaming,
 * prompt suggestions, collapsible citations, and smooth auto-scroll.
 */
function ChatWindow() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const updateLastAssistantMessage = (updater) => {
    setMessages((prev) => {
      if (prev.length === 0) return prev;
      const updated = [...prev];
      const lastIndex = updated.length - 1;
      updated[lastIndex] = updater(updated[lastIndex]);
      return updated;
    });
  };

  const sendQuestion = async (rawQuestion) => {
    const trimmed = rawQuestion.trim();
    if (!trimmed || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: trimmed },
      { role: "assistant", content: "", sources: [] },
    ]);
    setQuestion("");
    setLoading(true);

    try {
      await askQuestionStream(trimmed, {
        onSources: (sources) => {
          updateLastAssistantMessage((msg) => ({ ...msg, sources }));
        },
        onToken: (token) => {
          updateLastAssistantMessage((msg) => ({
            ...msg,
            content: msg.content + token,
          }));
        },
        onDone: (metrics) => {
          updateLastAssistantMessage((msg) => ({ ...msg, metrics }));
        },
      });
    } catch (error) {
      updateLastAssistantMessage((msg) => ({
        ...msg,
        content:
          msg.content ||
          error.message ||
          "Something went wrong. Please try again.",
      }));
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendQuestion(question);
    }
  };

  const handleClearChat = () => {
    if (!loading) setMessages([]);
  };

  return (
    <div className="kh-card kh-chat-card">
      <div className="kh-card-header">
        <div>
          <h6 className="fw-bold mb-0">Ask Your Documents</h6>
          <span className="text-muted" style={{ fontSize: "0.76rem" }}>
            Answers are grounded in your uploaded files with live citations
          </span>
        </div>

        {messages.length > 0 && (
          <button
            type="button"
            className="kh-btn-ghost"
            onClick={handleClearChat}
            disabled={loading}
          >
            <FaTrashAlt size={11} />
            <span>New chat</span>
          </button>
        )}
      </div>

      <div className="kh-chat-messages">
        {messages.length === 0 ? (
          <div className="kh-empty-state">
            <div className="kh-empty-icon">
              <FaBrain size={24} />
            </div>
            <h5 className="fw-bold mb-2">What would you like to know?</h5>
            <p className="text-muted small mb-4">
              Upload a document on the left, then ask anything. Hybrid vector +
              keyword search retrieves the best passages and streams a cited answer.
            </p>
            <div className="d-flex flex-wrap justify-content-center gap-2">
              {SUGGESTED_QUESTIONS.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  className="kh-suggestion"
                  onClick={() => sendQuestion(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((message, index) => (
            <Message
              key={index}
              message={message}
              isStreaming={
                loading &&
                index === messages.length - 1 &&
                message.role === "assistant"
              }
            />
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="kh-composer-wrap">
        <div className="kh-composer">
          <input
            placeholder="Ask a question about your documents..."
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            onKeyDown={handleKeyDown}
            disabled={loading}
          />
          <button
            type="button"
            className="kh-btn-primary kh-send-btn"
            onClick={() => sendQuestion(question)}
            disabled={loading || !question.trim()}
            aria-label="Send question"
          >
            <FaPaperPlane size={14} />
          </button>
        </div>
        <div
          className="text-center text-muted mt-2"
          style={{ fontSize: "0.7rem" }}
        >
          Press <kbd className="kh-kbd">Enter</kbd> to
          send · Sources are linked below each answer
        </div>
      </div>
    </div>
  );
}

export default ChatWindow;
