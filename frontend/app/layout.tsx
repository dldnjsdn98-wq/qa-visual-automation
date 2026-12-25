import type { Metadata, Viewport } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: "Game QA Workspace",
  description: "Game Multilingual QA Visual Automation System",
};
export const viewport: Viewport = {
  themeColor: "#f5f7fa",
};
export default function RootLayout({ children }: Readonly<{children: React.ReactNode}>) {
  return <html lang="ko"><body>{children}</body></html>;
}

