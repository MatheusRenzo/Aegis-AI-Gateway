"use client";

import { useState, useRef, useEffect, FormEvent } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { vscDarkPlus } from "react-syntax-highlighter/dist/esm/styles/prism";
import { ReactNode } from "react";

// Types
interface Message {
    id: string;
    role: "user" | "assistant" | "error" | "blocked";
    content: string;
    timestamp: Date;
    model?: string;
    processingTime?: string;
}

interface ChatResponse {
    success: boolean;
    message: string;
    model_used?: string;
    processing_time_ms?: string;
    blocked?: boolean;
    reason?: string;
}

type ModelType = "gemini" | "local";

// API Configuration
const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Aegis Logo Component
const AegisLogo = ({ size = 24, className = "" }: { size?: number; className?: string }) => (
    <svg width={size} height={size} viewBox="0 0 128 128" fill="none" xmlns="http://www.w3.org/2000/svg" className={className}>
        <defs>
            <linearGradient id={`shieldGradient-${size}`} x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style={{ stopColor: "#0ea5e9", stopOpacity: 1 }} />
                <stop offset="50%" style={{ stopColor: "#8b5cf6", stopOpacity: 1 }} />
                <stop offset="100%" style={{ stopColor: "#38bdf8", stopOpacity: 1 }} />
            </linearGradient>
        </defs>
        <path d="M64 12L22 31V60C22 84 39 104 64 116C89 104 106 84 106 60V31L64 12Z" fill={`url(#shieldGradient-${size})`} />
        <path d="M64 20L30 36V60C30 80 44 96 64 106C84 96 98 80 98 60V36L64 20Z" fill="rgba(2, 6, 23, 0.7)" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" />
        <circle cx="64" cy="58" r="6" fill="#0ea5e9" opacity="0.9" />
        <circle cx="54" cy="42" r="3.5" fill="#38bdf8" opacity="0.8" />
        <circle cx="74" cy="42" r="3.5" fill="#38bdf8" opacity="0.8" />
        <circle cx="46" cy="58" r="3.5" fill="#8b5cf6" opacity="0.8" />
        <circle cx="82" cy="58" r="3.5" fill="#8b5cf6" opacity="0.8" />
        <circle cx="54" cy="74" r="3.5" fill="#a78bfa" opacity="0.8" />
        <circle cx="74" cy="74" r="3.5" fill="#a78bfa" opacity="0.8" />
        <line x1="64" y1="58" x2="54" y2="42" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" opacity="0.6" />
        <line x1="64" y1="58" x2="74" y2="42" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" opacity="0.6" />
        <line x1="64" y1="58" x2="46" y2="58" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" opacity="0.6" />
        <line x1="64" y1="58" x2="82" y2="58" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" opacity="0.6" />
        <line x1="64" y1="58" x2="54" y2="74" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" opacity="0.6" />
        <line x1="64" y1="58" x2="74" y2="74" stroke={`url(#shieldGradient-${size})`} strokeWidth="1.5" opacity="0.6" />
    </svg>
);

// Loading Dots Component
const LoadingDots = () => (
    <div className="loading-dots flex gap-1">
        <span className="w-2 h-2 bg-aegis-400 rounded-full" />
        <span className="w-2 h-2 bg-aegis-400 rounded-full" />
        <span className="w-2 h-2 bg-aegis-400 rounded-full" />
    </div>
);

// Copy Button Component
const CopyButton = ({ content }: { content: string }) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = async () => {
        await navigator.clipboard.writeText(content);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    return (
        <button
            onClick={handleCopy}
            className="p-2 rounded-lg hover:bg-white/10 transition-all duration-200 group"
            title={copied ? "Copiado!" : "Copiar mensagem"}
        >
            {copied ? (
                <svg className="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
            ) : (
                <svg className="w-4 h-4 text-gray-400 group-hover:text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
            )}
        </button>
    );
};

// Markdown Component Types
interface CodeProps {
    inline?: boolean;
    className?: string;
    children?: ReactNode;
}

interface ChildrenProps {
    children?: ReactNode;
}

interface AnchorProps {
    href?: string;
    children?: ReactNode;
}

