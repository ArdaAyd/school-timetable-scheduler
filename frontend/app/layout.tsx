import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Ders Programı",
  description: "Otomatik okul ders programı oluşturucu",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="tr">
      <body>{children}</body>
    </html>
  );
}
