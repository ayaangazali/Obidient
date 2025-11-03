"use client"

import { useState, useEffect } from "react"
import { DataroomSidebar } from "@/components/dataroom-sidebar"
import { ChatInterface } from "@/components/chat-interface"
import { DocumentsModal } from "@/components/documents-modal"
import { UploadModal } from "@/components/upload-modal"
import type { Document, Message, Dataroom } from "@/types/api"

const API_BASE = "http://localhost:8001"

export default function Home() {
  const [datarooms, setDatarooms] = useState<Dataroom[]>([
    { id: "general", name: "General", description: "All documents" },
    { id: "compliance", name: "Compliance", description: "GDPR, HIPAA compliance" },
    { id: "financial", name: "Financial", description: "Financial analysis" },
    { id: "legal", name: "Legal", description: "Legal documents" },
    { id: "ma", name: "M&A", description: "Merger & Acquisition" },
  ])
  const [selectedDataroomId, setSelectedDataroomId] = useState<string>("general")
  const [documents, setDocuments] = useState<Document[]>([])
  const [messages, setMessages] = useState<Message[]>([])
  const [showDocuments, setShowDocuments] = useState(false)
  const [showUpload, setShowUpload] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [stats, setStats] = useState({ total_documents: 0, total_chunks: 0 })

  useEffect(() => {
    fetchDocuments()
    fetchStats()
  }, [])

  const fetchDocuments = async () => {
    try {
      const response = await fetch(`${API_BASE}/documents`)
      const data = await response.json()
      setDocuments(data.documents || [])
    } catch (error) {
      console.error("Failed to fetch documents:", error)
    }
  }

  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_BASE}/stats`)
      const data = await response.json()
      setStats(data)
    } catch (error) {
      console.error("Failed to fetch stats:", error)
    }
  }

  const handleSendMessage = async (content: string, analysisMode: string) => {
    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content,
      timestamp: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, userMessage])

    setIsLoading(true)

    try {
      // Determine app type based on dataroom and mode
      let appType = null
      let framework = null
      let analysisType = "general"

      if (analysisMode === "compliance" || selectedDataroomId === "compliance") {
        appType = "compliance"
        framework = "gdpr" // Default, can be changed
      } else if (analysisMode === "financial" || selectedDataroomId === "financial") {
        appType = "financials"
        analysisType = analysisMode === "ratios" ? "ratios" : analysisMode === "yoy" ? "yoy" : "general"
      }

      const response = await fetch(`${API_BASE}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: content,
          app: appType,
          framework: framework,
          analysis_type: analysisType,
          k: 12,
        }),
      })

      const data = await response.json()

      // Format assistant message
      let assistantContent = data.summary || "No response available"
      
      // Add structured data for compliance
      if (data.risk_score !== undefined) {
        assistantContent += `\n\n**Risk Score:** ${data.risk_score}/100 (${data.risk_level || "N/A"})`
      }
      
      if (data.recommendations && data.recommendations.length > 0) {
        assistantContent += "\n\n**Recommendations:**\n"
        data.recommendations.slice(0, 3).forEach((rec: string, i: number) => {
          assistantContent += `${i + 1}. ${rec}\n`
        })
      }

      // Add structured data for financials
      if (data.metrics) {
        assistantContent += "\n\n**Key Metrics:**\n"
        const metrics = data.metrics
        Object.keys(metrics).slice(0, 5).forEach((key) => {
          assistantContent += `- **${key}**: ${metrics[key]}\n`
        })
      }

      if (data.insights && data.insights.length > 0) {
        assistantContent += "\n\n**Insights:**\n"
        data.insights.slice(0, 3).forEach((insight: string) => {
          assistantContent += `- ${insight}\n`
        })
      }

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: assistantContent,
        timestamp: new Date().toISOString(),
        sources: data.sources || [],
        metadata: data,
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      console.error("Failed to send message:", error)
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: "Sorry, I encountered an error. Please make sure documents are uploaded first.",
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleUploadSuccess = () => {
    fetchDocuments()
    fetchStats()
  }

  const selectedDataroom = datarooms.find((d) => d.id === selectedDataroomId)

  return (
    <div className="flex h-screen bg-background">
      <DataroomSidebar
        datarooms={datarooms}
        selectedId={selectedDataroomId}
        onSelect={setSelectedDataroomId}
        documents={documents}
        stats={stats}
        onShowDocuments={() => setShowDocuments(true)}
        onShowUpload={() => setShowUpload(true)}
      />

      <ChatInterface
        selectedDataroom={selectedDataroom}
        messages={messages}
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
        onClearChat={() => setMessages([])}
      />

      <DocumentsModal
        open={showDocuments}
        onClose={() => setShowDocuments(false)}
        documents={documents}
        dataroomName={selectedDataroom?.name}
      />

      <UploadModal
        open={showUpload}
        onClose={() => setShowUpload(false)}
        onUploadSuccess={handleUploadSuccess}
        dataroomId={selectedDataroomId}
        dataroomName={selectedDataroom?.name}
      />
    </div>
  )
}
