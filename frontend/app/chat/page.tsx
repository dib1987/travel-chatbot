"use client";
import { useState } from "react";
import Link from "next/link";
import ChatWindow, { ChatMessage } from "@/components/ChatWindow";
import ChatInput from "@/components/ChatInput";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);

  async function handleSend(userMessage: string) {
    // Add user message immediately
    const newMessages: ChatMessage[] = [
      ...messages,
      { role: "user", content: userMessage },
    ];
    setMessages(newMessages);
    setIsStreaming(true);

    // Prepare history for the API (exclude the current message)
    const history = messages.map((m) => ({ role: m.role, content: m.content }));

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage, history }),
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const reader = response.body!.getReader();
      const decoder = new TextDecoder();
      let assistantText = "";

      // Add an empty assistant message to start streaming into
      setMessages([...newMessages, { role: "assistant", content: "" }]);

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const raw = decoder.decode(value, { stream: true });

        // Each SSE line looks like: "data: {...}\n\n"
        for (const line of raw.split("\n")) {
          const trimmed = line.trim();
          if (!trimmed.startsWith("data:")) continue;
          const payload = trimmed.slice(5).trim();
          if (payload === "[DONE]") break;

          try {
            const { text, error } = JSON.parse(payload);
            if (error) throw new Error(error);
            if (text) {
              assistantText += text;
              setMessages([
                ...newMessages,
                { role: "assistant", content: assistantText },
              ]);
            }
          } catch {
            // Ignore malformed chunks
          }
        }
      }
    } catch (err) {
      const errorMsg =
        err instanceof Error ? err.message : "Something went wrong.";
      setMessages([
        ...newMessages,
        {
          role: "assistant",
          content: `Sorry, I ran into an error: ${errorMsg}. Please make sure the backend is running.`,
        },
      ]);
    } finally {
      setIsStreaming(false);
    }
  }

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-4 py-3 flex items-center gap-3">
        <Link href="/" className="text-gray-400 hover:text-gray-600 text-sm">
          ← Home
        </Link>
        <div className="flex items-center gap-2">
          <span className="text-xl">✈️</span>
          <span className="font-semibold text-gray-800">Free Travel Assistant</span>
        </div>
        {isStreaming && (
          <span className="ml-auto text-xs text-teal-500 font-medium">
            Thinking...
          </span>
        )}
      </header>

      {/* Chat area */}
      <div className="flex-1 flex flex-col max-w-3xl w-full mx-auto">
        <ChatWindow messages={messages} isStreaming={isStreaming} />
        <ChatInput onSend={handleSend} disabled={isStreaming} />
      </div>
    </div>
  );
}
