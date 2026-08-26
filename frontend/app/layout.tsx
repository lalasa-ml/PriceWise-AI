import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PriceWise AI — Smart Pricing for Small Businesses",
  description: "AI-powered pricing recommendations for small business owners",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}