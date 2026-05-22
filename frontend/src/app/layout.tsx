import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'AgentOS — Your AI Analytics Company',
  description: 'Autonomous AI Business Intelligence Operating System',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="bg-dark-900 text-white antialiased overflow-hidden h-screen">
        {children}
      </body>
    </html>
  )
}
