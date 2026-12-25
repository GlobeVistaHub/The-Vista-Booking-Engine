"use client";

import { useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Check,
  Code2,
  Copy,
  Download,
  ExternalLink,
  Film,
  Languages,
  Mail,
  MessageCircle,
  Play,
  Sparkles,
  Terminal,
  X,
  Zap,
} from "lucide-react";
import {
  HARFEN_CHANNEL_CONFIG,
  HARFEN_PORTAL_UPDATES,
  HARFEN_VIDEOS,
  type HarfenVideoItem,
} from "./harfenCatalog";
import {
  AR_TO_EN_ADAPTATION,
  EINSTEIN_EP02_GUIDE_STEPS,
  EINSTEIN_EP02_SKILL_AR_META,
  EINSTEIN_EP02_SKILL_MARKDOWN_RAW,
  FOUR_WORLDS_GUIDE_STEPS,
  FOUR_WORLDS_SKILL_AR_META,
  SKILL_GUIDE_STEPS,
  SKILL_MARKDOWN_RAW,
  SKILL_README_META,
} from "./harfenSkillContent";
import { FOUR_WORLDS_SKILL_MARKDOWN_RAW } from "../fourWorldsSkillContent";

type Lang = "ar" | "en";
type SkillTab = "guide" | "skill" | "adapt";
type SkillPackId = "ep02" | "fourWorlds" | "harfen";

function YouTubeBadgeIcon({ size = 16, inverted = false }: { size?: number; inverted?: boolean }) {
  return (
    <svg
      width={size}
      height={Math.round(size * 0.7)}
      viewBox="0 0 24 17"
      fill="none"
      aria-hidden="true"
      className="shrink-0"
    >
      <path
        d="M23.5 2.66A3.01 3.01 0 0 0 21.38.54C19.51 0 12 0 12 0S4.49 0 2.62.54A3.01 3.01 0 0 0 .5 2.66C0 4.54 0 8.5 0 8.5s0 3.96.5 5.84a3.01 3.01 0 0 0 2.12 2.12C4.49 17 12 17 12 17s7.51 0 9.38-.54a3.01 3.01 0 0 0 2.12-2.12C24 12.46 24 8.5 24 8.5s0-3.96-.5-5.84Z"
        fill={inverted ? "#FFFFFF" : "#FF0000"}
      />
      <path d="M9.6 12.14V4.86L15.86 8.5 9.6 12.14Z" fill={inverted ? "#FF0000" : "#FFFFFF"} />
    </svg>
  );
}

/**
 * Interactive bilingual portal for Harfen W Laken's 2D+3D spatial reels,
 * downloadable SKILL.md engineering toolkit, AR->EN guide, and YouTube showcase.
 */
