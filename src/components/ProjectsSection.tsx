import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Github, BookOpen, ChevronDown, Maximize2 } from "lucide-react";
import { Dialog, DialogContent, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { projects, profile } from "@/content";
import FadeIn from "./FadeIn";

const AuthorList = ({ authors }: { authors: string }) => {
  const ownerName = profile.name;
  const parts = authors.split(ownerName);
  if (parts.length === 1) return <span>{authors}</span>;
  return (
    <span>
      {parts.map((part, i) => (
        <span key={i}>
          {part}
          {i < parts.length - 1 && (
            <span className="underline underline-offset-2">{ownerName}</span>
          )}
        </span>
      ))}
    </span>
  );
};

const ProjectMedia = ({ src, title }: { src: string; title: string }) => {
  const hd = src.replace(/\.gif$/, "-hd.gif");
  return (
  <Dialog>
    <DialogTrigger asChild>
      <button
        type="button"
        aria-label={`Enlarge animation for ${title}`}
        className="group relative block w-full overflow-hidden rounded-md border border-border bg-[#f7f5f0] focus:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      >
        <img
          src={src}
          alt={`Animated overview of ${title}`}
          className="block w-full aspect-video object-cover transition-transform duration-500 group-hover:scale-[1.02]"
          loading="lazy"
        />
        <span className="absolute bottom-2 right-2 inline-flex h-7 w-7 items-center justify-center rounded-full bg-background/85 text-muted-foreground opacity-0 shadow-sm transition-opacity duration-200 group-hover:opacity-100 group-focus-visible:opacity-100">
          <Maximize2 size={13} />
        </span>
      </button>
    </DialogTrigger>
    <DialogContent className="max-w-5xl w-[94vw] p-0 overflow-hidden border-border bg-[#f7f5f0]">
      <DialogTitle className="sr-only">{title}</DialogTitle>
      <img src={hd} alt={`Animated overview of ${title}`} className="block w-full h-auto" />
    </DialogContent>
  </Dialog>
  );
};

const LINE_HEIGHT = 22.75; // text-sm (14px) x leading-relaxed (1.625)

const useIsDesktop = () => {
  const query = "(min-width: 768px)";
  const [isDesktop, setIsDesktop] = useState(
    () => typeof window !== "undefined" && window.matchMedia(query).matches,
  );
  useEffect(() => {
    const mq = window.matchMedia(query);
    const onChange = () => setIsDesktop(mq.matches);
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);
  return isDesktop;
};

const linkClass =
  "inline-flex items-center gap-1 align-[-2px] text-sm font-medium text-accent underline-offset-4 hover:underline";

const ProjectCard = ({ project, index }: { project: typeof projects[0]; index: number }) => {
  const [expanded, setExpanded] = useState(false);
  const isDesktop = useIsDesktop();
  const abstractBox = useRef<HTMLDivElement>(null);
  const [lines, setLines] = useState(0);

  // Desktop, collapsed: the text column spans exactly the height of the animation. Title, authors and
  // venue sit at the top edge, tags at the bottom edge; the abstract teaser gets whatever whole lines
  // fit in between (possibly none). The teaser is absolutely positioned so it never stretches the card.
  const pinned = Boolean(project.image) && isDesktop && !expanded;
  useLayoutEffect(() => {
    if (!pinned || !abstractBox.current) return;
    const el = abstractBox.current;
    const measure = () => setLines(Math.floor((el.clientHeight + 2) / LINE_HEIGHT));
    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    return () => ro.disconnect();
  }, [pinned]);

  const clamp = expanded ? undefined : pinned ? lines : 3;
  const showAbstract = expanded || !pinned || lines > 0;

  return (
    <FadeIn delay={index * 0.1}>
      <article className="border border-border rounded-lg overflow-hidden transition-all duration-300 hover:border-accent/40 hover:shadow-md hover:shadow-accent/5">
        <div className={`p-5 md:p-6 ${project.image ? "md:grid md:grid-cols-[minmax(0,1fr)_minmax(0,2fr)] md:gap-7" : ""}`}>
          {project.image && (
            <div className={`mb-5 md:mb-0 ${expanded ? "md:self-start" : "md:self-center"}`}>
              <ProjectMedia src={project.image} title={project.title} />
            </div>
          )}
          <div className="flex min-w-0 flex-col gap-2">
            <header className="space-y-1">
              <h3 className="text-base font-semibold text-foreground leading-snug">{project.title}</h3>
              <p className="text-sm text-muted-foreground">
                <AuthorList authors={project.authors} />
              </p>
              <p className="text-sm">
                <span className="text-accent font-medium">{project.venue || "Preprint"}</span>
                <span className="text-muted-foreground mx-1.5">·</span>
                <span className="text-muted-foreground">{project.year}</span>
                {project.github && (
                  <>
                    <span className="text-muted-foreground mx-1.5">·</span>
                    <a href={project.github} target="_blank" rel="noopener noreferrer" className={linkClass}>
                      <Github size={13} />Code
                    </a>
                  </>
                )}
                {project.paper && (
                  <>
                    <span className="text-muted-foreground mx-1.5">·</span>
                    <a href={project.paper} target="_blank" rel="noopener noreferrer" className={linkClass}>
                      <BookOpen size={13} />Paper
                    </a>
                  </>
                )}
              </p>
            </header>

            <div ref={abstractBox} className={pinned ? "relative flex-1 min-h-0" : ""}>
              {showAbstract && (
                <p
                  className={`text-sm text-muted-foreground leading-relaxed ${pinned ? "absolute inset-x-0 top-0" : ""}`}
                  style={clamp ? { display: "-webkit-box", WebkitBoxOrient: "vertical", WebkitLineClamp: clamp, overflow: "hidden" } : undefined}
                >
                  {project.description}
                </p>
              )}
            </div>

            <div className="flex items-center gap-3">
              <div className="flex flex-1 min-w-0 flex-wrap items-center gap-2">
                {project.tags.map((tag) => (
                  <span key={tag} className="text-xs px-2.5 py-1 rounded-full bg-secondary text-secondary-foreground font-medium">
                    {tag}
                  </span>
                ))}
              </div>
              <button
                onClick={() => setExpanded(!expanded)}
                className="inline-flex shrink-0 items-center gap-1 text-xs text-accent hover:text-accent/80 font-medium transition-colors"
              >
                <span>{expanded ? "Less" : "Abstract"}</span>
                <ChevronDown size={12} className={`transition-transform duration-200 ${expanded ? "rotate-180" : ""}`} />
              </button>
            </div>
          </div>
        </div>
      </article>
    </FadeIn>
  );
};

const ProjectsSection = () => (
  <section id="projects" className="py-16 bg-card/50">
    <div className="max-w-5xl mx-auto px-6">
      <FadeIn>
        <h2 className="section-heading">Selected Publications</h2>
        <div className="section-heading-rule" />
      </FadeIn>
      <div className="grid gap-8">
        {projects.map((project, i) => (
          <ProjectCard key={project.title} project={project} index={i} />
        ))}
      </div>
    </div>
  </section>
);

export default ProjectsSection;
