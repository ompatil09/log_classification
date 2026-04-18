import { useState, useRef, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Play, Pause, Info, Activity, Filter, Wifi, WifiOff } from "lucide-react"

interface LogEntry {
    timestamp: string
    log_message: string
    log_category: string
    classification_method: string
    confidence_score?: number
    source?: string
    level?: string
}

export function LiveMonitor() {
    const [isConnected, setIsConnected] = useState(false)
    const [logs, setLogs] = useState<LogEntry[]>([])
    const [projectFilter, setProjectFilter] = useState("")
    const wsRef = useRef<WebSocket | null>(null)

    useEffect(() => {
        // Auto-connect on mount
        connectWebSocket()
        return () => {
            wsRef.current?.close()
        }
    }, [])

    const connectWebSocket = () => {
        console.log("Attempting to connect to WebSocket...")
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            console.log("WebSocket already open.")
            return
        }

        try {
            const ws = new WebSocket("ws://127.0.0.1:8000/logs/realtime/stream")

            ws.onopen = () => {
                console.log("WebSocket Connected!")
                setIsConnected(true)
            }

            ws.onmessage = (event) => {
                const data = JSON.parse(event.data)
                console.log("Received log:", data)
                setLogs((prev) => [data, ...prev].slice(0, 50))
            }

            ws.onclose = () => {
                console.log("WebSocket Disconnected")
                setIsConnected(false)
            }

            ws.onerror = (error) => {
                console.error("WebSocket Error:", error)
                setIsConnected(false)
            }

            wsRef.current = ws
        } catch (e) {
            console.error("Connection failed:", e)
            setIsConnected(false)
        }
    }

    const toggleConnection = () => {
        console.log("Toggle clicked. Current status:", isConnected)
        if (isConnected) {
            wsRef.current?.close()
            setIsConnected(false)
        } else {
            connectWebSocket()
        }
    }

    const getLevelStyle = (level: string) => {
        if (level === "ANOMALY") return { classes: "text-purple-400 border-purple-500/50 bg-purple-900/10", icon: "🚨" }
        if (level === "ERROR") return { classes: "text-red-400 border-red-500/50 bg-red-900/10", icon: "❌" }
        if (level === "WARNING") return { classes: "text-yellow-400 border-yellow-500/50 bg-yellow-900/10", icon: "⚠️" }
        return { classes: "text-green-400 border-green-500/50 bg-green-900/10", icon: "ℹ️" }
    }

    const filteredLogs = projectFilter
        ? logs.filter(log => log.source?.toLowerCase().includes(projectFilter.toLowerCase()))
        : logs

    return (
        <Card className="h-[600px] flex flex-col relative overflow-hidden glass border-primary/20">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-primary to-transparent opacity-50" />

            <CardHeader className="flex flex-row items-center justify-between pb-4 border-b border-border/40">
                <CardTitle className="flex items-center gap-2">
                    <Activity className={`w-5 h-5 text-primary ${isConnected ? "animate-pulse" : ""}`} />
                    Live Log Monitor
                    {isConnected ? (
                        <span className="flex items-center text-[10px] text-green-400 bg-green-900/20 px-2 py-0.5 rounded-full border border-green-500/30">
                            <Wifi className="w-3 h-3 mr-1" /> Online
                        </span>
                    ) : (
                        <span className="flex items-center text-[10px] text-muted-foreground bg-secondary px-2 py-0.5 rounded-full">
                            <WifiOff className="w-3 h-3 mr-1" /> Offline
                        </span>
                    )}
                </CardTitle>
                <div className="flex gap-2">
                    <div className="relative">
                        <Filter className="absolute left-2.5 top-2.5 w-3 h-3 text-muted-foreground" />
                        <Input
                            placeholder="Filter by Project..."
                            value={projectFilter}
                            onChange={(e) => setProjectFilter(e.target.value)}
                            className="w-40 h-8 text-xs bg-background/50 pl-8"
                        />
                    </div>
                    <Button
                        size="sm"
                        variant={isConnected ? "outline" : "glow"}
                        onClick={toggleConnection}
                        className={isConnected ? "border-red-500/50 text-red-400 hover:bg-red-950/50" : ""}
                    >
                        {isConnected ? <Pause className="w-4 h-4 mr-1" /> : <Play className="w-4 h-4 mr-1" />}
                        {isConnected ? "Pause" : "Connect"}
                    </Button>
                </div>
            </CardHeader>

            <CardContent className="flex-1 overflow-auto space-y-2 p-4 custom-scrollbar">
                <AnimatePresence initial={false}>
                    {filteredLogs.map((log, index) => (
                        <motion.div
                            key={index}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0 }}
                            transition={{ duration: 0.2 }}
                            className={`p-3 rounded-lg border text-sm font-mono flex flex-col gap-1 ${getLevelStyle(log.level || 'INFO').classes}`}
                        >
                            <div className="flex justify-between items-center opacity-70 text-xs text-muted-foreground/80">
                                <div className="flex items-center gap-2">
                                    <span className="text-foreground/90 font-semibold">{log.source || "System"}</span>
                                    <span>•</span>
                                    <span>{log.timestamp ? new Date(log.timestamp).toLocaleTimeString() : new Date().toLocaleTimeString()}</span>
                                </div>
                                <span className="uppercase tracking-wider text-[10px] border border-current px-1.5 py-0.5 rounded">
                                    {log.classification_method}
                                </span>
                            </div>
                            <div className="font-semibold">{log.log_message}</div>
                            <div className="text-xs font-bold opacity-90 flex items-center gap-1">
                                <span>{getLevelStyle(log.level || 'INFO').icon} {log.level || 'INFO'}</span> 
                                <span className="font-normal opacity-70">({log.log_category})</span>
                            </div>
                        </motion.div>
                    ))}
                    {filteredLogs.length === 0 && (
                        <div className="h-full flex flex-col items-center justify-center text-muted-foreground opacity-50">
                            <Info className="w-12 h-12 mb-2" />
                            <p>{isConnected ? "Waiting for incoming logs..." : "Connection paused"}</p>
                            <p className="text-xs mt-1">
                                {projectFilter ? `No logs found for "${projectFilter}"` : "Active integrations will appear here"}
                            </p>
                        </div>
                    )}
                </AnimatePresence>
            </CardContent>
        </Card>
    )
}
