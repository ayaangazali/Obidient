"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Badge } from "@/components/ui/badge"
import { Send, FileText, Sparkles } from "lucide-react"
import type { Message, Dataroom } from "@/types/api"

interface ChatInterfaceProps {
  selectedDataroom?: Dataroom
  messages: Message[]
  onSendMessage: (content: string, analysisMode: string) => Promise<void>
  isLoading: boolean
  onClearChat: () => void
}

export function ChatInterface({
  selectedDataroom,
  messages,
  onSendMessage,
  isLoading,
  onClearChat,
}: ChatInterfaceProps) {
  const [input, setInput] = useState("")
  const [analysisMode, setAnalysisMode] = useState("general")
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return
    await onSendMessage(input, analysisMode)
    setInput("")
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  return (
    <div className="flex flex-col h-screen flex-1 bg-zinc-950">
      <div className="border-b border-zinc-800 bg-zinc-900 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-zinc-100">{selectedDataroom?.name || "Select a Data Room"}</h2>
            <p className="text-sm text-zinc-400">{selectedDataroom?.description || "Choose a data room to start"}</p>
          </div>
          {messages.length > 0 && (
            <Button onClick={onClearChat} variant="ghost" size="sm">Clear Chat</Button>
          )}
        </div>
      </div>

      <ScrollArea className="flex-1 px-6 py-4" ref={scrollRef}>
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <Sparkles className="w-12 h-12 text-zinc-600 mb-4" />
            <h3 className="text-lg font-medium text-zinc-300 mb-2">No messages yet</h3>
            <p className="text-sm text-zinc-500 max-w-sm">Upload documents and ask questions</p>
          </div>
        ) : (
          <div className="space-y-6 max-w-4xl mx-auto">
            {messages.map((message) => (
              <div key={message.id} className={`flex gap-4 ${message.role === "user" ? "justify-end" : "justify-start"}`}>
                {message.role === "assistant" && (
                  <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0">
                    <Sparkles className="w-4 h-4 text-white" />
                  </div>
                )}
                <div className={`max-w-[80%] ${message.role === "user" ? "bg-blue-600 text-white rounded-2xl rounded-tr-sm px-4 py-3" : "bg-zinc-900 text-zinc-100 rounded-2xl rounded-tl-sm px-4 py-3 border border-zinc-800"}`}>
                  <p className="whitespace-pre-wrap">{message.content}</p>
                  {message.role === "assistant" && message.sources && message.sources.length > 0 && (
                    <div className="mt-4 pt-4 border-t border-zinc-800">
                      <p className="text-xs text-zinc-400 mb-2 flex items-center gap-1">
                        <FileText className="w-3 h-3" />Sources ({message.sources.length})
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {message.sources.slice(0, 3).map((source, idx) => (
                          <Badge key={idx} variant="secondary" className="text-xs">{source.document} - {source.page}</Badge>
                        ))}
                      </div>
                    </div>
                  )}
                  <div className="text-xs text-zinc-500 mt-2">{new Date(message.timestamp).toLocaleTimeString()}</div>
                </div>
                {message.role === "user" && (
                  <div className="w-8 h-8 rounded-full bg-zinc-700 flex items-center justify-center flex-shrink-0">
                    <span className="text-sm font-medium text-white">U</span>
                  </div>
                )}
              </div>
            ))}
            {isLoading && (
              <div className="flex gap-4 justify-start">
                <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center">
                  <Sparkles className="w-4 h-4 text-white" />
                </div>
                <div className="bg-zinc-900 rounded-2xl px-4 py-3 border border-zinc-800">
                  <div className="flex gap-2">
                    <div className="w-2 h-2 bg-zinc-600 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-zinc-600 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                    <div className="w-2 h-2 bg-zinc-600 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </ScrollArea>

      <div className="border-t border-zinc-800 bg-zinc-900 px-6 py-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex gap-2 mb-3">
            {["general", "compliance", "financial", "ratios", "yoy"].map((mode) => (
              <Button key={mode} size="sm" variant={analysisMode === mode ? "default" : "outline"} onClick={() => setAnalysisMode(mode)}>
                {mode.charAt(0).toUpperCase() + mode.slice(1)}
              </Button>
            ))}
          </div>
          <form onSubmit={handleSubmit} className="flex gap-2">
            <Textarea value={input} onChange={(e) => setInput(e.target.value)} onKeyDown={handleKeyDown} placeholder={`Ask about ${selectedDataroom?.name || "documents"}...`} className="flex-1 min-h-[60px] max-h-[200px] bg-zinc-800 border-zinc-700 text-zinc-100" disabled={!selectedDataroom || isLoading} />
            <Button type="submit" size="icon" className="h-[60px] w-[60px]" disabled={!input.trim() || isLoading}>
              <Send className="w-5 h-5" />
            </Button>
          </form>
          <p className="text-xs text-zinc-500 mt-2">Press Enter to send, Shift+Enter for new line</p>
        </div>
      </div>
    </div>
  )
}