// Markdown Components
const MarkdownComponents = {
    code({ inline, className, children, ...props }: CodeProps) {
        const match = /language-(\w+)/.exec(className || "");
        return !inline && match ? (
            <SyntaxHighlighter
                style={vscDarkPlus}
                language={match[1]}
                PreTag="div"
                className="rounded-lg my-4 text-sm"
            >
                {String(children).replace(/\n$/, "")}
            </SyntaxHighlighter>
        ) : (
            <code className="bg-dark-800 text-aegis-400 px-1.5 py-0.5 rounded text-sm font-mono" {...props}>
                {children}
            </code>
        );
    },
    p({ children }: ChildrenProps) {
        return <p className="mb-4 last:mb-0 leading-7">{children}</p>;
    },
    ul({ children }: ChildrenProps) {
        return <ul className="list-disc list-inside mb-4 space-y-1 ml-3">{children}</ul>;
    },
    ol({ children }: ChildrenProps) {
        return <ol className="list-decimal list-inside mb-4 space-y-1 ml-3">{children}</ol>;
    },
    li({ children }: ChildrenProps) {
        return <li className="leading-7">{children}</li>;
    },
    h1({ children }: ChildrenProps) {
        return <h1 className="text-2xl font-bold mb-4 mt-6 first:mt-0">{children}</h1>;
    },
    h2({ children }: ChildrenProps) {
        return <h2 className="text-xl font-bold mb-3 mt-5 first:mt-0">{children}</h2>;
    },
    h3({ children }: ChildrenProps) {
        return <h3 className="text-lg font-semibold mb-2 mt-4 first:mt-0">{children}</h3>;
    },
    blockquote({ children }: ChildrenProps) {
        return <blockquote className="border-l-4 border-aegis-500 pl-4 italic my-4 text-gray-300">{children}</blockquote>;
    },
    a({ href, children }: AnchorProps) {
        return <a href={href} className="text-aegis-400 hover:text-aegis-300 underline" target="_blank" rel="noopener noreferrer">{children}</a>;
    },
};

