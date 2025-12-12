import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-inter",
});

export const metadata: Metadata = {
  title: "Aegis AI Gateway | Enterprise AI Security",
  description: "Enterprise-grade AI Security Gateway with hybrid AI architecture. Secure, intelligent, and powerful AI assistant for corporate environments.",
  keywords: ["AI", "Security", "Gateway", "Enterprise", "LLM", "Gemini", "Corporate AI"],
  authors: [{ name: "Aegis AI" }],
  openGraph: {
    title: "Aegis AI Gateway",
    description: "Enterprise AI Security Gateway",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="pt-BR" className="dark">
      <body className={`${inter.variable} font-sans antialiased`}>
        <div className="fixed inset-0 bg-grid opacity-50 pointer-events-none" />
        <div className="relative z-10 min-h-screen">
          {children}
        </div>
      </body>
    </html>
  );
}
