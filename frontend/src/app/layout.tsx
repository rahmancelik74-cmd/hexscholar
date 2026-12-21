import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "HexScholar — Multi-Agent Academic Research & Methodology Synthesis",
  description:
    "SE421 Prompt Engineering Final Project: 3-Agent Task Chaining pipeline with [M -> D -> R] shorthand, Few-Shot extraction, 4-column comparative synthesis, and IEEE CoT safety auditing.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-slate-950 text-slate-100 antialiased selection:bg-indigo-500/30 selection:text-indigo-200">
        {children}
      </body>
    </html>
  );
}
