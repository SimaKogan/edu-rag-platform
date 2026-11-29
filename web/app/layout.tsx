import "./globals.css";

export const metadata = { title: "EduRAG", description: "AI assistant for teachers" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
