import { FaFileAlt } from "react-icons/fa";

/**
 * Displays a single retrieved source chunk cited by the assistant's answer.
 * @param {{ source: { citation_number: number, page_number: number|null, content: string, document_id: string, rerank_score?: number } }} props
 */
function SourceCard({ source }) {
  const hasScore = typeof source.rerank_score === "number";

  return (
    <div className="kh-source-card">
      <div className="d-flex justify-content-between align-items-center gap-2 mb-2">
        <span className="kh-pill">Source [{source.citation_number}]</span>
        <div className="d-flex gap-2 align-items-center">
          {hasScore && (
            <span className="kh-badge">
              Score {source.rerank_score.toFixed(2)}
            </span>
          )}
          <span className="kh-badge">
            Page {source.page_number ?? "N/A"}
          </span>
        </div>
      </div>

      <p className="kh-source-content mb-2">{source.content}</p>

      <div className="d-flex align-items-center gap-1 text-muted" style={{ fontSize: "0.72rem" }}>
        <FaFileAlt size={11} />
        <span className="text-truncate">{source.document_id}</span>
      </div>
    </div>
  );
}

export default SourceCard;
