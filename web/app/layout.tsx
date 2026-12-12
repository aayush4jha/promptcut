import type { Metadata } from "next";
import { Toaster } from "sonner";
import "./globals.css";

export const metadata: Metadata = {
  title: "Promptcut — AI ad campaigns in 5 days",
  description:
    "Prompt-driven AI video editor for D2C brands. Produce ad campaigns that beat agencies in 5 days for a tenth of the price.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-bg text-ink antialiased">
        {children}
        <Toaster
          theme="dark"
          position="bottom-right"
          toastOptions={{
            style: {
              background: "#111114",
              border: "1px solid #1C1C21",
              color: "#F5F5F7",
            },
          }}
        />
      </body>
    </html>
  );
}
