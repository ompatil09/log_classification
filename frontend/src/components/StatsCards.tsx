import { Card, CardContent } from "@/components/ui/card"
import { FileText, Zap, CircleCheck } from "lucide-react"

interface StatsCardsProps {
    fileCount: number
    logCount: number
    accuracy: number
}

export function StatsCards({ fileCount, logCount, accuracy }: StatsCardsProps) {
    return (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
            <StatItem
                icon={<FileText className="w-5 h-5 text-blue-400" />}
                label="Files Processed"
                value={fileCount.toString()}
                subtext="Total uploaded files"
                color="bg-blue-500/10 border-blue-500/20"
            />
            <StatItem
                icon={<Zap className="w-5 h-5 text-amber-400" />}
                label="Logs Classified"
                value={logCount.toLocaleString()}
                subtext="Real-time events detected"
                color="bg-amber-500/10 border-amber-500/20"
            />
            <StatItem
                icon={<CircleCheck className="w-5 h-5 text-emerald-400" />}
                label="AI Accuracy"
                value={`${accuracy}%`}
                subtext="Hybrid Model Performance"
                color="bg-emerald-500/10 border-emerald-500/20"
            />
        </div>
    )
}

function StatItem({ icon, label, value, subtext, color }: any) {
    return (
        <Card className={`glass border hover:border-primary/50 transition-all duration-300 group`}>
            <CardContent className="p-6 flex items-start gap-4">
                <div className={`p-3 rounded-xl ${color} group-hover:scale-110 transition-transform`}>
                    {icon}
                </div>
                <div>
                    <h3 className="text-3xl font-bold mb-1 tracking-tight">{value}</h3>
                    <p className="font-medium text-sm text-muted-foreground mb-1">{label}</p>
                    <p className="text-xs text-muted-foreground/60">{subtext}</p>
                </div>
            </CardContent>
        </Card>
    )
}
