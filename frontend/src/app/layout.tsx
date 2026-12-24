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
      <body className="min-h-screen bg-zinc-950 text-zinc-50 antialiased selection:bg-zinc-200 selection:text-zinc-950">
        {children}
      </body>
    </html>
  );
}
