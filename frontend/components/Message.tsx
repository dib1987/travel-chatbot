interface MessageProps {
  role: "user" | "assistant";
  content: string;
}

export default function Message({ role, content }: MessageProps) {
  const isUser = role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      {/* Avatar for assistant */}
      {!isUser && (
        <div className="w-8 h-8 rounded-full bg-teal-100 flex items-center justify-center text-sm mr-2 flex-shrink-0 mt-1">
          ✈️
        </div>
      )}

      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
          isUser
            ? "bg-teal-600 text-white rounded-tr-sm"
            : "bg-white text-gray-800 border border-gray-100 shadow-sm rounded-tl-sm"
        }`}
      >
        {content}
      </div>

      {/* Avatar for user */}
      {isUser && (
        <div className="w-8 h-8 rounded-full bg-teal-600 flex items-center justify-center text-sm text-white ml-2 flex-shrink-0 mt-1">
          U
        </div>
      )}
    </div>
  );
}
