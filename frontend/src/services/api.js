import axios from "axios";

// Allow overriding the API base URL via Vite env (e.g. for Docker or staging deploys).
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api";

// Do not force a global Content-Type header here so Axios automatically sets
// `multipart/form-data; boundary=...` for FormData uploads and JSON for objects.
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 180_000,
});

/**
 * Upload a document to the backend for parsing, chunking, embedding, and indexing.
 * @param {File} file - Browser File object selected by the user.
 * @returns {Promise<{document_id: string, filename: string, total_chunks: number, message: string}>}
 */
export const uploadDocument = async (file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post("/documents/upload", formData);
  return response.data;
};

/**
 * Send a question to the hybrid RAG endpoint and receive a complete answer at once.
 * @param {string} question - Natural-language user query.
 * @returns {Promise<{answer: string, sources: Array, usage: Object, metrics: Object}>}
 */
export const askQuestion = async (question) => {
  const response = await api.post("/chat/ask", { question });
  return response.data;
};

/**
 * Stream sources, tokens, and latency metrics incrementally from `/api/chat/stream`.
 * Uses native `fetch` because Axios in browsers does not stream ReadableStream chunks.
 *
 * @param {string} question - Natural-language user query.
 * @param {{
 *   onSources?: (sources: Array) => void,
 *   onToken?: (token: string) => void,
 *   onDone?: (metrics: Object) => void,
 * }} handlers
 */
export const askQuestionStream = async (
  question,
  { onSources, onToken, onDone } = {}
) => {
  const response = await fetch(`${API_BASE_URL}/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok || !response.body) {
    throw new Error(`Streaming request failed (${response.status})`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  const processLine = (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;

    const event = JSON.parse(trimmed);
    if (event.type === "sources") {
      onSources?.(event.sources);
    } else if (event.type === "token") {
      onToken?.(event.content);
    } else if (event.type === "done") {
      onDone?.(event.metrics);
    } else if (event.type === "error") {
      throw new Error(event.detail || "Streaming error");
    }
  };

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    // Keep any incomplete trailing line in the buffer until the next chunk arrives.
    buffer = lines.pop() ?? "";

    for (const line of lines) {
      processLine(line);
    }
  }

  // Flush any remaining complete line after the stream closes.
  if (buffer.trim()) {
    processLine(buffer);
  }
};

export default api;
