import { motion } from "framer-motion"
import { FileText, Activity } from "lucide-react"

interface ViewToggleProps {
    view: "batch" | "live"
    setView: (view: "batch" | "live") => void
}

export function ViewToggle({ view, setView }: ViewToggleProps) {
    return (
        <div className="flex justify-center mb-12">
            <div className="bg-secondary/50 p-1 rounded-xl flex items-center relative border border-border/50">

                {/* Sliding Background */}
                <motion.div
                    className="absolute top-1 bottom-1 w-[160px] bg-background rounded-lg shadow-sm border border-border"
                    initial={false}
                    animate={{ x: view === "batch" ? 0 : 160 }}
                    transition={{ type: "spring", stiffness: 400, damping: 30 }}
                />

                <button
                    onClick={() => setView("batch")}
                    className={`relative z-10 w-[160px] py-3 text-sm font-medium transition-colors flex items-center justify-center gap-2 rounded-lg 
            ${view === "batch" ? "text-primary" : "text-muted-foreground hover:text-foreground"}`}
                >
                    <FileText className="w-4 h-4" />
                    File Processing
                </button>

                <button
                    onClick={() => setView("live")}
                    className={`relative z-10 w-[160px] py-3 text-sm font-medium transition-colors flex items-center justify-center gap-2 rounded-lg
            ${view === "live" ? "text-primary" : "text-muted-foreground hover:text-foreground"}`}
                >
                    <Activity className="w-4 h-4" />
                    Real-Time
                </button>
            </div>
        </div>
    )
}
