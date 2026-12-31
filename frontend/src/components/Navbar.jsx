import { FaBrain } from "react-icons/fa";

/**
 * Sticky glassmorphic top navigation bar displaying branding and API status.
 */
function Navbar() {
  return (
    <header className="kh-navbar">
      <div className="container-fluid px-4 py-2 d-flex align-items-center justify-content-between" style={{ maxWidth: 1320 }}>
        <a
          className="kh-brand-link d-flex align-items-center gap-2"
          href="/"
        >
          <span className="kh-brand-icon">
            <FaBrain size={18} />
          </span>
          <span className="fw-bold" style={{ fontSize: "1.05rem", letterSpacing: "-0.02em" }}>
            KnowledgeHub AI
          </span>
          <span className="kh-pill d-none d-sm-inline-block">Hybrid RAG</span>
        </a>

        <div className="d-flex align-items-center gap-2 small text-muted fw-medium">
          <span className="kh-status-dot" />
          <span>Ready</span>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
