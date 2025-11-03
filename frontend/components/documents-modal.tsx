"use client"

import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { FileText, Trash2, Check, X } from "lucide-react"
import type { Document } from "@/types/api"

interface DocumentsModalProps {
  open: boolean
  onClose: () => void
  documents: Document[]
  dataroomName?: string
}

const API_BASE = "http://localhost:8000"

export function DocumentsModal({ open, onClose, documents, dataroomName }: DocumentsModalProps) {
  const handleDelete = async (docId: string) => {
    if (!confirm("Delete this document?")) return
    try {
      await fetch(`${API_BASE}/documents/${docId}`, { method: "DELETE" })
      window.location.reload()
    } catch (error) {
      console.error("Failed to delete document:", error)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-3xl bg-zinc-900 border-zinc-800">
        <DialogHeader>
          <DialogTitle className="text-zinc-100">Documents - {dataroomName || "All"}</DialogTitle>
        </DialogHeader>
        <ScrollArea className="max-h-[60vh]">
          <div className="space-y-2">
            {documents.length === 0 ? (
              <div className="text-center py-8 text-zinc-500">No documents uploaded yet</div>
            ) : (
              documents.map((doc) => (
                <div key={doc.id} className="flex items-center justify-between p-3 bg-zinc-800 rounded-lg border border-zinc-700">
                  <div className="flex items-center gap-3">
                    <FileText className="w-5 h-5 text-blue-500" />
                    <div>
                      <div className="font-medium text-zinc-100">{doc.filename}</div>
                      <div className="text-xs text-zinc-500">
                        {doc.ingested ? <span className="flex items-center gap-1"><Check className="w-3 h-3 text-green-500" /> Ingested</span> : <span className="flex items-center gap-1"><X className="w-3 h-3 text-red-500" /> Not ingested</span>}
                      </div>
                    </div>
                  </div>
                  <Button variant="ghost" size="sm" onClick={() => handleDelete(doc.id)}>
                    <Trash2 className="w-4 h-4 text-red-500" />
                  </Button>
                </div>
              ))
            )}
          </div>
        </ScrollArea>
      </DialogContent>
    </Dialog>
  )
}
