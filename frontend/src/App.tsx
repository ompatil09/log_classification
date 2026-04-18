import { useState, useEffect } from "react"
import { Navbar } from "./components/Navbar"
import { UploadSection } from "./components/UploadSection"
import { LiveMonitor } from "./components/LiveMonitor"
import { ViewToggle } from "./components/ViewToggle"
import { StatsCards } from "./components/StatsCards"

function App() {
  const [view, setView] = useState<"batch" | "live">("batch")

  const [stats, setStats] = useState({
    fileCount: 0,
    logCount: 0,
    accuracy: 0
  })

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await fetch("http://127.0.0.1:8000/stats")
        if (response.ok) {
          const data = await response.json()
          setStats(data)
        } else {
          console.error("Failed to fetch stats: Server responded with status", response.status)
        }
      } catch (error) {
        console.error("Failed to fetch stats:", error)
      }
    }

    // Initial fetch
    fetchStats()

    // Poll every 3 seconds
    const interval = setInterval(fetchStats, 3000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />

      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <StatsCards
          fileCount={stats.fileCount}
          logCount={stats.logCount}
          accuracy={stats.accuracy}
        />

        <ViewToggle view={view} setView={setView} />

        {view === "batch" ? (
          <UploadSection />
        ) : (
          <LiveMonitor />
        )}
      </main>
    </div>
  )
}

export default App
