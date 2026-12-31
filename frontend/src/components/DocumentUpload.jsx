import { useRef, useState } from "react";
import {
  FaCheckCircle,
  FaCloudUploadAlt,
  FaExclamationCircle,
  FaFileAlt,
  FaTimes,
} from "react-icons/fa";
import { uploadDocument } from "../services/api";

// Keep in sync with ALLOWED_EXTENSIONS in backend/app/api/documents.py.
const ACCEPTED_EXTENSIONS =
  ".pdf,.docx,.txt,.md,.py,.java,.js,.jsx,.ts,.tsx,.html,.css,.json,.sql";

function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

/**
 * Sidebar card with drag-and-drop file selection, upload progress,
 * and a list of documents indexed during the current session.
 */
function DocumentUpload({ indexedDocs = [], onUploaded }) {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState({ type: "", text: "" });
  const fileInputRef = useRef(null);

  const selectFile = (selected) => {
    if (!selected) return;
    setFile(selected);
    setStatus({ type: "", text: "" });
  };

  const clearFile = () => {
    setFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragging(false);
    selectFile(event.dataTransfer.files?.[0]);
  };

  const handleUpload = async () => {
    if (!file) {
      setStatus({ type: "error", text: "Please select a file first." });
      return;
    }

    try {
      setLoading(true);
      setStatus({ type: "", text: "" });

      const result = await uploadDocument(file);
      const originalName = file.name;

      setStatus({
        type: "success",
        text: `Indexed "${originalName}" (${result.total_chunks} chunks).`,
      });
      onUploaded?.({
        id: result.document_id,
        name: originalName,
        chunks: result.total_chunks,
      });

      clearFile();
    } catch (error) {
      const detail = error.response?.data?.detail;
      setStatus({
        type: "error",
        text:
          typeof detail === "string"
            ? detail
            : "Upload failed. Please try again.",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="kh-card p-3 p-md-4 h-100 d-flex flex-column gap-3">
      <div>
        <h6 className="fw-bold mb-1">Knowledge Base</h6>
        <p className="text-muted small mb-0">
          Upload PDF, Word, Markdown, or code files (max 20 MB).
        </p>
      </div>

      {/* Hidden native input triggered by clicking the dropzone */}
      <input
        ref={fileInputRef}
        type="file"
        className="d-none"
        accept={ACCEPTED_EXTENSIONS}
        onChange={(event) => selectFile(event.target.files?.[0])}
        disabled={loading}
      />

      <div
        role="button"
        tabIndex={0}
        className={`kh-dropzone ${dragging ? "is-dragging" : ""}`}
        onClick={() => !loading && fileInputRef.current?.click()}
        onKeyDown={(event) => {
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            fileInputRef.current?.click();
          }
        }}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <div className="kh-dropzone-icon">
          <FaCloudUploadAlt size={22} />
        </div>
        <div className="fw-semibold small">
          Click to upload <span className="text-muted fw-normal">or drag & drop</span>
        </div>
        <div className="text-muted mt-1" style={{ fontSize: "0.74rem" }}>
          PDF, DOCX, TXT, MD, PY, JS, TS, SQL...
        </div>
      </div>

      {file && (
        <div className="kh-file-chip">
          <div className="d-flex align-items-center gap-2 text-truncate">
            <FaFileAlt className="text-info flex-shrink-0" size={14} />
            <div className="text-truncate">
              <div className="small fw-medium text-truncate">{file.name}</div>
              <div className="text-muted" style={{ fontSize: "0.7rem" }}>
                {formatFileSize(file.size)}
              </div>
            </div>
          </div>
          <button
            type="button"
            className="btn btn-sm btn-link text-muted p-1"
            onClick={clearFile}
            disabled={loading}
            aria-label="Remove file"
          >
            <FaTimes size={13} />
          </button>
        </div>
      )}

      <button
        type="button"
        className="kh-btn-primary w-100"
        onClick={handleUpload}
        disabled={loading || !file}
      >
        {loading ? (
          <>
            <span className="spinner-border spinner-border-sm" role="status" />
            <span>Indexing document...</span>
          </>
        ) : (
          <>
            <FaCloudUploadAlt size={16} />
            <span>Upload & Index</span>
          </>
        )}
      </button>

      {status.text && (
        <div
          className={`d-flex align-items-start gap-2 rounded-3 p-2 small ${
            status.type === "success"
              ? "kh-alert-success"
              : "kh-alert-error"
          }`}
        >
          {status.type === "success" ? (
            <FaCheckCircle className="mt-1 flex-shrink-0" size={13} />
          ) : (
            <FaExclamationCircle className="mt-1 flex-shrink-0" size={13} />
          )}
          <span>{status.text}</span>
        </div>
      )}

      {indexedDocs.length > 0 && (
        <div className="pt-2 border-top mt-auto">
          <div
            className="text-muted fw-semibold mb-2"
            style={{ fontSize: "0.72rem", letterSpacing: "0.04em" }}
          >
            INDEXED THIS SESSION ({indexedDocs.length})
          </div>
          <div className="d-flex flex-column gap-2">
            {indexedDocs.map((doc) => (
              <div key={doc.id} className="kh-doc-item">
                <span className="text-truncate fw-medium">{doc.name}</span>
                <span className="kh-badge flex-shrink-0">
                  {doc.chunks} chunks
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default DocumentUpload;
