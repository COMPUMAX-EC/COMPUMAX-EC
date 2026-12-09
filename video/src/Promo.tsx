import type { CSSProperties, ReactNode } from "react"
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion"
import { TransitionSeries, linearTiming } from "@remotion/transitions"
import { fade } from "@remotion/transitions/fade"
import { slide } from "@remotion/transitions/slide"
import { loadFont as loadHeading } from "@remotion/google-fonts/SpaceGrotesk"
import { loadFont as loadBody } from "@remotion/google-fonts/Inter"
import { HANDLE, LIBRARY, PR_BIAS, PR_ERRORS, steps } from "./data"

const { fontFamily: heading } = loadHeading("normal", { weights: ["700"], subsets: ["latin"] })
const { fontFamily: body } = loadBody("normal", { weights: ["400", "600"], subsets: ["latin"] })

// DevIALabs theme (publishing/themes/devialabs.json): dark navy, teal and sky-blue accents
const NAVY = "#081426"
const DEEP = "#0a2e40"
const TEAL = "#20c997"
const SKY = "#38bdf8"
const TEXT = "#f0f6fc"
const MUTED = "rgba(240,246,252,0.72)"

// Trend rules 2026-W48: first cut before 4.6 s, then a cut about every 5 s.
const TRANSITION = 12
const scenes = [135, 150, 150, 150, 165, 150, 150, 180]
export const PROMO_DURATION = scenes.reduce((sum, length) => sum + length, 0) - TRANSITION * (scenes.length - 1)

function useEnter(delay = 0, damping = 14) {
  const frame = useCurrentFrame()
  const { fps } = useVideoConfig()
  return spring({ frame: frame - delay, fps, config: { damping } })
}

function Rise({ delay = 0, children, style }: { delay?: number; children: ReactNode; style?: CSSProperties }) {
  const p = useEnter(delay)
  return <div style={{ opacity: p, transform: `translateY(${(1 - p) * 60}px)`, ...style }}>{children}</div>
}

function Background() {
  const frame = useCurrentFrame()
  return <AbsoluteFill style={{
    backgroundColor: NAVY,
    // One backgroundImage with both layers, so the gradient is not overridden
    backgroundImage: `linear-gradient(rgba(56,189,248,0.06) 2px, transparent 2px), linear-gradient(90deg, rgba(56,189,248,0.06) 2px, transparent 2px), linear-gradient(165deg, ${DEEP} 0%, ${NAVY} 70%)`,
    backgroundSize: "60px 60px, 60px 60px, 100% 100%",
    backgroundPosition: `0 ${frame * 0.6}px, 0 ${frame * 0.6}px, 0 0`,
  }} />
}

const title: CSSProperties = { fontFamily: heading, fontWeight: 700, lineHeight: 1.05, letterSpacing: -2, color: TEXT }
const text: CSSProperties = { fontFamily: body, fontWeight: 400, lineHeight: 1.35 }

function Scene({ children, justify = "center" }: { children: ReactNode; justify?: CSSProperties["justifyContent"] }) {
  return <AbsoluteFill>
    <Background />
    <AbsoluteFill style={{ padding: "170px 90px", justifyContent: justify, gap: 44 }}>{children}</AbsoluteFill>
  </AbsoluteFill>
}

function Kicker({ children, color = TEAL }: { children: ReactNode; color?: string }) {
  return <div style={{ ...text, fontWeight: 600, fontSize: 38, letterSpacing: 6, textTransform: "uppercase", color }}>{children}</div>
}

// ------------------------------------------------------------------ icons (inline SVG, no emoji fonts needed)
type IconName = "bug" | "check" | "chart" | "arrows" | "merge" | "code" | "heart" | "github" | "issue" | "tests" | "review"