export default function HarfenLabClient() {
  const [lang, setLang] = useState<Lang>("ar");
  const [activeSkillPack, setActiveSkillPack] = useState<SkillPackId>("ep02");
  const [activeTab, setActiveTab] = useState<SkillTab>("guide");
  const [adaptFocus, setAdaptFocus] = useState<"ar" | "en">("ar");
  const [copiedSkill, setCopiedSkill] = useState(false);
  const [copiedSnippet, setCopiedSnippet] = useState<string | null>(null);
  const [copiedEmail, setCopiedEmail] = useState(false);

  async function handleContactEmailClick() {
    try {
      await navigator.clipboard.writeText(HARFEN_CHANNEL_CONFIG.contactEmail);
      setCopiedEmail(true);
      setTimeout(() => setCopiedEmail(false), 3000);
    } catch {
      // Clipboard blocked in restricted browser contexts; mailto still triggers
    }
  }
  const [activeVideo, setActiveVideo] = useState<HarfenVideoItem | null>(null);
  const [playerMode, setPlayerMode] = useState<"mp4" | "youtube">("mp4");

  const isAr = lang === "ar";
  const currentMeta =
    activeSkillPack === "ep02"
      ? EINSTEIN_EP02_SKILL_AR_META
      : activeSkillPack === "fourWorlds"
      ? FOUR_WORLDS_SKILL_AR_META
      : SKILL_README_META;
  const currentSteps =
    activeSkillPack === "ep02"
      ? EINSTEIN_EP02_GUIDE_STEPS
      : activeSkillPack === "fourWorlds"
      ? FOUR_WORLDS_GUIDE_STEPS
      : SKILL_GUIDE_STEPS;
  const currentMarkdown =
    activeSkillPack === "ep02"
      ? EINSTEIN_EP02_SKILL_MARKDOWN_RAW
      : activeSkillPack === "fourWorlds"
      ? FOUR_WORLDS_SKILL_MARKDOWN_RAW
      : SKILL_MARKDOWN_RAW;

  async function handleCopySkill() {
    try {
      await navigator.clipboard.writeText(currentMarkdown);
      setCopiedSkill(true);
      setTimeout(() => setCopiedSkill(false), 2400);
    } catch {
      // Clipboard blocked in restricted browser contexts
    }
  }

  function handleDownloadSkill() {
    const blob = new Blob([currentMarkdown], { type: "text/markdown;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download =
      activeSkillPack === "ep02"
        ? "einstein-lab-technical-breakdown-SKILL.md"
        : activeSkillPack === "fourWorlds"
        ? "four-living-worlds-pipeline-SKILL.md"
        : "harfen-spatial-reels-SKILL.md";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  async function handleCopySnippet(text: string) {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedSnippet(text);
      setTimeout(() => setCopiedSnippet(null), 2000);
    } catch {
      // Clipboard permission fallback
    }
  }

  return (
    <div
      dir={isAr ? "rtl" : "ltr"}
      className="min-h-screen bg-[#050505] text-white selection:bg-[#00C2D4]/30 selection:text-white relative overflow-x-hidden"
    >
      {/* Ambient Brand Lighting (Strictly Cyan / Magenta / Gold — Zero Purple) */}
      <div className="fixed top-0 left-1/4 w-[680px] h-[480px] bg-[#00C2D4]/8 rounded-full blur-[160px] pointer-events-none -z-10" />
      <div className="fixed bottom-0 right-1/4 w-[620px] h-[520px] bg-[#FF2E93]/8 rounded-full blur-[170px] pointer-events-none -z-10" />

      {/* Sticky Portal Header */}
      <nav className="sticky top-0 z-50 border-b border-white/10 bg-[#050505]/95 backdrop-blur-2xl px-4 sm:px-6 py-3">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Link
              href="/studio"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-mono font-semibold bg-white/5 border border-white/15 text-[#CBD5E1] hover:bg-white/10 hover:text-white transition-all"
            >
              {isAr ? <ArrowRight size={13} /> : <ArrowLeft size={13} />}
              <span>{isAr ? "استوديو Good Brains" : "Good Brains Studio"}</span>
            </Link>

            <div className="hidden sm:flex items-center gap-2 border-s border-white/10 ps-3">
              <span className="w-2.5 h-2.5 rounded-full bg-[#00C2D4] shadow-[0_0_12px_#00C2D4]" />
              <span className="font-mono text-xs sm:text-sm font-bold tracking-wide text-white">
                {isAr ? "حرفين ولكن · مختبر المهارات" : "HARFEN W LAKEN · VIRAL LAB"}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setLang(isAr ? "en" : "ar")}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-mono font-bold bg-[#FFB400]/15 border border-[#FFB400]/40 text-[#FFB400] hover:bg-[#FFB400] hover:text-black transition-all cursor-pointer"
            >
              <Languages size={14} />
              <span>{isAr ? "Switch to English" : "التبديل للعربية"}</span>
            </button>

            <a
              href={HARFEN_CHANNEL_CONFIG.instagramDmUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-mono font-bold bg-[#00C2D4] text-black hover:bg-white transition-all shadow-[0_0_18px_rgba(0,194,212,0.35)]"
            >
              <MessageCircle size={13} />
              <span>{isAr ? "اسألنا أو اطلب ريل" : "Ask / Request Reel"}</span>
            </a>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <header className="max-w-6xl mx-auto px-4 sm:px-6 pt-12 sm:pt-16 pb-10 text-center">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/5 border border-[#00C2D4]/35 text-[#00C2D4] font-mono text-xs mb-6 shadow-[0_0_24px_rgba(0,194,212,0.18)]">
          <Sparkles size={13} />
          <span>
            {isAr
              ? "هدية الـ 50 متابع · بوابة الموشن جرافيك والـ 2D + 3D المفتوحة"
              : "50-FOLLOWER COMMUNITY DROP · OPEN 2D+3D SPATIAL MOTION PORTAL"}
          </span>
        </div>

        <h1 className="text-3xl sm:text-5xl md:text-6xl font-bold tracking-tight leading-tight text-white">
          {isAr ? (
            <>
              سينما <span className="text-[#00C2D4]">2D + 3D</span> بالكود..{" "}
              <span className="text-[#FF2E93]">وشخصيات AI</span> تكسر الشاشة
            </>
          ) : (
            <>
              Code-Driven <span className="text-[#00C2D4]">2D + 3D</span> Motion &amp;{" "}
              <span className="text-[#FF2E93]">Living AI Characters</span>
            </>
          )}
        </h1>

        <p className="mt-5 max-w-3xl mx-auto text-sm sm:text-lg text-[#A8B5C6] leading-relaxed">
          {isAr
            ? "البوابة التفاعلية لمجتمع «حرفين ولكن» على استوديو Good Brains — هنا بنشارك معاكم مهاراتنا في أتمتة الذكاء الاصطناعي، الموشن جرافيك، تحريك الشخصيات، وإزاي تحوّل أي سكريبت عربي فايرال لنسخة إنجليزية عالمية، مع شروحات محدثة باستمرار."
            : "The dedicated Harfen W Laken hub inside Good Brains Studio: grab our open SKILL.md architecture, learn how we combine AI automation, characters & spatial 2D+3D motion, adapt Arabic hits to English, and message us anytime for help."}
        </p>

        {/* Living Portal Promise Banner */}
        <div className="mt-7 max-w-3xl mx-auto rounded-2xl border border-[#10B981]/30 bg-[#10B981]/10 px-5 py-3.5 text-xs sm:text-sm text-[#A7F3D0] flex flex-col sm:flex-row items-center justify-center gap-2.5">
          <Zap size={16} className="text-[#10B981] shrink-0" />
          <span>
            {isAr
              ? "بنحدث البوابة دي باستمرار بملفات توضيحية جديدة وأدوات عملية — ولو احتجت مساعدة أو عندك سؤال، ابعتلنا وهنرد عليك فوراً."
              : "We continuously update this portal with new walkthrough docs & templates — and if you ever get stuck or have a question, reach out and we'll assist directly."}
          </span>
        </div>
      </header>

      {/* SECTION 1: INTERACTIVE SKILL HUB */}
      <section id="skill-hub" className="max-w-6xl mx-auto px-4 sm:px-6 pb-16">
        <div className="rounded-3xl border border-white/15 bg-white/[0.03] backdrop-blur-xl overflow-hidden shadow-[0_24px_80px_rgba(0,0,0,0.65)]">
          {/* Top Bar + Tabs */}
          <div className="border-b border-white/10 px-4 sm:px-6 py-4 flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white/[0.02]">
            <div>
              <div className="flex flex-wrap items-center gap-2 mb-2">
                <button
                  type="button"
                  onClick={() => setActiveSkillPack("ep02")}
                  className={`px-3 py-1 rounded-lg font-mono text-xs font-bold transition-all cursor-pointer ${
                    activeSkillPack === "ep02"
                      ? "bg-[#FFB400] text-black shadow-[0_0_14px_rgba(255,180,0,0.35)]"
                      : "bg-white/5 border border-white/15 text-[#A8B5C6] hover:text-white"
                  }`}
                >
                  {isAr ? "01 · أينشتاين للمبتدئين + PDF (الجديد)" : "01 · Einstein Ep. 02 + PDF (New)"}
                </button>
                <button
                  type="button"
                  onClick={() => setActiveSkillPack("fourWorlds")}
                  className={`px-3 py-1 rounded-lg font-mono text-xs font-bold transition-all cursor-pointer ${
                    activeSkillPack === "fourWorlds"
                      ? "bg-[#00E5CC] text-black shadow-[0_0_14px_rgba(0,229,204,0.35)]"
                      : "bg-white/5 border border-white/15 text-[#A8B5C6] hover:text-white"
                  }`}
                >
                  {isAr ? "02 · بايبلاين 4 عوالم" : "02 · 4-Worlds Pipeline"}
                </button>
                <button
                  type="button"
                  onClick={() => setActiveSkillPack("harfen")}
                  className={`px-3 py-1 rounded-lg font-mono text-xs font-bold transition-all cursor-pointer ${
                    activeSkillPack === "harfen"
                      ? "bg-[#FF2E93] text-white shadow-[0_0_14px_rgba(255,46,147,0.35)]"
                      : "bg-white/5 border border-white/15 text-[#A8B5C6] hover:text-white"
                  }`}
                >
                  {isAr ? "03 · ريلز 2D + 3D التفاعلية" : "03 · Harfen Spatial Reels"}
                </button>
              </div>
              <div className="flex items-center gap-2 text-xs font-mono text-[#FFB400]">
                <Code2 size={15} />
                <span dir="ltr">{currentMeta.targetPath}</span>
              </div>
              <h2 className="text-xl sm:text-2xl font-bold text-white mt-1">
                {activeSkillPack === "ep02"
                  ? isAr
                    ? "مهارة حلقة أينشتاين للمبتدئين بالكود (PDF عربي + البرومبت)"
                    : "EinsteinLab Ep. 02 Skill (Arabic PDF + Starter Prompt)"
                  : activeSkillPack === "fourWorlds"
                  ? isAr
                    ? "مهارة الـ 4 عوالم 3D بالكود · Blender → Remotion"
                    : "4 Living Worlds Pipeline Skill (Blender → Remotion)"
                  : isAr
                    ? "مهارة الـ 2D + 3D Spatial Reels (README + الشرح + الكود)"
                    : "Harfen 2D + 3D Spatial Reels Skill (README + Guide + Source)"}
              </h2>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              {activeSkillPack === "ep02" && (
                <a
                  href={EINSTEIN_EP02_SKILL_AR_META.pdfHref}
                  download={EINSTEIN_EP02_SKILL_AR_META.pdfName}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-mono font-bold bg-[#FFB400] text-black hover:bg-white transition-all shadow-[0_0_16px_rgba(255,180,0,0.3)]"
                >
                  <Download size={14} />
                  <span>{isAr ? "تحميل دليل PDF عربي" : "Download Arabic PDF"}</span>
                </a>
              )}
              <button
                type="button"
                onClick={handleCopySkill}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-mono font-bold bg-[#00C2D4] text-black hover:bg-white transition-all cursor-pointer"
              >
                {copiedSkill ? <Check size={14} /> : <Copy size={14} />}
                <span>
                  {copiedSkill
                    ? isAr
                      ? "تم النسخ!"
                      : "Copied SKILL.md!"
                    : isAr
                    ? "نسخ المهارة"
                    : "Copy SKILL.md"}
                </span>
              </button>

              <button
                type="button"
                onClick={handleDownloadSkill}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-mono font-bold bg-white/10 border border-white/20 text-white hover:bg-white/20 transition-all cursor-pointer"
              >
                <Download size={14} />
                <span>{isAr ? "تحميل SKILL.md" : "Download SKILL.md"}</span>
              </button>
            </div>
          </div>

          {/* 3 Interactive Tabs */}
          <div className="px-4 sm:px-6 pt-4 flex flex-wrap gap-2 border-b border-white/10 pb-3">
            {[
              {
                id: "guide" as SkillTab,
                icon: BookOpen,
                labelAr: "README & دليل التشغيل",
                labelEn: "README & Setup Guide",
              },
              {
                id: "skill" as SkillTab,
                icon: Terminal,
                labelAr: "عرض ملف SKILL.md",
                labelEn: "Inspect SKILL.md Code",
              },
              {
                id: "adapt" as SkillTab,
                icon: Languages,
                labelAr: "تحويل العربي ↔ للإنجليزي",
                labelEn: "Arabic ↔ English Blueprint",
              },
            ].map((tab) => {
              const Icon = tab.icon;
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all cursor-pointer ${
                    active
                      ? "bg-[#FF2E93] text-white shadow-[0_0_20px_rgba(255,46,147,0.35)]"
                      : "bg-white/5 text-[#A8B5C6] hover:bg-white/10 hover:text-white border border-white/10"
                  }`}
                >
                  <Icon size={15} />
                  <span>{isAr ? tab.labelAr : tab.labelEn}</span>
                </button>
              );
            })}
          </div>

          {/* Tab Panel Content */}
          <div className="p-5 sm:p-8">
            {activeTab === "guide" && (
              <div className="space-y-6">
                <div className="rounded-2xl border border-white/10 bg-black/40 p-5">
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                    <span className="text-xs font-mono uppercase tracking-wider text-[#00C2D4]">
                      {isAr ? "الوصف الكامل للمهارة · README" : "README & CAPABILITY OVERVIEW"}
                    </span>
                    <span dir="ltr" className="text-xs font-mono text-[#7B8794]">
                      {currentMeta.compatibility}
                    </span>
                  </div>
                  <p className="text-sm sm:text-base text-[#DCE4EE] leading-relaxed">
                    {isAr ? currentMeta.summaryAr : currentMeta.summaryEn}
                  </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {currentSteps.map((item) => (
                    <div
                      key={item.step}
                      className="rounded-2xl border border-white/10 bg-white/[0.02] p-5 flex flex-col justify-between gap-4 hover:border-[#00C2D4]/40 transition-colors"
                    >
                      <div>
                        <span className="inline-block font-mono text-xs font-bold px-2.5 py-1 rounded-md bg-[#00C2D4]/15 text-[#00C2D4] border border-[#00C2D4]/30 mb-3">
                          {isAr ? `خطوة ${item.step}` : `STEP ${item.step}`}
                        </span>
                        <h3 className="text-base sm:text-lg font-bold text-white mb-2">
                          {isAr ? item.titleAr : item.titleEn}
                        </h3>
                        <p className="text-xs sm:text-sm text-[#A8B5C6] leading-relaxed">
                          {isAr ? item.bodyAr : item.bodyEn}
                        </p>
                      </div>

                      <button
                        type="button"
                        dir="ltr"
                        onClick={() => handleCopySnippet(item.snippet)}
                        className="w-full text-left rounded-xl bg-black/70 border border-white/10 px-3 py-2 font-mono text-[11px] text-[#FFB400] flex items-center justify-between gap-2 hover:border-[#FFB400]/50 transition-all cursor-pointer"
                        title="Click to copy"
                      >
                        <span className="truncate">{item.snippet}</span>
                        {copiedSnippet === item.snippet ? (
                          <Check size={13} className="text-[#10B981] shrink-0" />
                        ) : (
                          <Copy size={13} className="text-[#7B8794] shrink-0" />
                        )}
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === "skill" && (
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <span className="text-xs font-mono text-[#94A3B8]">
                    {isAr
                      ? "هذا هو الملف الكامل — جاهز للنسخ المباشر داخل Claude Code أو Antigravity"
                      : "Full production SKILL.md — paste directly into your agent skills folder"}
                  </span>
                  <span dir="ltr" className="text-xs font-mono text-[#00C2D4]">
                    {currentMarkdown.split("\n").length} lines · Markdown YAML
                  </span>
                </div>
                <pre
                  dir="ltr"
                  className="rounded-2xl border border-white/15 bg-[#080B12] p-4 sm:p-6 overflow-x-auto text-xs sm:text-[13px] leading-relaxed font-mono text-[#E6EDF3] max-h-[520px]"
                >
                  <code>{currentMarkdown}</code>
                </pre>
              </div>
            )}

            {activeTab === "adapt" && (
              <div className="space-y-5">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <h3 className="text-lg font-bold text-white">
                      {isAr
                        ? "كيف نحوّل نفس الريل العربي الناجح لنسخة إنجليزية عالمية؟"
                        : "How We Transform Viral Arabic Reels Into Global English Releases"}
                    </h3>
                    <p className="text-xs sm:text-sm text-[#9CA8B9] mt-1">
                      {isAr
                        ? "نفس الكود، الكاميرا الفضائية، ومزامنة الـ 10ms — مع تعديل الخطاف والإيقاع لجمهور LinkedIn وYouTube Global."
                        : "Same spatial camera rig and 10ms DSP alignment — reframed specifically for Western YouTube Shorts & LinkedIn feeds."}
                    </p>
                  </div>

                  <div className="inline-flex rounded-xl border border-white/15 bg-black/50 p-1 shrink-0">
                    <button
                      type="button"
                      onClick={() => setAdaptFocus("ar")}
                      className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                        adaptFocus === "ar" ? "bg-[#00C2D4] text-black" : "text-[#A8B5C6] hover:text-white"
                      }`}
                    >
                      {isAr ? "تركيز: العربي" : "Focus: Arabic"}
                    </button>
                    <button
                      type="button"
                      onClick={() => setAdaptFocus("en")}
                      className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                        adaptFocus === "en" ? "bg-[#FF2E93] text-white" : "text-[#A8B5C6] hover:text-white"
                      }`}
                    >
                      {isAr ? "تركيز: الإنجليزي" : "Focus: English"}
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {AR_TO_EN_ADAPTATION.map((row) => (
                    <div
                      key={row.pillarEn}
                      className="rounded-2xl border border-white/10 bg-black/45 p-5 space-y-3"
                    >
                      <div className="text-sm font-bold text-[#FFB400]">
                        {isAr ? row.pillarAr : row.pillarEn}
                      </div>
                      <div
                        className={`rounded-xl p-3 border text-xs sm:text-sm leading-relaxed transition-all ${
                          adaptFocus === "ar"
                            ? "border-[#00C2D4]/50 bg-[#00C2D4]/10 text-white"
                            : "border-white/10 bg-white/[0.02] text-[#9CA8B9]"
                        }`}
                      >
                        <span className="font-mono text-[10px] uppercase tracking-wider text-[#00C2D4] block mb-1">
                          {isAr ? "النسخة العربية (IG / TikTok MENA)" : "Arabic Viral Track"}
                        </span>
                        {isAr ? row.arabicModeAr : row.arabicModeEn}
                      </div>

                      <div
                        className={`rounded-xl p-3 border text-xs sm:text-sm leading-relaxed transition-all ${
                          adaptFocus === "en"
                            ? "border-[#FF2E93]/50 bg-[#FF2E93]/10 text-white"
                            : "border-white/10 bg-white/[0.02] text-[#9CA8B9]"
                        }`}
                      >
                        <span className="font-mono text-[10px] uppercase tracking-wider text-[#FF2E93] block mb-1">
                          {isAr ? "النسخة الإنجليزية (LinkedIn / Shorts Global)" : "English Global Track"}
                        </span>
                        {isAr ? row.englishModeAr : row.englishModeEn}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* SECTION 2: YOUTUBE & REELS SHOWCASE GRID */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 pb-16">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-8">
          <div>
            <span className="inline-flex items-center gap-1.5 text-xs font-mono uppercase tracking-widest text-[#FF2E93] mb-2">
              <Film size={14} />
              <span>{isAr ? "معرض الأعمال والقناة · HARFEN SHOWCASE" : "LIVE SHOWCASE & YOUTUBE FEED"}</span>
            </span>
            <h2 className="text-2xl sm:text-4xl font-bold text-white">
              {isAr
                ? "شاهد كيف تطبق هذه المهارات على أرض الواقع"
                : "See These 2D + 3D Systems Running Live"}
            </h2>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <a
              href={HARFEN_CHANNEL_CONFIG.youtubeChannelUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-mono font-bold bg-[#FF0000] text-white hover:bg-[#D90000] transition-all shadow-[0_0_20px_rgba(255,0,0,0.3)]"
            >
              <YouTubeBadgeIcon size={16} inverted />
              <span>{isAr ? "اشترك في قناة YouTube" : "Subscribe on YouTube"}</span>
              <ExternalLink size={12} />
            </a>

            <a
              href={HARFEN_CHANNEL_CONFIG.instagramUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-mono font-bold bg-white/5 border border-white/15 text-[#E6EDF3] hover:bg-white/15 transition-all"
            >
              <span>@harfenwlaken</span>
              <ExternalLink size={12} />
            </a>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {HARFEN_VIDEOS.map((item) => (
            <div
              key={item.id}
              className="group rounded-2xl border border-white/10 bg-white/[0.025] overflow-hidden flex flex-col justify-between hover:border-white/30 transition-all"
            >
              <div className="relative aspect-[9/16] bg-black overflow-hidden">
                <img
                  src={item.poster}
                  alt={isAr ? item.titleAr : item.titleEn}
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/20 to-black/30" />

                <div
                  className="absolute top-3 start-3 px-2.5 py-1 rounded-full text-[10px] font-mono font-bold text-black"
                  style={{ backgroundColor: item.accent }}
                >
                  {isAr ? item.badgeAr : item.badgeEn}
                </div>

                <div
                  dir="ltr"
                  className="absolute top-3 end-3 px-2 py-1 rounded-md bg-black/75 border border-white/15 text-[10px] font-mono text-white"
                >
                  {item.duration}
                </div>

                <div className="absolute inset-x-0 bottom-0 p-4">
                  <h3 className="text-base font-bold text-white leading-snug mb-1.5">
                    {isAr ? item.titleAr : item.titleEn}
                  </h3>
                  <p className="text-xs text-[#B8C4D4] line-clamp-3 leading-relaxed mb-3">
                    {isAr ? item.taglineAr : item.taglineEn}
                  </p>

                  {(item.mp4Url || item.youtubeId) ? (
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => {
                          setPlayerMode(item.mp4Url ? "mp4" : "youtube");
                          setActiveVideo(item);
                        }}
                        className="flex-1 inline-flex items-center justify-center gap-1.5 py-2.5 px-2.5 rounded-xl text-[11px] font-mono font-bold bg-white text-black hover:bg-[#00C2D4] transition-all cursor-pointer whitespace-nowrap"
                      >
                        <Play size={13} fill="currentColor" />
                        <span>{isAr ? (item.mp4Url ? "تشغيل 4K هنا" : "تشغيل هنا") : item.mp4Url ? "Play 4K Here" : "Play Here"}</span>
                      </button>

                      <a
                        href={item.watchUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-1 inline-flex items-center justify-center gap-1.5 py-2.5 px-2.5 rounded-xl text-[11px] font-mono font-bold bg-[#FF0000] text-white hover:bg-[#CC0000] transition-all shadow-[0_0_16px_rgba(255,0,0,0.3)] whitespace-nowrap"
                      >
                        <YouTubeBadgeIcon size={15} inverted />
                        <span>{isAr ? "يوتيوب" : "YouTube"}</span>
                        <ExternalLink size={11} />
                      </a>
                    </div>
                  ) : (
                    <a
                      href={item.watchUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="w-full inline-flex items-center justify-center gap-2 py-2.5 rounded-xl text-xs font-mono font-bold bg-[#FF0000] text-white hover:bg-[#CC0000] transition-all shadow-[0_0_18px_rgba(255,0,0,0.3)]"
                    >
                      <YouTubeBadgeIcon size={16} inverted />
                      <span>{isAr ? "شاهد على يوتيوب" : "Watch on YouTube"}</span>
                      <ExternalLink size={12} />
                    </a>
                  )}
                </div>
              </div>

              <div className="px-3.5 py-3 border-t border-white/10 flex flex-wrap gap-1.5" dir="ltr">
                {item.tags.map((tag) => (
                  <span
                    key={tag}
                    className="px-2 py-0.5 rounded-md bg-white/5 border border-white/10 text-[10px] font-mono text-[#A8B5C6]"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* SECTION 3: LIVING PORTAL UPDATES + SERVICES CTA */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 pb-20 space-y-10">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {HARFEN_PORTAL_UPDATES.map((upd) => (
            <div
              key={upd.version}
              className="rounded-2xl border border-white/12 bg-white/[0.03] p-6 space-y-2.5"
            >
              <div className="flex items-center justify-between gap-2">
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-mono font-bold ${
                    upd.status === "live"
                      ? "bg-[#10B981]/20 text-[#10B981] border border-[#10B981]/40"
                      : "bg-[#FFB400]/20 text-[#FFB400] border border-[#FFB400]/40"
                  }`}
                >
                  {upd.version} · {upd.status === "live" ? (isAr ? "متاح الآن" : "LIVE") : isAr ? "التحديث القادم" : "NEXT DROP"}
                </span>
                <span dir="ltr" className="text-xs font-mono text-[#738091]">
                  {upd.date}
                </span>
              </div>
              <h3 className="text-base sm:text-lg font-bold text-white">
                {isAr ? upd.titleAr : upd.titleEn}
              </h3>
              <p className="text-xs sm:text-sm text-[#A8B5C6] leading-relaxed">
                {isAr ? upd.detailAr : upd.detailEn}
              </p>
            </div>
          ))}
        </div>

        {/* Direct CTA Banner */}
        <div className="rounded-3xl border border-[#00C2D4]/35 bg-gradient-to-br from-[#00C2D4]/10 via-[#050505] to-[#FF2E93]/10 p-7 sm:p-10 text-center space-y-5">
          <h2 className="text-2xl sm:text-4xl font-bold text-white">
            {isAr
              ? "عايز فيديو 4K مخصص لبيزنسك أو أتمتة بالذكاء الاصطناعي؟"
              : "Want a Custom 4K 2D+3D Reel or AI Automation System?"}
          </h2>
          <p className="max-w-2xl mx-auto text-xs sm:text-base text-[#B8C4D4] leading-relaxed">
            {isAr
              ? "بنبني أنظمة أتمتة ذكية، مواقع عالية التحويل، وفيديوهات 2D+3D سينمائية بالكامل لبراندك — ولو بتطبق المهارة وعندك أي استفسار، تواصل معانا مباشرة وهنساعدك."
              : "We engineer autonomous AI workflows, high-converting Next.js sites, and bespoke 4K spatial motion commercials — or DM us anytime with questions while testing the skill."}
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
            <a
              href={HARFEN_CHANNEL_CONFIG.instagramDmUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-full text-xs sm:text-sm font-bold bg-[#00C2D4] text-black hover:bg-white transition-all shadow-[0_0_30px_rgba(0,194,212,0.4)]"
            >
              <MessageCircle size={16} />
              <span>{isAr ? "تواصل عبر رسائل انستجرام (@harfenwlaken)" : "DM @harfenwlaken on Instagram"}</span>
            </a>

            {HARFEN_CHANNEL_CONFIG.whatsappUrl && (
              <a
                href={HARFEN_CHANNEL_CONFIG.whatsappUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-full text-xs sm:text-sm font-bold bg-[#10B981] text-black hover:bg-white transition-all"
              >
                <MessageCircle size={16} />
                <span>{isAr ? "واتساب مباشر" : "WhatsApp Direct"}</span>
              </a>
            )}

            <a
              href={`mailto:${HARFEN_CHANNEL_CONFIG.contactEmail}`}
              onClick={handleContactEmailClick}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-full text-xs sm:text-sm font-bold bg-[#FFB400]/15 border border-[#FFB400]/40 text-[#FFB400] hover:bg-[#FFB400] hover:text-black transition-all cursor-pointer"
            >
              {copiedEmail ? <Check size={15} /> : <Mail size={15} />}
              <span dir="ltr">
                {copiedEmail
                  ? isAr
                    ? `تم نسخ الإيميل ✓ (${HARFEN_CHANNEL_CONFIG.contactEmail})`
                    : `Copied ✓ ${HARFEN_CHANNEL_CONFIG.contactEmail}`
                  : HARFEN_CHANNEL_CONFIG.contactEmail}
              </span>
            </a>

            <a
              href={HARFEN_CHANNEL_CONFIG.upworkUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-full text-xs sm:text-sm font-bold bg-white/10 border border-white/25 text-white hover:bg-white/20 transition-all"
            >
              <span>{isAr ? "التوظيف الرسمي عبر Upwork" : "Contract via Upwork"}</span>
              <ExternalLink size={14} />
            </a>
          </div>
        </div>
      </section>

      {/* Inline 4K MP4 / YouTube Modal Player */}
      {activeVideo && (activeVideo.mp4Url || activeVideo.youtubeId) && (
        <div
          className="fixed inset-0 z-50 bg-black/90 backdrop-blur-xl flex items-center justify-center p-4"
          onClick={() => setActiveVideo(null)}
        >
          <div
            className="relative w-full max-w-sm rounded-3xl border border-white/20 bg-[#080B12] overflow-hidden shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between px-4 py-3 border-b border-white/10 gap-2">
              <span className="text-xs font-bold text-white truncate">
                {isAr ? activeVideo.titleAr : activeVideo.titleEn}
              </span>
              <button
                type="button"
                onClick={() => setActiveVideo(null)}
                className="p-1.5 rounded-lg bg-white/10 text-white hover:bg-white/20 cursor-pointer shrink-0"
              >
                <X size={16} />
              </button>
            </div>

            {activeVideo.mp4Url && activeVideo.youtubeId && (
              <div className="px-3 py-2 border-b border-white/10 bg-black/60 flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setPlayerMode("mp4")}
                  className={`flex-1 py-1.5 rounded-lg text-[11px] font-mono font-bold transition-all cursor-pointer ${
                    playerMode === "mp4" ? "bg-[#00C2D4] text-black" : "bg-white/5 text-[#A8B5C6] hover:text-white"
                  }`}
                >
                  {isAr ? "ملف 4K المباشر" : "4K Master MP4"}
                </button>
                <button
                  type="button"
                  onClick={() => setPlayerMode("youtube")}
                  className={`flex-1 py-1.5 rounded-lg text-[11px] font-mono font-bold transition-all cursor-pointer ${
                    playerMode === "youtube" ? "bg-[#FF0000] text-white" : "bg-white/5 text-[#A8B5C6] hover:text-white"
                  }`}
                >
                  YouTube Shorts
                </button>
              </div>
            )}

            <div className="aspect-[9/16] w-full bg-black">
              {activeVideo.mp4Url && (playerMode === "mp4" || !activeVideo.youtubeId) ? (
                <video
                  key={activeVideo.mp4Url}
                  src={activeVideo.mp4Url}
                  poster={activeVideo.poster}
                  controls
                  autoPlay
                  playsInline
                  preload="metadata"
                  className="w-full h-full object-contain bg-black"
                />
              ) : (
                <iframe
                  src={`https://www.youtube-nocookie.com/embed/${activeVideo.youtubeId}?autoplay=1&rel=0`}
                  title={activeVideo.titleEn}
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                  allowFullScreen
                  className="w-full h-full border-0"
                />
              )}
            </div>
            <div className="p-3 border-t border-white/10 bg-[#050505] flex items-center gap-2">
              {activeVideo.mp4Url && (
                <a
                  href={activeVideo.mp4Url}
                  download
                  className="flex-1 inline-flex items-center justify-center gap-1.5 py-2.5 px-2 rounded-xl text-[11px] font-mono font-bold bg-white/10 border border-white/20 text-white hover:bg-white/20 transition-all"
                >
                  <Download size={13} />
                  <span>{isAr ? "تحميل 4K" : "Download 4K"}</span>
                </a>
              )}
              <a
                href={activeVideo.watchUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="flex-1 inline-flex items-center justify-center gap-1.5 py-2.5 px-2 rounded-xl text-[11px] font-mono font-bold bg-[#FF0000] text-white hover:bg-[#CC0000] transition-all"
              >
                <YouTubeBadgeIcon size={15} inverted />
                <span>
                  {isAr ? "شاهد على يوتيوب" : "Watch on YouTube"}
                </span>
                <ExternalLink size={11} />
              </a>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
