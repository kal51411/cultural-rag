import "./globals.css";
import type { Metadata } from "next";
import Navbar from "@/components/Navbar";

export const metadata: Metadata = {
  title: "Cultural-RAG | Indian Socio-Cultural Bias Mitigation Framework",
  description: "A Retrieval-Augmented Framework for Detecting and Mitigating Implicit Socio-Cultural Bias in Large Language Models in the Indian Context",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen flex flex-col font-sans antialiased bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 selection:bg-blue-500 selection:text-white">
        <Navbar />
        <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>
        <footer className="border-t border-slate-200 dark:border-slate-800 py-6 text-center text-xs text-slate-500 dark:text-slate-500">
          <p>
            CULTURAL-RAG Research Prototype • 21st Aavishkar Inter-Collegiate Research Convention (2026–2027)
          </p>
          <p className="mt-1">
            Department of Artificial Intelligence, SIES College of Commerce and Economics (Autonomous) • Category 5 (Engineering & Technology, Level 1 UG)
          </p>
        </footer>
      </body>
    </html>
  );
}
