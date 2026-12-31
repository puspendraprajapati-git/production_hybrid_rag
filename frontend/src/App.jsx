import { useState } from "react";
import ChatWindow from "./components/ChatWindow";
import DocumentUpload from "./components/DocumentUpload";
import Navbar from "./components/Navbar";

/**
 * Top-level workspace layout coordinating the sticky navbar,
 * document ingestion sidebar, and streaming chat panel.
 */
function App() {
  const [indexedDocs, setIndexedDocs] = useState([]);

  const handleDocumentUploaded = (doc) => {
    setIndexedDocs((prev) => [doc, ...prev]);
  };

  return (
    <>
      <Navbar />

      <main className="kh-workspace">
        <div className="row g-4 align-items-stretch">
          <div className="col-lg-4">
            <DocumentUpload
              indexedDocs={indexedDocs}
              onUploaded={handleDocumentUploaded}
            />
          </div>
          <div className="col-lg-8">
            <ChatWindow />
          </div>
        </div>
      </main>
    </>
  );
}

export default App;
