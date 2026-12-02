import { useLayoutEffect, useRef, useState, type CSSProperties } from "react";
import {
  ArrowUpRight,
  Award,
  BookOpen,
  ChevronDown,
  FileCheck,
  FileText,
  Github,
  Mic,
  Newspaper,
  Plane,
  type LucideIcon,
} from "lucide-react";
import { news, type NewsItem, type NewsType } from "@/content";
import FadeIn from "./FadeIn";

/** Number of items shown before "Show older news". */
const INITIAL_COUNT = 4;
/** Only the newest item is highlighted as recent, and only while it is younger than this (unless `highlight` is set). */
const RECENT_DAYS = 90;

/** Category label, icon and text colour per news type. */
const TYPES: Record<NewsType, { label: string; icon: LucideIcon; color: string }> = {
  paper: { label: "Paper Accepted", icon: FileCheck, color: "text-accent" },
  preprint: { label: "New Preprint", icon: FileText, color: "text-amber-700 dark:text-amber-400" },
  visit: { label: "Research Stay", icon: Plane, color: "text-sky-700 dark:text-sky-400" },
  code: { label: "Code Release", icon: Github, color: "text-violet-700 dark:text-violet-400" },
  talk: { label: "Talk", icon: Mic, color: "text-rose-700 dark:text-rose-400" },
  award: { label: "Award", icon: Award, color: "text-amber-700 dark:text-amber-400" },
  other: { label: "News", icon: Newspaper, color: "text-muted-foreground" },
};

const parseDate = (date: string) => {
  const [y, m, d] = date.split("-").map(Number);
  return { parsed: new Date(y, (m || 1) - 1, d || 1), hasMonth: !!m, hasDay: !!d };
};

const formatDate = (date: string) => {
  const { parsed, hasMonth, hasDay } = parseDate(date);
  return parsed.toLocaleDateString("en-US", {
    year: "numeric",
    month: hasMonth ? "long" : undefined,
    day: hasDay ? "numeric" : undefined,
  });
};

const isRecent = (item: NewsItem, isNewest: boolean) => {
  if (item.highlight !== undefined) return item.highlight;
  if (!isNewest) return false;
  const ageDays = (Date.now() - parseDate(item.date).parsed.getTime()) / 86_400_000;
  return ageDays <= RECENT_DAYS;
};

