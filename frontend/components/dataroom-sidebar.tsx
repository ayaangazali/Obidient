"use client"

import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Folder, Upload, FileText } from "lucide-react"
import { cn } from "@/lib/utils"
import type { Dataroom, Document } from "@/types/api"

interface DataroomSidebarProps {
  datarooms: Dataroom[]
  selectedId: string
  onSelect: (id: string) => void
  documents: Document[]
  stats: { total_documents: number; total_chunks: number }
  onShowDocuments: () => void
  onShowUpload: () => void
}

export function DataroomSidebar({ datarooms, selectedId, onSelect, documents, stats, onShowDocuments, onShowUpload }: DataroomSidebarProps) {
  return (
    <div className="w-80 border-r border-zinc-800 bg-zinc-900 flex flex-col">
      <div className="p-4 border-b border-zinc-800">
        <h1 className="text-xl font-semibold text-zinc-100 mb-4">Unsiloed AI</h1>
        <div className="space-y-2">
          <Button className="w-full" size="sm" onClick={onShowUpload}>
            <Upload className="w-4 h-4 mr-2" />
            Upload Documents
          </Button>
          <Button variant="outline" className="w-full" size="sm" onClick={onShowDocuments}>
            <FileText className="w-4 h-4 mr-2" />
            View Documents ({stats.total_documents})
          </Button>
        </div>
      </div>

      <ScrollArea className="flex-1 p-3">
        <div className="px-3 py-2">
          <h2 className="text-xs font-semibold text-zinc-500 uppercase">Data Rooms</h2>
        </div>
        <div className="space-y-1">
          {datarooms.map((room) => (
            <button
              key={room.id}
              onClick={() => onSelect(room.id)}
              className={cn(
                "w-full text-left px-3 py-2.5 rounded-md transition-colors",
                "hover:bg-zinc-800",
                selectedId === room.id && "bg-zinc-800 border border-zinc-700"
              )}
            >
              <div className="flex items-start gap-3">
                <Folder className="w-5 h-5 text-blue-500 flex-shrink-0" />
                <div>
                  <div className="font-medium text-sm text-zinc-100">{room.name}</div>
                  <div className="text-xs text-zinc-500">{room.description}</div>
                </div>
              </div>
            </button>
          ))}
        </div>
      </ScrollArea>

      <div className="p-4 border-t border-zinc-800">
        <div className="text-xs text-zinc-500 space-y-1">
          <div>Documents: {stats.total_documents}</div>
          <div>Chunks: {stats.total_chunks}</div>
        </div>
      </div>
    </div>
  )
}
