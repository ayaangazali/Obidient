"use client"

import { useState } from "react"
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Upload, FileText, CheckCircle2 } from "lucide-react"

interface UploadModalProps {
  open: boolean
  onClose: () => void
  onUploadSuccess: () => void
  dataroomId?: string
  dataroomName?: string
}

const API_BASE = "http://localhost:8001"

export function UploadModal({ open, onClose, onUploadSuccess, dataroomId, dataroomName }: UploadModalProps) {
  const [files, setFiles] = useState<FileList | null>(null)
  const [isUploading, setIsUploading] = useState(false)
  const [isIngesting, setIsIngesting] = useState(false)
  const [uploadedFiles, setUploadedFiles] = useState<string[]>([])

  const handleUpload = async () => {
    if (!files) return

    setIsUploading(true)
    const newUploadedFiles: string[] = []

    try {
      for (const file of Array.from(files)) {
        const formData = new FormData()
        formData.append("file", file)
        
        const response = await fetch(`${API_BASE}/upload`, {
          method: "POST",
          body: formData,
        })
        
        if (response.ok) {
          newUploadedFiles.push(file.name)
        }
      }
      
      setUploadedFiles(newUploadedFiles)
      setIsUploading(false)
      
      // Now ingest
      setIsIngesting(true)
      for (const filename of newUploadedFiles) {
        await fetch(`${API_BASE}/ingest`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ filename }),
        })
      }
      
      setIsIngesting(false)
      onUploadSuccess()
      setFiles(null)
      setUploadedFiles([])
    } catch (error) {
      console.error("Upload failed:", error)
      setIsUploading(false)
      setIsIngesting(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="bg-zinc-900 border-zinc-800">
        <DialogHeader>
          <DialogTitle className="text-zinc-100">Upload Documents - {dataroomName || "General"}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4">
          <div>
            <Input
              type="file"
              multiple
              accept=".pdf,.txt,.doc,.docx"
              onChange={(e) => setFiles(e.target.files)}
              className="bg-zinc-800 border-zinc-700 text-zinc-100"
            />
            {files && (
              <div className="mt-2 text-sm text-zinc-400">
                {files.length} file(s) selected
              </div>
            )}
          </div>

          {uploadedFiles.length > 0 && (
            <div className="space-y-2">
              <div className="text-sm text-zinc-400">Uploaded:</div>
              {uploadedFiles.map((filename, idx) => (
                <div key={idx} className="flex items-center gap-2 text-sm text-zinc-300">
                  <CheckCircle2 className="w-4 h-4 text-green-500" />
                  {filename}
                </div>
              ))}
            </div>
          )}

          <div className="flex gap-2">
            <Button onClick={handleUpload} disabled={!files || isUploading || isIngesting} className="flex-1">
              <Upload className="w-4 h-4 mr-2" />
              {isUploading ? "Uploading..." : isIngesting ? "Ingesting..." : "Upload & Ingest"}
            </Button>
            <Button variant="outline" onClick={onClose}>
              Cancel
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}