function Icon({ name, size = 120, color = TEAL, stroke = 7 }: { name: IconName; size?: number; color?: string; stroke?: number }) {
  const s = { fill: "none", stroke: color, strokeWidth: stroke, strokeLinecap: "round" as const, strokeLinejoin: "round" as const }
  const paths: Record<IconName, ReactNode> = {
    bug: <><ellipse cx="50" cy="56" rx="20" ry="26" {...s} /><path d="M50 30v52M30 50H14M86 50H70M32 70l-14 10M68 70l14 10M34 36 22 26M66 36l12-10M40 24a10 10 0 0 1 20 0" {...s} /></>,
    check: <><circle cx="50" cy="50" r="40" {...s} /><path d="M30 52l13 13 27-29" {...s} /></>,
    chart: <><path d="M12 86h76M18 74l20-22 16 12 28-34" {...s} /><circle cx="82" cy="30" r="5" fill={color} /></>,
    arrows: <><path d="M32 82V18M18 32l14-14 14 14M68 18v64M54 68l14 14 14-14" {...s} /></>,
    merge: <><circle cx="28" cy="20" r="9" {...s} /><circle cx="28" cy="80" r="9" {...s} /><circle cx="74" cy="56" r="9" {...s} /><path d="M28 29v42M28 40c0 14 14 16 37 16" {...s} /></>,
    code: <><path d="M34 26 12 50l22 24M66 26l22 24-22 24M56 18 44 82" {...s} /></>,
    heart: <path d="M50 84S14 62 14 38a18 18 0 0 1 36-6 18 18 0 0 1 36 6c0 24-36 46-36 46z" {...s} />,
    github: <path d="M38 86v-12c-18 4-20-8-26-10M62 86V72c0-6-2-8-4-10 12-2 24-6 24-24 0-6-2-10-6-14 2-6 0-12 0-12s-6 0-14 6a46 46 0 0 0-24 0c-8-6-14-6-14-6s-2 6 0 12c-4 4-6 8-6 14 0 18 12 22 24 24-2 2-4 4-4 10" {...s} />,
    issue: <><circle cx="50" cy="50" r="38" {...s} /><path d="M50 30v26" {...s} /><circle cx="50" cy="70" r="4" fill={color} /></>,
    tests: <><path d="M38 14h24M42 14v26L18 80a6 6 0 0 0 5 8h54a6 6 0 0 0 5-8L58 40V14" {...s} /><path d="M28 64h44" {...s} /></>,
    review: <><path d="M10 50s16-28 40-28 40 28 40 28-16 28-40 28-40-28-40-28z" {...s} /><circle cx="50" cy="50" r="11" {...s} /></>,
  }
  return <svg width={size} height={size} viewBox="0 0 100 100">{paths[name]}</svg>
}

/** Icon that pops in with a spring and floats gently. */
function PopIcon({ name, delay = 0, size = 150, color = TEAL }: { name: IconName; delay?: number; size?: number; color?: string }) {
  const frame = useCurrentFrame()
  const p = useEnter(delay, 10)
  const float = Math.sin((frame - delay) / 14) * 8
  return <div style={{ transform: `scale(${p}) translateY(${float}px)`, width: size + 60, height: size + 60, borderRadius: 40, display: "flex", alignItems: "center", justifyContent: "center", background: "rgba(32,201,151,0.10)", border: `3px solid ${color}55` }}>
    <Icon name={name} size={size} color={color} />
  </div>
}

