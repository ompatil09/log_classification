import { useState } from "react"
import { motion } from "framer-motion"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { CloudUpload, FileText, Check, Loader2, AlertCircle } from "lucide-react"

export function UploadSection() {
    const [file, setFile] = useState<File | null>(null)
    const [isUploading, setIsUploading] = useState(false)
    const [resultId, setResultId] = useState<string | null>(null)
    const [processedCount, setProcessedCount] = useState<number>(0)
    const [error, setError] = useState<string | null>(null)

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0])
            setResultId(null)
            setProcessedCount(0)
            setError(null)
        }
    }

    const handleUpload = async () => {
        if (!file) return
        setIsUploading(true)
        setResultId(null)
        setError(null)

        const formData = new FormData()
        formData.append("file", file)

        try {
            console.log("Uploading file to backend...")
            const response = await fetch("http://127.0.0.1:8000/logs/upload", {
                method: "POST",
                body: formData,
            })

            console.log("Response status:", response.status)

            if (response.ok) {
                const data = await response.json()
                console.log("Upload successful:", data)
                setResultId(data.jobId)
                setProcessedCount(data.processed_count)
            } else {
                const errData = await response.json().catch(() => ({ detail: "Unknown error" }))
                console.error("Upload failed:", errData)
                setError(errData.detail || `Server error: ${response.status}`)
            }
        } catch (error) {
            console.error("Upload failed with exception:", error)
            setError("Cannot connect to backend. Make sure the server is running on port 8000.")
        } finally {
            setIsUploading(false)
        }
    }

    const handleDownload = () => {
        if (!resultId) return
        console.log("Downloading result for job:", resultId)

        // Create a temporary link and trigger download
        const link = document.createElement('a')
        link.href = `http://127.0.0.1:8000/logs/download/${resultId}`
        link.download = `classified_logs_${resultId}.csv`
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
    }

    return (
        <Card className="h-full glass border-primary/20">
            <CardHeader>
                <CardTitle className="flex items-center gap-2 text-xl">
                    <CloudUpload className="w-6 h-6 text-primary" />
                    Batch Analysis
                </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
                <div
                    className={`border-2 border-dashed rounded-xl p-10 flex flex-col items-center justify-center gap-4 transition-all
                    ${error ? "border-red-500/50 bg-red-500/5" : file ? "border-primary/50 bg-primary/5" : "border-muted-foreground/20 hover:border-primary/40 hover:bg-muted/50"}
                    cursor-pointer relative group`}
                >
                    <input
                        type="file"
                        accept=".csv,.xlsx"
                        onChange={handleFileChange}
                        className="absolute inset-0 opacity-0 cursor-pointer z-10"
                    />
                    <div className={`p-4 rounded-full transition-all duration-300 
                        ${error ? "bg-red-500/20" : file ? "bg-primary/20 scale-110" : "bg-muted group-hover:bg-primary/10"}`}>
                        <FileText className={`w-8 h-8 
                            ${error ? "text-red-400" : file ? "text-primary" : "text-muted-foreground group-hover:text-primary"}`} />
                    </div>
                    <div className="text-center space-y-1">
                        <p className="font-semibold text-lg">
                            {file ? file.name : "Drop log file here"}
                        </p>
                        <p className="text-sm text-muted-foreground">
                            {file ? `${(file.size / 1024).toFixed(2)} KB` : "Supports .csv and .xlsx"}
                        </p>
                    </div>
                </div>

                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="flex items-start gap-2 text-red-400 text-sm bg-red-500/10 p-3 rounded-lg border border-red-500/20"
                    >
                        <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
                        <span>{error}</span>
                    </motion.div>
                )}

                <div className="flex flex-col gap-4">
                    <Button
                        size="lg"
                        className="w-full font-semibold relative overflow-hidden"
                        variant={resultId ? "outline" : "glow"}
                        disabled={!file || isUploading}
                        onClick={handleUpload}
                    >
                        {isUploading ? (
                            <>
                                <Loader2 className="w-5 h-5 animate-spin mr-2" />
                                Processing Logs...
                            </>
                        ) : resultId ? (
                            "Analyze Another File"
                        ) : (
                            "Start Analysis"
                        )}
                    </Button>

                    {resultId && (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="bg-green-500/10 border border-green-500/20 rounded-xl p-4 flex flex-col items-center gap-3"
                        >
                            <div className="flex items-center gap-2 text-green-400 font-medium">
                                <Check className="w-5 h-5" />
                                <span>Success! {processedCount} logs classified.</span>
                            </div>
                            <Button
                                variant="outline"
                                size="lg"
                                className="w-full border-green-500/50 text-green-400 hover:bg-green-500/10 hover:text-green-300 font-semibold"
                                onClick={handleDownload}
                            >
                                <CloudUpload className="w-5 h-5 mr-2 rotate-180" />
                                Download Classified CSV
                            </Button>
                        </motion.div>
                    )}
                </div>
            </CardContent>
        </Card>
    )
}
