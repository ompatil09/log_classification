import { motion } from "framer-motion"

export function Hero() {
    return (
        <div className="mb-12 text-center relative">
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[300px] bg-primary/20 blur-[100px] rounded-full -z-10" />

            <motion.h1
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="text-5xl md:text-7xl font-bold tracking-tight mb-4"
            >
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-white to-white/70">
                    LogAI
                </span>{" "}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary to-purple-400 glow-text">
                    Sentinel
                </span>
            </motion.h1>

            <motion.p
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
                className="text-lg text-muted-foreground max-w-2xl mx-auto"
            >
                Enterprise-grade log classification powered by Hybrid Intelligence (`BERT` + `Regex` + `LLM`).
                Monitor threats in real-time or process historical archives instantly.
            </motion.p>
        </div>
    )
}