/** Round portrait with a glowing, rotating accent ring. */
function Portrait({ size = 560, delay = 0 }: { size?: number; delay?: number }) {
  const frame = useCurrentFrame()
  const p = useEnter(delay, 16)
  const zoom = interpolate(frame, [0, 180], [1.0, 1.08])
  return <div style={{ position: "relative", width: size, height: size, transform: `scale(${0.7 + p * 0.3})`, opacity: p, alignSelf: "center" }}>
    <div style={{ position: "absolute", inset: -18, borderRadius: "50%", background: `conic-gradient(from ${frame * 3}deg, ${TEAL}, ${SKY}, transparent 60%, ${TEAL})` }} />
    <div style={{ position: "absolute", inset: -4, borderRadius: "50%", background: NAVY }} />
    <div style={{ position: "absolute", inset: 0, borderRadius: "50%", overflow: "hidden", boxShadow: `0 0 90px ${TEAL}55` }}>
      <Img src={staticFile("geovanny.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
    </div>
  </div>
}

// ------------------------------------------------------------------------------------------------ scenes
function Hook() {
  const frame = useCurrentFrame()
  const second = frame > 66
  return <Scene>
    <Portrait size={520} />
    <Kicker>From Ecuador · to the world</Kicker>
    {!second && <Rise><div style={{ ...title, fontSize: 110 }}>I'm Geovanny.</div></Rise>}
    {second && <Rise><div style={{ ...title, fontSize: 104 }}>And today my code is part of <span style={{ color: TEAL }}>{LIBRARY}</span>.</div></Rise>}
  </Scene>
}

function WhatIsDarts() {
  return <Scene>
    <div style={{ display: "flex", gap: 36 }}>
      <PopIcon name="code" />
      <PopIcon name="chart" delay={10} color={SKY} />
    </div>
    <Rise delay={14}><div style={{ ...title, fontSize: 100 }}><span style={{ color: TEAL }}>{LIBRARY}</span> helps people forecast the future.</div></Rise>
    <Rise delay={26}><div style={{ ...text, fontSize: 50, color: MUTED }}>An open-source Python library for time series: energy, sales, stock, staff.</div></Rise>
  </Scene>
}

function Fix({ icon, color, kicker, before, after, pr }: { icon: IconName; color: string; kicker: string; before: string; after: string; pr: number }) {
  const frame = useCurrentFrame()
  const strike = interpolate(frame, [40, 60], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
  return <Scene>
    <PopIcon name={icon} color={color} />
    <Kicker color={color}>{kicker}</Kicker>
    <Rise delay={8}><div style={{ position: "relative", display: "inline-block", ...title, fontSize: 70, color: MUTED }}>
      {before}
      <div style={{ position: "absolute", left: 0, top: "52%", height: 8, width: `${strike}%`, background: "#ff6b6b", borderRadius: 4 }} />
    </div></Rise>
    <Rise delay={64}><div style={{ ...title, fontSize: 90 }}>{after}</div></Rise>
    <Rise delay={80}><div style={{ ...text, fontWeight: 600, fontSize: 40, color }}>Pull request #{pr} · merged ✓</div></Rise>
  </Scene>
}

function Journey() {
  return <Scene>
    <Rise><div style={{ ...title, fontSize: 96 }}>Not luck. <span style={{ color: TEAL }}>A process.</span></div></Rise>
    <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
      {steps.map((step, i) => <Step key={step.label} icon={step.icon as IconName} label={step.label} delay={14 + i * 16} last={i === steps.length - 1} />)}
    </div>
  </Scene>
}

function Step({ icon, label, delay, last }: { icon: IconName; label: string; delay: number; last: boolean }) {
  const p = useEnter(delay, 12)
  const color = last ? TEAL : SKY
  return <div style={{ display: "flex", alignItems: "center", gap: 34, opacity: p, transform: `translateX(${(1 - p) * -120}px)` }}>
    <div style={{ width: 120, height: 120, borderRadius: 30, display: "flex", alignItems: "center", justifyContent: "center", background: last ? `${TEAL}33` : "rgba(56,189,248,0.12)", border: `3px solid ${color}` }}>
      <Icon name={icon} size={78} color={color} />
    </div>
    <div style={{ ...title, fontSize: last ? 80 : 66, color: last ? TEAL : TEXT }}>{label}</div>
  </div>
}

function Feeling() {
  const frame = useCurrentFrame()
  const beat = 1 + Math.max(0, Math.sin(frame / 6)) * 0.08
  return <Scene>
    <div style={{ transform: `scale(${beat})`, alignSelf: "flex-start" }}><PopIcon name="heart" color="#ff6b8b" /></div>
    <Rise delay={10}><div style={{ ...title, fontSize: 92 }}>Open source doesn't ask <span style={{ color: SKY }}>where you're from.</span></div></Rise>
    <Rise delay={46}><div style={{ ...title, fontSize: 92, color: TEAL }}>It asks if your code works.</div></Rise>
  </Scene>
}

function Proud() {
  return <Scene>
    <Portrait size={460} />
    <Rise delay={14}><div style={{ ...title, fontSize: 92, textAlign: "center" }}>Small fixes. <span style={{ color: TEAL }}>Real impact.</span></div></Rise>
    <Rise delay={28}><div style={{ ...text, fontSize: 46, color: MUTED, textAlign: "center" }}>Every person who runs {LIBRARY} now gets them.</div></Rise>
  </Scene>
}

function CallToAction() {
  const frame = useCurrentFrame()
  const pulse = 1 + Math.sin(frame / 8) * 0.03
  return <Scene>
    <div style={{ display: "flex", gap: 30 }}>
      <PopIcon name="merge" />
      <PopIcon name="github" delay={8} color={SKY} />
    </div>
    <Rise delay={10}><div style={{ ...title, fontSize: 108 }}>One contribution <span style={{ color: TEAL }}>a week.</span></div></Rise>
    <Rise delay={22}><div style={{ ...text, fontSize: 50, color: MUTED }}>In public. From Ecuador. Follow the journey.</div></Rise>
    <Rise delay={34}><div style={{ transform: `scale(${pulse})`, transformOrigin: "left center", display: "inline-block", padding: "26px 38px", borderRadius: 26, background: TEAL, color: NAVY, ...text, fontWeight: 600, fontSize: 44 }}>{HANDLE}</div></Rise>
    <Rise delay={46}><div style={{ ...text, fontSize: 30, color: "rgba(240,246,252,0.55)" }}>unit8co/darts · PRs #{PR_ERRORS} and #{PR_BIAS}</div></Rise>
  </Scene>
}

export function Promo() {
  const timing = linearTiming({ durationInFrames: TRANSITION })
  const content = [
    <Hook />,
    <WhatIsDarts />,
    <Fix icon="bug" color="#ff8a5b" kicker="Fix 1 · clear errors" before="A cryptic crash deep in the code" after="Now it tells you exactly what's wrong." pr={PR_ERRORS} />,
    <Fix icon="arrows" color={SKY} kicker="Fix 2 · forecast bias" before="Only how big the error was" after="Now you see if it's too high or too low." pr={PR_BIAS} />,
    <Journey />,
    <Feeling />,
    <Proud />,
    <CallToAction />,
  ]
  return <TransitionSeries>
    {content.flatMap((node, i) => {
      const seq = <TransitionSeries.Sequence key={`s${i}`} durationInFrames={scenes[i]}>{node}</TransitionSeries.Sequence>
      if (i === 0) return [seq]
      const presentation = i % 2 === 0 ? fade() : slide({ direction: "from-right" })
      return [<TransitionSeries.Transition key={`t${i}`} presentation={presentation} timing={timing} />, seq]
    })}
  </TransitionSeries>
}
