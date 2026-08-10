import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Free Travel Assistant",
  description: "Ask anything about traveling for free or on a budget.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-gray-50 text-gray-900 min-h-screen antialiased">
        {children}
      </body>
    </html>
  );
}