// Message Component
const MessageBubble = ({ message }: { message: Message }) => {
    const isUser = message.role === "user";
    const isError = message.role === "error";
    const isBlocked = message.role === "blocked";
    const [isHovered, setIsHovered] = useState(false);

    const getModelLabel = () => {
        if (!message.model) return null;
        if (message.model === "gemini") return "Gemini 2.0 Flash";
        if (message.model === "local") return "TinyLlama";
        if (message.model === "blocked") return "Bloqueado";
        return message.model;
    };

    return (
        <div
            className={`message-enter w-full py-6 ${isUser ? "bg-dark-800/30" : ""} ${isError ? "bg-red-900/10" : ""} ${isBlocked ? "bg-orange-900/10" : ""
                }`}
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
        >
            <div className="max-w-3xl mx-auto px-4">
                <div className="flex gap-4 group">
                    {/* Avatar */}
                    <div className="flex-shrink-0 pt-1">
                        {isUser ? (
                            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-aegis-600 to-aegis-500 flex items-center justify-center text-white font-semibold text-sm">
                                U
                            </div>
                        ) : (
                            <AegisLogo size={32} className={isError || isBlocked ? "opacity-50" : ""} />
                        )}
                    </div>

                    {/* Content */}
                    <div className="flex-1 min-w-0">
                        {/* Header */}
                        <div className="flex items-center gap-2 mb-2">
                            <span className="font-semibold text-sm text-gray-200">
                                {isUser ? "Você" : "Aegis AI"}
                            </span>
                            {message.model && (
                                <span className="text-xs text-gray-500 bg-white/5 px-2 py-0.5 rounded-full">
                                    {getModelLabel()}
                                </span>
                            )}
                            {message.processingTime && (
                                <span className="text-xs text-aegis-400/70">
                                    {message.processingTime}ms
                                </span>
                            )}
                        </div>

                        {/* Message Content */}
                        <div className="prose prose-invert max-w-none text-gray-100">
                            {isUser ? (
                                <p className="whitespace-pre-wrap leading-7">{message.content}</p>
                            ) : (
                                <ReactMarkdown
                                    remarkPlugins={[remarkGfm]}
                                    components={MarkdownComponents}
                                >
                                    {message.content}
                                </ReactMarkdown>
                            )}
                        </div>

                        {/* Footer */}
                        <div className="flex items-center justify-between mt-3">
                            <span className="text-xs text-gray-500">
                                {message.timestamp.toLocaleTimeString("pt-BR", {
                                    hour: "2-digit",
                                    minute: "2-digit",
                                })}
                            </span>
                            {!isUser && isHovered && (
                                <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                                    <CopyButton content={message.content} />
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

// Main Chat Interface Component
export default function ChatInterface() {
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [isConnected, setIsConnected] = useState<boolean | null>(null);
    const [selectedModel, setSelectedModel] = useState<ModelType>("gemini");
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const textareaRef = useRef<HTMLTextAreaElement>(null);

    // Check API connection on mount
    useEffect(() => {
        checkConnection();
    }, []);

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages]);

    // Focus textarea on mount
    useEffect(() => {
        textareaRef.current?.focus();
    }, []);

    // Auto-resize textarea
    useEffect(() => {
        if (textareaRef.current) {
            textareaRef.current.style.height = "auto";
            textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
        }
    }, [input]);

    const checkConnection = async () => {
        try {
            const response = await fetch(`${API_URL}/health`);
            setIsConnected(response.ok);
        } catch {
            setIsConnected(false);
        }
    };

    const translateText = async (text: string): Promise<string> => {
        try {
            const chunks = text.match(/.{1,450}/g) || [text];
            const translatedChunks = await Promise.all(
                chunks.map(async (chunk) => {
                    const response = await fetch(
                        `https://api.mymemory.translated.net/get?q=${encodeURIComponent(chunk)}&langpair=en|pt-br`
                    );
                    const data = await response.json();
                    return data.responseData.translatedText || chunk;
                })
            );
            return translatedChunks.join("");
        } catch (error) {
            console.error("Translation error:", error);
            return text;
        }
    };

    const generateId = () => Math.random().toString(36).substring(2, 15);

    const sendMessage = async (e: FormEvent) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const userMessage: Message = {
            id: generateId(),
            role: "user",
            content: input.trim(),
            timestamp: new Date(),
        };

        setMessages((prev) => [...prev, userMessage]);
        setInput("");
        setIsLoading(true);

        try {
            const response = await fetch(`${API_URL}/chat`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    message: userMessage.content,
                    model: selectedModel,
                }),
            });

            const data: ChatResponse = await response.json();

            let displayMessage = data.message;
            if (data.success && !data.blocked) {
                displayMessage = await translateText(data.message);
            }

            const assistantMessage: Message = {
                id: generateId(),
                role: data.blocked ? "blocked" : data.success ? "assistant" : "error",
                content: displayMessage,
                timestamp: new Date(),
                model: data.model_used,
                processingTime: data.processing_time_ms,
            };

            setMessages((prev) => [...prev, assistantMessage]);
        } catch {
            const errorMessage: Message = {
                id: generateId(),
                role: "error",
                content: "Erro ao conectar com o servidor. Verifique se o backend está rodando.",
                timestamp: new Date(),
            };
            setMessages((prev) => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
            textareaRef.current?.focus();
        }
    };

    const clearChat = () => {
        setMessages([]);
    };

    const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            sendMessage(e as unknown as FormEvent);
        }
    };

    return (
        <div className="flex flex-col h-screen max-h-screen overflow-hidden bg-dark-900">
            {/* Header */}
            <header className="border-b border-white/5 backdrop-blur-xl bg-dark-900/80 sticky top-0 z-10">
                <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <AegisLogo size={32} />
                        <div>
                            <h1 className="text-lg font-semibold gradient-text">Aegis AI</h1>
                        </div>
                    </div>

                    <div className="flex items-center gap-4">
                        {/* Model Selector */}
                        <div className="flex items-center gap-2 bg-dark-800/50 rounded-lg p-1">
                            <button
                                onClick={() => setSelectedModel("gemini")}
                                className={`px-3 py-1.5 rounded-md text-xs font-medium transition-all ${selectedModel === "gemini"
                                    ? "bg-gradient-to-r from-blue-600 to-purple-600 text-white"
                                    : "text-gray-400 hover:text-white"
                                    }`}
                            >
                                Gemini 2.0
                            </button>
                            <button
                                onClick={() => setSelectedModel("local")}
                                className={`px-3 py-1.5 rounded-md text-xs font-medium transition-all ${selectedModel === "local"
                                    ? "bg-gradient-to-r from-green-600 to-teal-600 text-white"
                                    : "text-gray-400 hover:text-white"
                                    }`}
                            >
                                TinyLlama
                            </button>
                        </div>

                        {/* Connection Status */}
                        <div className="flex items-center gap-2">
                            <div
                                className={`w-2 h-2 rounded-full ${isConnected === null
                                    ? "bg-yellow-500 animate-pulse"
                                    : isConnected
                                        ? "bg-green-500"
                                        : "bg-red-500"
                                    }`}
                            />
                        </div>
                    </div>
                </div>
            </header>

            {/* Messages Area */}
            <main className="flex-1 overflow-y-auto">
                {messages.length === 0 ? (
                    <div className="flex flex-col items-center justify-center h-full text-center px-4">
                        <AegisLogo size={80} className="mb-6 opacity-80" />
                        <h2 className="text-3xl font-bold gradient-text mb-3">
                            Bem-vindo ao Aegis
                        </h2>
                        <p className="text-gray-400 max-w-md mb-8 leading-relaxed">
                            Seu gateway de IA seguro e inteligente. Todas as mensagens são
                            validadas antes de serem processadas.
                        </p>

                        {/* Suggestions */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl">
                            {[
                                "Como funciona o Aegis?",
                                "Explique machine learning",
                                "Dicas de produtividade",
                                "O que é segurança em IA?",
                            ].map((suggestion) => (
                                <button
                                    key={suggestion}
                                    onClick={() => setInput(suggestion)}
                                    className="px-4 py-3 text-sm glass rounded-xl hover:bg-white/10 
                                             transition-all duration-200 text-gray-300 hover:text-white
                                             border border-transparent hover:border-aegis-500/30 text-left"
                                >
                                    {suggestion}
                                </button>
                            ))}
                        </div>
                    </div>
                ) : (
                    <>
                        {messages.map((message) => (
                            <MessageBubble key={message.id} message={message} />
                        ))}
                        {isLoading && (
                            <div className="w-full py-6">
                                <div className="max-w-3xl mx-auto px-4">
                                    <div className="flex gap-4">
                                        <AegisLogo size={32} className="animate-pulse" />
                                        <div className="flex-1">
                                            <div className="font-semibold text-sm text-gray-200 mb-2">
                                                Aegis AI
                                            </div>
                                            <LoadingDots />
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}
                        <div ref={messagesEndRef} />
                    </>
                )}
            </main>

            {/* Input Area */}
            <footer className="border-t border-white/5 backdrop-blur-xl bg-dark-900/80">
                <div className="max-w-3xl mx-auto px-4 py-4">
                    <form onSubmit={sendMessage} className="relative">
                        <div className="flex items-end gap-3">
                            {messages.length > 0 && (
                                <button
                                    type="button"
                                    onClick={clearChat}
                                    className="p-3 rounded-xl hover:bg-white/10 text-gray-400 
                                             hover:text-white transition-all mb-1"
                                    title="Limpar conversa"
                                >
                                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                                            d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                                    </svg>
                                </button>
                            )}
                            <div className="flex-1 relative">
                                <textarea
                                    ref={textareaRef}
                                    value={input}
                                    onChange={(e) => setInput(e.target.value)}
                                    onKeyDown={handleKeyDown}
                                    placeholder="Escreva sua mensagem..."
                                    disabled={isLoading}
                                    rows={1}
                                    className="w-full bg-dark-800/50 border border-white/10 rounded-2xl px-4 py-3
                                             text-white placeholder-gray-500 focus:outline-none focus:border-aegis-500
                                             focus:ring-2 focus:ring-aegis-500/20 transition-all duration-200
                                             disabled:opacity-50 disabled:cursor-not-allowed resize-none max-h-32
                                             pr-12"
                                />
                                <button
                                    type="submit"
                                    disabled={isLoading || !input.trim()}
                                    className="absolute right-2 bottom-2 p-2 bg-gradient-to-r from-aegis-600 to-aegis-500 
                                             rounded-xl text-white hover:from-aegis-500 hover:to-aegis-400
                                             disabled:opacity-50 disabled:cursor-not-allowed
                                             transition-all duration-200 shadow-lg shadow-aegis-500/20"
                                >
                                    {isLoading ? (
                                        <LoadingDots />
                                    ) : (
                                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                                                d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                                        </svg>
                                    )}
                                </button>
                            </div>
                        </div>
                        <p className="text-xs text-gray-600 mt-2 text-center">
                            Protegido por validação de segurança TinyLlama · Aegis AI Gateway v1.0
                        </p>
                    </form>
                </div>
            </footer>
        </div>
    );
}
