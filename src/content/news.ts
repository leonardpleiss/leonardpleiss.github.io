export type NewsType = "paper" | "preprint" | "visit" | "code" | "talk" | "award" | "other";

export interface NewsLink {
  /** Button text. "Paper" and "Code" get matching icons automatically. */
  label: string;
  href: string;
}

export interface NewsItem {
  /** Short headline, e.g. "Paper accepted at NeurIPS 2026" */
  headline: string;
  /** ISO date: "YYYY-MM-DD" or "YYYY-MM" (month only). Items are sorted newest first automatically. */
  date: string;
  /** Kind of news: sets the category label, its colour and icon, and the fallback tile when there is no image. */
  type: NewsType;
  /** Optional custom category label. Normally leave it out: the type sets it ("Paper Accepted", "New Preprint", "Research Stay", ...). */
  badge?: string;
  /** One or two sentences. */
  text: string;
  /** Optional image, placed in public/news/. Best at 5:4 (e.g. 640x512). Without one, a tile with the type's icon is shown. */
  image?: string;
  /** Optional link buttons. */
  links?: NewsLink[];
  /** Force the "recent" highlight on (true) or off (false). By default, only the newest entry is highlighted, if it is from the last 90 days. */
  highlight?: boolean;
}

/**
 * News entries. Order doesn't matter: they are sorted by date (newest first).
 * To hide an entry without deleting it, prefix each of its lines with // (see the first entry).
 */
export const news: NewsItem[] = [
  // {
  //   headline: "Co-Design Gym code is now public",
  //   date: "2026-12",
  //   type: "code",
  //   text: "The full Co-Design Gym suite is now open source: 20 environment families and 85+ presets for jointly optimizing embodiment and policy.",
  //   image: "news/codesign_gym.png",
  //   links: [
  //     { label: "Code", href: "https://github.com/..." }, // TODO: add repository URL
  //     { label: "Paper", href: "https://arxiv.org/abs/2610.02366" },
  //   ],
  // },
  {
    headline: "Presenting at NeurIPS Paris and the ELLIS UnConference",
    date: "2026-12-08",
    type: "talk",
    badge: "Conference",
    image: "news/neurips_paris.png",
    text: "At the ELLIS UnConference (Dec 8) I'll present ReaPER again. At NeurIPS Paris I'll present posters on the chess paper (Wed Dec 9, 15:00–17:00, #P236) and TARL (Fri Dec 11, 15:00–17:00, #P138), both at the Palais des Congrès.",
    links: [
      { label: "TARL Poster", href: "https://neurips.cc/virtual/2026/poster/150631" },
      { label: "Chess Poster", href: "https://neurips.cc/virtual/2026/poster/153573" },
      { label: "UnConference", href: "https://ellis.eu/events/ellis-unconference-2026" },
    ],
  },
  {
    headline: "Co-Design Gym is on arXiv",
    date: "2026-10-01",
    type: "preprint",
    text: "A unified benchmark for embodiment-policy co-optimization: 20 environment families and 85+ co-design presets, developed with the Resilient Autonomous Learning Lab at Cambridge.",
    image: "news/codesign_gym.png",
    links: [{ label: "Paper", href: "https://arxiv.org/abs/2610.02366" }],
  },
  {
    headline: "Target-Aligned Reinforcement Learning accepted at NeurIPS 2026",
    date: "2026-09-24",
    type: "paper",
    text: "TARL emphasizes transitions where target and online network agree, easing the stability-recency tradeoff of target networks. Joint work with James Harrison and Maximilian Schiffer.",
    image: "news/tarl.png",
    links: [
      { label: "Paper", href: "https://arxiv.org/abs/2603.29501" },
      { label: "Code", href: "https://github.com/leonardpleiss/TARL" },
    ],
  },
  {
    headline: "Disentangling generalization and memorization in LLMs accepted at NeurIPS 2026",
    date: "2026-09-24",
    type: "paper",
    text: "Using chess as a testbed, we show that LLM performance collapses towards random play on positions far from the training distribution. Joint work with Maximilian Schiffer and Robert K. von Weizsäcker.",
    image: "news/disentangling.png",
    links: [
      { label: "Paper", href: "https://arxiv.org/abs/2601.16823" },
      { label: "Code", href: "https://github.com/leonardpleiss/chess_llm_generalization" },
    ],
  },
  {
    headline: "Visiting Researcher at MIT",
    date: "2026-09-15",
    type: "visit",
    text: "Started a research stay at MIT's Laboratory for Information and Decision Systems, working with Prof. Gioele Zardini on multi-agent orchestration for language models.",
    image: "news/mit.png",
    links: [{ label: "Lab", href: "https://zardini.mit.edu/" }],
  },
  {
    headline: "Visiting Researcher at the University of Cambridge",
    date: "2026-07-01",
    type: "visit",
    text: "Started a research stay in the Resilient Autonomous Learning Lab, working with Prof. Rika Antonova on reinforcement learning and co-design.",
    image: "news/cambridge.png",
    links: [{ label: "Lab", href: "https://camral.github.io/" }],
  },
  {
    headline: "Synthetic Monitoring Environments accepted at RLC 2026",
    date: "2026-05-08",
    type: "paper",
    text: "An infinite suite of configurable continuous-control tasks with known optimal policies, enabling exact regret and in- vs. out-of-distribution evaluation of RL agents.",
    image: "news/sme.png",
    links: [
      { label: "Paper", href: "https://arxiv.org/abs/2603.06252" },
      { label: "Code", href: "https://github.com/leonardpleiss/sme-rl" },
    ],
  },
  {
    headline: "ReaPER accepted at ICLR 2026",
    date: "2026-01-25",
    type: "paper",
    text: "Reliability-adjusted Prioritized Experience Replay accounts for how reliable TD targets are when prioritizing transitions, outperforming PER across Atari-10 and classic control.",
    image: "news/reaper.png",
    links: [
      { label: "Paper", href: "https://arxiv.org/abs/2506.18482" },
      { label: "Code", href: "https://github.com/leonardpleiss/ReaPER" },
    ],
  },
];