const imageSrc = (image: string) => (/^(https?:)?\//.test(image) ? image : `/${image}`);

const linkIcon = (label: string) => {
  const l = label.toLowerCase();
  if (l.includes("code") || l.includes("github")) return Github;
  if (l.includes("paper") || l.includes("arxiv")) return BookOpen;
  return ArrowUpRight;
};

/** Shown when a post has no image: same 5:4 frame, tinted, with the type's icon. */
const FallbackTile = ({ item }: { item: NewsItem }) => {
  const { icon: Icon, label } = TYPES[item.type];
  return (
    <div
      className="relative w-full h-full flex flex-col items-center justify-center gap-1.5 bg-gradient-to-br from-accent/25 via-accent/5 to-secondary text-accent"
      aria-hidden
    >
      <div
        className="absolute inset-0 opacity-[0.35]"
        style={{
          backgroundImage: "radial-gradient(hsl(var(--accent) / 0.35) 1px, transparent 1px)",
          backgroundSize: "14px 14px",
        }}
      />
      <div className="relative w-10 h-10 rounded-full bg-background/80 border border-accent/20 flex items-center justify-center shadow-sm">
        <Icon size={18} strokeWidth={1.75} />
      </div>
      <span className="relative font-display text-sm tracking-wide uppercase text-accent/80">
        {item.badge || label}
      </span>
    </div>
  );
};

const NewsLinks = ({ item }: { item: NewsItem }) =>
  item.links && item.links.length > 0 ? (
    <div className="flex flex-wrap gap-1.5 shrink-0">
      {item.links.map((link) => {
        const Icon = linkIcon(link.label);
        return (
          <a
            key={link.href}
            href={link.href}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 h-6 text-[11px] font-medium px-2.5 rounded-full border border-accent/30 bg-accent/10 text-accent hover:bg-accent/20 transition-colors"
          >
            <Icon size={12} />
            <span>{link.label}</span>
          </a>
        );
      })}
    </div>
  ) : null;

const NewsCard = ({ item, index }: { item: NewsItem; index: number }) => {
  const type = TYPES[item.type];
  const TypeIcon = type.icon;
  const recent = isRecent(item, index === 0);

  const contentRef = useRef<HTMLDivElement>(null);
  const textRef = useRef<HTMLParagraphElement>(null);
  const [expanded, setExpanded] = useState(false);
  const [overflows, setOverflows] = useState(false);
  const [imageHeight, setImageHeight] = useState<number | null>(null);

  // On wider screens the image is exactly as tall as the (collapsed) text block next to it.
  // Measured rather than done in CSS, since the headline may wrap and the "Read more" toggle may appear.
  useLayoutEffect(() => {
    const content = contentRef.current;
    const text = textRef.current;
    if (!content || !text || expanded) return;
    const measure = () => {
      setOverflows(text.scrollHeight > text.clientHeight + 1);
      setImageHeight(content.offsetHeight);
    };
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(content);
    return () => observer.disconnect();
  }, [expanded]);

  const imageStyle = imageHeight
    ? ({ "--news-img-h": `${imageHeight}px` } as CSSProperties)
    : undefined;

  return (
    <FadeIn delay={Math.min(index, 3) * 0.08}>
      <article
        className={`group flex flex-col sm:flex-row sm:items-start gap-4 sm:gap-5 p-4 rounded-lg border transition-all duration-300 hover:shadow-md hover:shadow-accent/5 ${
          recent
            ? "border-accent/40 bg-gradient-to-br from-accent/10 via-transparent to-transparent hover:border-accent/60"
            : "border-border hover:border-accent/40"
        }`}
      >
        <div
          style={imageStyle}
          className="shrink-0 w-full aspect-[5/4] sm:h-[var(--news-img-h,7rem)] sm:w-auto rounded-md overflow-hidden border border-border bg-secondary"
        >
          {item.image ? (
            <img
              src={imageSrc(item.image)}
              alt=""
              loading="lazy"
              className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-[1.03]"
            />
          ) : (
            <FallbackTile item={item} />
          )}
        </div>

        <div ref={contentRef} className="flex flex-col min-w-0 flex-1">
          <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2 mb-1">
            <div className="flex flex-wrap items-center gap-x-2 gap-y-1 min-h-6 text-[11px] font-semibold uppercase tracking-wider">
              <span className={`inline-flex items-center gap-1.5 ${type.color}`}>
                <TypeIcon size={13} strokeWidth={2} />
                {item.badge || type.label}
              </span>
              <span className="text-muted-foreground/50">·</span>
              <time dateTime={item.date} className="text-muted-foreground">
                {formatDate(item.date)}
              </time>
              {recent && (
                <span className="ml-1 text-[10px] font-bold tracking-wider px-1.5 py-0.5 rounded bg-accent text-accent-foreground">
                  NEW
                </span>
              )}
            </div>
            <NewsLinks item={item} />
          </div>
          <h3 className="text-base font-semibold text-foreground leading-snug mb-0.5">{item.headline}</h3>
          <p
            ref={textRef}
            className={`text-sm text-muted-foreground leading-snug min-h-[2.75em] ${expanded ? "" : "line-clamp-2"}`}
          >
            {item.text}
          </p>
          {(overflows || expanded) && (
            <button
              onClick={() => setExpanded(!expanded)}
              className="self-start inline-flex items-center gap-1 text-xs text-accent hover:text-accent/80 font-medium mt-0.5 transition-colors"
            >
              <span>{expanded ? "Show less" : "Read more"}</span>
              <ChevronDown size={12} className={`transition-transform duration-200 ${expanded ? "rotate-180" : ""}`} />
            </button>
          )}
        </div>
      </article>
    </FadeIn>
  );
};

const NewsSection = () => {
  const [showAll, setShowAll] = useState(false);
  if (news.length === 0) return null;

  const sorted = [...news].sort((a, b) => b.date.localeCompare(a.date));
  const visible = showAll ? sorted : sorted.slice(0, INITIAL_COUNT);
  const hidden = sorted.length - INITIAL_COUNT;

  return (
    <section id="news" className="pt-4 pb-16">
      <div className="max-w-5xl mx-auto px-6">
        <FadeIn>
          <h2 className="section-heading">News</h2>
          <div className="section-heading-rule" />
        </FadeIn>
        <div className="grid gap-3">
          {visible.map((item, i) => (
            <NewsCard key={`${item.date}-${item.headline}`} item={item} index={i} />
          ))}
        </div>
        {hidden > 0 && (
          <button
            onClick={() => setShowAll(!showAll)}
            className="inline-flex items-center gap-1 text-xs text-accent hover:text-accent/80 font-medium mt-4 transition-colors"
          >
            <span>{showAll ? "Show less" : `Show older news (${hidden})`}</span>
            <ChevronDown size={12} className={`transition-transform duration-200 ${showAll ? "rotate-180" : ""}`} />
          </button>
        )}
      </div>
    </section>
  );
};

export default NewsSection;
