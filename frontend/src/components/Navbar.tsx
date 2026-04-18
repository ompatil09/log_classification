import { Zap } from "lucide-react"

export function Navbar() {
    return (
        <nav className="border-b border-border/40 glass sticky top-0 z-50">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16 items-center">
                    {/* Logo Section */}
                    <div className="flex items-center gap-3">
                        <div className="p-2 bg-primary/10 rounded-xl border border-primary/20">
                            <Zap className="w-5 h-5 text-primary" />
                        </div>
                        <div>
                            <h1 className="text-xl font-bold tracking-tight text-white">Log<span className="text-gradient">Sense</span></h1>
                            <p className="text-[10px] text-muted-foreground uppercase tracking-widest">Intelligent Log Classification</p>
                        </div>
                    </div>

                    {/* Right Badge */}
                    <div className="hidden md:flex items-center">
                        <span className="inline-flex items-center rounded-full border border-primary/30 bg-primary/5 px-3 py-1 text-xs font-medium text-primary shadow-sm hover:bg-primary/10 transition-colors cursor-default">
                            <Zap className="w-3 h-3 mr-1 fill-current" />
                            AI-Powered
                        </span>
                    </div>
                </div>
            </div>
        </nav>
    )
}
