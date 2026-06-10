import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NLPForge",
  description: "API-first NLP microservices platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-zinc-950 text-zinc-100 antialiased">
        <nav className="border-b border-zinc-800 px-6 py-3 flex items-center gap-6 text-sm">
          <a href="/" className="font-bold text-white tracking-tight">NLPForge</a>
          <a href="/playground" className="text-zinc-400 hover:text-white transition-colors">Playground</a>
          <a href="/dashboard" className="text-zinc-400 hover:text-white transition-colors">Dashboard</a>
          <a href="/docs" className="text-zinc-400 hover:text-white transition-colors">Docs</a>
        </nav>
        <main>{children}</main>
      </body>
    </html>
  );
}
