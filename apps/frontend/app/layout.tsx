import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AapdaSetu Voice",
  description: "Voice-first flood incident reporting and coordination.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
