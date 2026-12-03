export interface Project {
  title: string;
  authors: string;
  description: string;
  tags: string[];
  venue?: string;
  paper?: string;
  github?: string;
  image?: string;
  year: string;
}

export const projects: Project[] = [
  {
    title: "Target-Aligned Reinforcement Learning",
    authors: "Leonard S. Pleiss, James Harrison, Maximilian Schiffer",
    description:
      "Many value-based deep reinforcement learning algorithms rely on target networks - lagged copies of the online network - to stabilize training. While effective, this mechanism introduces a fundamental stability-recency tradeoff: slower target updates improve stability but reduce the recency of learning signals, hindering convergence speed. We propose Target-Aligned Reinforcement Learning (TARL), a simple drop-in refinement for existing algorithms that emphasizes transitions for which the target and online network estimates are highly aligned. By focusing updates on well-aligned targets, TARL mitigates the adverse effects of stale target estimates while retaining the stabilizing benefits of target networks. We empirically demonstrate consistent improvements within discrete and continuous control algorithms across various benchmark environments without any hyperparameter tuning, including a 38.18% peak score gain on Atari-10, while incurring less than a 4% increase in wall-clock time.",
    tags: ["Reinforcement Learning", "Target Network"],
    venue: "Conference on Neural Information Processing Systems",
    paper: "https://arxiv.org/abs/2603.29501",
    github: "https://github.com/leonardpleiss/TARL",
    image: "/gifs/tarl.gif",
    year: "2026",
  },
  
  {
    title: "Disentangling generalization and memorization in large language models using chess",
    authors: "Leonard S. Pleiss, Maximilian Schiffer, Robert K. von Weizsäcker",
    description:
      "Large Language Models (LLMs) exhibit remarkable capabilities, yet it remains unclear to what extent these reflect sophisticated recall (traditionally attributed to crystallized intelligence) or reasoning ability (attributed attributed to fluid intelligence). We introduce chess as a controlled testbed aimed at disentangling these faculties. Leveraging the game’s structure and scalable engine evaluations, we construct a taxonomy of positions varying in training corpus proximity--ranging from common states solvable by memorization to completely novel ones requiring first-principles reasoning. Crucially, our approach achieves this distinction without requiring explicit knowledge of the models' training data. Applying this taxonomy, we combine a longitudinal analysis of the GPT lineage with a rigorous evaluation of contemporary models, including Claude Opus and Gemini. Our analysis reveals a clear gradient: performance consistently degrades as the density of relevant priors decreases. Notably, for tasks with few relevant priors, performance regresses to the random-play baseline. While newer models improve, progress slows significantly for tasks outside the training distribution. Furthermore, while reasoning-augmented inference improves performance, its marginal benefit per token decreases in the absence of relevant priors. These results suggest limitations in systematic generalization, highlighting the need for mechanisms beyond scale to achieve robust performance when deprived of relevant priors.",
    tags: ["Large Language Models", "Generalization", "Benchmark", "Chess"],
    venue: "Conference on Neural Information Processing Systems",
    paper: "https://arxiv.org/abs/2601.16823",
    github: "https://github.com/leonardpleiss/chess_llm_generalization",
    image: "/gifs/chess_llm.gif",
    year: "2026",
  },
  
  {
    title: "Synthetic Monitoring Environments for Reinforcement Learning",
    authors: "Leonard S. Pleiss, Carolin Schmidt, Maximilian Schiffer",
    description:
      "Reinforcement Learning (RL) lacks benchmarks that enable precise, white-box diagnostics of agent behavior. Current environments often entangle complexity factors and lack ground-truth optimality metrics, making it difficult to isolate why algorithms fail. We introduce Synthetic Monitoring Environments (SMEs), an infinite suite of continuous control tasks. SMEs provide fully configurable task characteristics and known optimal policies. As such, SMEs allow for the exact calculation of instantaneous regret. Their rigorous geometric state space bounds allow for systematic within-distribution (WD) and out-of-distribution (OOD) evaluation. We demonstrate the framework’s benefit through multidimensional ablations of PPO, TD3, and SAC, revealing how specific environmental properties - such as action or state space size, reward sparsity and complexity of the optimal policy - impact WD and OOD performance. We thereby show that SMEs offer a standardized, transparent testbed for transitioning RL evaluation from empirical benchmarking toward rigorous scientific analysis.",
    tags: ["Reinforcement Learning", "Generalization", "Environment", "Benchmark"],
    venue: "Reinforcement Learning Conference",
    paper: "https://arxiv.org/abs/2603.06252",
    github: "https://github.com/leonardpleiss/sme-rl",
    image: "/gifs/sme.gif",
    year: "2026",
  },
  
  {
    title: "Reliability-adjusted Prioritized Experience Replay",
    authors: "Leonard S. Pleiss, Tobias Sutter, Maximilian Schiffer",
    description:
      "Experience replay enables data-efficient learning from past experiences in online reinforcement learning agents. Traditionally, experiences were sampled uniformly from a replay buffer, regardless of differences in experience-specific learning potential. In an effort to sample more efficiently, researchers introduced Prioritized Experience Replay (PER). In this paper, we propose an extension to PER by introducing a novel measure of temporal difference error reliability. We theoretically show that the resulting transition selection algorithm, Reliability-adjusted Prioritized Experience Replay (ReaPER), enables more efficient learning than PER. We further present empirical results showing that ReaPER outperforms PER across various environment types, including the Atari-10 benchmark.",
    tags: ["Reinforcement Learning", "Experience Replay"],
    venue: "International Conference on Learning Representations",
    paper: "https://arxiv.org/abs/2506.18482",
    github: "https://github.com/leonardpleiss/ReaPER",
    image: "/gifs/reaper.gif",
    year: "2026",
  },
  {
    title: "Co-design Gym: A Unified Benchmark for Embodiment-Policy Co-optimization",
    authors: "Aviraj Newatia, Yordan Tsvetkov, Leonard S. Pleiss, Andrew Spielberg, Rika Antonova",
    description:
      "Finding an optimal behaviour policy within a given environment is a widely studied problem in domains as diverse as games, robotics, energy infrastructure, communication networks, and multi-agent systems. Numerous benchmarks have been developed to support such research, but the vast majority assume that the agent's embodiment (design) is fixed, focusing instead on policy learning alone. Lifting this assumption gives rise to a broader class of problems in which optimizing embodiment and policy separately is highly suboptimal. An agent's embodiment strongly shapes which control policies can be discovered, while the optimal embodiment is in turn defined by the policies it admits. To help the research community study this class of problems explicitly and systematically, we introduce Co-Design Gym - a suite of benchmark environments for jointly optimizing embodiment and policy. Our environments span domains such as robotic manipulation and locomotion, multi-robot cooperation, deformable and soft dynamics, video games, electricity grids, wireless networks, F1 racing, multi-agent warehouses, and optimal control, offering 20 environment families (domains), with over 85 distinct co-design presets in total. We further contribute a systematic evaluation of representative co-design algorithms, characterizing the current state of the art. Together, these contributions lay the groundwork for cumulative, comparable progress in co-design.",
    tags: ["Co-Design", "Reinforcement Learning", "Benchmark"],
    venue: "",
    paper: "https://arxiv.org/abs/2610.02366",
    github: "",
    image: "/gifs/codesign.gif",
    year: "2026",
  },
];
