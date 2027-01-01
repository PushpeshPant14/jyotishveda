import React, { useState } from "react";
import { createPortal } from "react-dom";
import { HelpCircle } from "lucide-react";

const GLOSSARY: Record<string, { plain: string; action: string }> = {
  Lagna: {
    plain: "Your Rising Sign — the zodiac sign crossing the eastern horizon at the exact minute you were born. It sets the frame for all 12 houses (life areas).",
    action: "Double-check your birth time if possible, since Lagna shifts roughly every 2 hours.",
  },
  Nakshatra: {
    plain: "One of 27 ancient lunar star mansions (13°20' each). It describes the subtle emotional style and rhythm of your mind beyond just your zodiac sign.",
    action: "Use your Janma Nakshatra for Tara Bala when picking supportive dates in Panchanga.",
  },
  Vargottama: {
    plain: "A planet that sits in the exact same zodiac sign in both your main birth chart (D1) and your deeper Dharma/Marriage chart (D9). It signals rare consistency and resilience.",
    action: "Lean into this planet's themes during its Dasha chapter — results tend to endure.",
  },
  Pushkara: {
    plain: "A classically nourishing degree belt ('blue ribbon' spot) in a zodiac sign where a planet is said to replenish and recover smoothly after setbacks.",
    action: "Trust steady effort in areas linked to a Pushkara planet.",
  },
  "SAV Bindus": {
    plain: "Sarvashtakavarga points measuring collective planetary support in each sign/house (total always = 337; ~28 is average). Higher = smoother traction; lower = more effort needed.",
    action: "Watch transits entering 30+ bindu houses for easier momentum.",
  },
  Shadbala: {
    plain: "Six-fold classical stamina score (position, direction, time, motion, natural brightness, aspects). A ratio ≥ 1.0× means the planet meets its BPHS baseline strength.",
    action: "Build routines around your highest-Shadbala planet; pace commitments linked to the lowest.",
  },
  "Sade Sati": {
    plain: "Saturn's ~7.5-year transit across the 12th, 1st, and 2nd signs from your natal Moon. Think of it as an accountability and pruning season, not a curse.",
    action: "Focus on sleep, budgeting, patience, and building durable skills.",
  },
  "Gaja Kesari Yoga": {
    plain: "Formed when Jupiter sits in a pillar house (1st, 4th, 7th, or 10th) from your Moon. Symbolizes 'elephant & lion' — wise judgment, steadiness, and earned respect.",
    action: "Cultivate mentorship, writing, or leadership roles where clear judgment matters.",
  },
  Atmakaraka: {
    plain: "In Jaimini astrology, the planet at the highest degree inside its sign — the 'soul's curriculum pointer' highlighting your deepest growth theme.",
    action: "Inspect its Navamsa sign (Karakamsa) to understand long-term purpose themes.",
  },
  Yogakaraka: {
    plain: "A rare single planet that simultaneously rules both an action house (4/7/10) and a fortune house (5/9) from your Lagna — often a chart's standout ally.",
    action: "Watch its Mahadasha/Antardasha for career or milestone pivots.",
  },
  "Arudha Lagna": {
    plain: "How the outside world perceives your status and persona (versus Lagna, which is how you actually feel inside).",
    action: "Useful for branding, public reputation, and career positioning.",
  },
  "Upapada Lagna": {
    plain: "The Jaimini Arudha of the 12th house, traditionally studied alongside Venus and the 7th house to understand commitment and partnership rhythms.",
    action: "Read constructively alongside real-world communication habits.",
  },
  "Shodhya Pinda": {
    plain: "A distilled Ashtakavarga multiplier value used in classical timing to judge transit potency.",
    action: "Compare across planets rather than treating a single number as fate.",
  },
  Combust: {
    plain: "A planet sitting very close to the Sun's glare (using exact classical orbs). Outward expression can feel internal or overshadowed, though intent remains strong.",
    action: "Avoid rushing decisions tied to a combust planet; double-check details.",
  },
  "Double Transit": {
    plain: "When slow-moving Jupiter and Saturn simultaneously cast aspects on the same house — often flagging tangible real-world milestones in that life area.",
    action: "Sync this with your active Dasha lord in the Cosmic Orrery!",
  },
  "Pakka Ghar": {
    plain: "In the Lal Kitab tradition (distinct from Parashari), each planet's fixed 'permanent home' house on an Aries-rising blueprint.",
    action: "Treat separately from classical BPHS house rulership.",
  },
};

interface Props {
  term: string;
  label?: string;
  context?: string;
}

export const ExplainTerm: React.FC<Props> = ({ term, label, context }) => {
  const [pos, setPos] = useState<{ x: number; y: number } | null>(null);
  const entry = GLOSSARY[term];
  if (!entry) return <>{label || term}</>;

  const show = (e: React.MouseEvent<HTMLSpanElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    setPos({
      x: Math.min(window.innerWidth - 336, Math.max(12, r.left)),
      y: Math.min(window.innerHeight - 190, r.bottom + 8),
    });
  };

  return (
    <>
      <span
        className="explain-term"
        onMouseEnter={show}
        onMouseLeave={() => setPos(null)}
        onClick={(e) => {
          e.stopPropagation();
          if (pos) setPos(null);
          else show(e);
        }}
      >
        {label || term}
        <HelpCircle size={11} style={{ opacity: 0.65 }} />
      </span>
      {pos &&
        createPortal(
          <div
            className="explain-popover"
            style={{ left: pos.x, top: pos.y }}
            onMouseLeave={() => setPos(null)}
          >
            <div style={{ fontWeight: 700, color: "var(--primary)", marginBottom: 4 }}>{term} — Explained Simply</div>
            <div style={{ marginBottom: context ? 6 : 5 }}>{entry.plain}</div>
            {context && (
              <div style={{ padding: "5px 8px", borderRadius: 8, background: "var(--gold-soft)", fontSize: "0.78rem", marginBottom: 5 }}>
                <strong>In this chart:</strong> {context}
              </div>
            )}
            <div style={{ fontSize: "0.76rem", color: "var(--text-muted)" }}>
              <strong>What to do:</strong> {entry.action}
            </div>
          </div>,
          document.body,
        )}
    </>
  );
};
