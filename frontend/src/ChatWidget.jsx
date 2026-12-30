import { useEffect, useRef, useState } from "react";

const QUICK_PROMPTS = [
  "Why was this flagged?",
  "I clicked the link!",
  "I sent money via UPI",
  "How to report (1930)",
];

function renderInlineFormatting(line) {
  const tokens = line.split(/(\*\*[^*]+\*\*|\*[^*]+\*)/g);
  return tokens.map((token, i) => {
    if (token.startsWith("**") && token.endsWith("**")) {
      return <strong key={i}>{token.slice(2, -2)}</strong>;
    }
    if (token.startsWith("*") && token.endsWith("*")) {
      return <em key={i}>{token.slice(1, -1)}</em>;
    }
    return <span key={i}>{token}</span>;
  });
}

function FormattedMessage({ text }) {
  const lines = text.split("\n").filter((line) => line.trim() !== "");
  return (
    <div style={{ textAlign: "left", lineHeight: 1.45 }}>
      {lines.map((rawLine, idx) => {
        const trimmed = rawLine.trim();
        const isBullet = /^(\*|-|•)\s+/.test(trimmed);
        const cleanLine = isBullet
          ? trimmed.replace(/^(\*|-|•)\s+/, "")
          : trimmed;

        return (
          <div
            key={idx}
            style={{
              display: isBullet ? "flex" : "block",
              gap: isBullet ? "6px" : undefined,
              marginBottom: idx < lines.length - 1 ? "6px" : 0,
            }}
          >
            {isBullet && <span>•</span>}
            <span>{renderInlineFormatting(cleanLine)}</span>
          </div>
        );
      })}
    </div>
  );
}

export default function ChatWidget({ result, apiBase }) {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [slowNotice, setSlowNotice] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: "bot",
      text: "Hi! I'm Sentra's Safety Assistant. Ask me about your scan result or what to do if you've been targeted.",
    },
  ]);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending, open]);

  const sendMessage = async (text) => {
    const trimmed = text.trim();
    if (!trimmed || sending) return;

    const recentHistory = messages.slice(-6);
    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
    setInput("");
    setSending(true);
    setSlowNotice(false);

    const slowTimer = setTimeout(() => setSlowNotice(true), 4000);

    try {
      const res = await fetch(`${apiBase}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: trimmed,
          context: result || null,
          history: recentHistory,
        }),
      });
      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: data.reply || "Sorry, I couldn't process that." },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "bot", text: "Cannot reach Sentra backend right now. Please try again." },
      ]);
    } finally {
      clearTimeout(slowTimer);
      setSlowNotice(false);
      setSending(false);
    }
  };

  return (
    <div className="chat-widget">
      {open && (
        <div className="chat-window">
          <div className="chat-header">
            <span>🛡️ Sentra Safety Assistant</span>
            <button type="button" className="chat-close" onClick={() => setOpen(false)}>
              ✕
            </button>
          </div>

          <div className="chat-messages">
            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`chat-bubble ${m.role}`}
                style={{ textAlign: "left" }}
              >
                {m.role === "bot" ? <FormattedMessage text={m.text} /> : m.text}
              </div>
            ))}
            {sending && (
              <div className="chat-bubble bot" style={{ textAlign: "left" }}>
                {slowNotice ? "Waking up Sentra's AI server, hang tight..." : "Typing..."}
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="chat-quick">
            {QUICK_PROMPTS.map((q) => (
              <button
                key={q}
                type="button"
                className="quick-chip"
                onClick={() => sendMessage(q)}
              >
                {q}
              </button>
            ))}
          </div>

          <form
            className="chat-input-row"
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
          >
            <input
              type="text"
              placeholder="Ask in English or Manglish..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
            />
            <button type="submit" disabled={sending}>
              Send
            </button>
          </form>
        </div>
      )}

      <button
        type="button"
        className="chat-fab"
        onClick={() => setOpen((prev) => !prev)}
      >
        {open ? "✕" : "💬 Ask Sentra"}
      </button>
    </div>
  );
}