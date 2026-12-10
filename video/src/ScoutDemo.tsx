import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

const BG = "#0d1117";
const FG = "#e6edf3";
const MUTED = "#8b949e";
const GREEN = "#3fb950";
const AMBER = "#d29922";
const RED = "#f85149";
const CARD = "#161b22";
const BORDER = "#30363d";

const center: React.CSSProperties = {
  display: "flex",
  flexDirection: "column",
  alignItems: "center",
  justifyContent: "center",
  textAlign: "center",
  padding: "0 90px",
  fontFamily: "'DejaVu Sans', system-ui, sans-serif",
};

function Fade({ children }: { children: React.ReactNode }) {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return <div style={{ opacity, ...center, width: "100%", height: "100%" }}>{children}</div>;
}

const h1: React.CSSProperties = { fontSize: 64, fontWeight: 800, margin: "0 0 18px", color: FG };
const sub: React.CSSProperties = { fontSize: 30, color: MUTED, margin: 0, lineHeight: 1.45 };
const pill: React.CSSProperties = {
  fontSize: 22,
  color: GREEN,
  border: `2px solid ${GREEN}`,
  borderRadius: 999,
  padding: "8px 22px",
  marginBottom: 28,
};

export const SlideTitle: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    <Fade>
      <div style={pill}>CoinGecko Long Tail · AI Agents track</div>
      <h1 style={h1}>New-pool scout</h1>
      <p style={sub}>A daily brief on new Solana pools —<br />PASS / WATCH / AVOID, with reasons.</p>
      <p style={{ ...sub, fontSize: 22, marginTop: 34 }}>Paper-only · No wallet · No trades</p>
    </Fade>
  </AbsoluteFill>
);

export const SlideProblem: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    <Fade>
      <h1 style={{ ...h1, fontSize: 46 }}>New Solana pools appear every minute.</h1>
      <p style={sub}>Most are thin, dead, or sell-only.<br />Telling the few worth a second look from the noise takes work — every day.</p>
    </Fade>
  </AbsoluteFill>
);

const stepCard: React.CSSProperties = {
  backgroundColor: CARD,
  border: `1px solid ${BORDER}`,
  borderRadius: 16,
  padding: "20px 26px",
  margin: "10px 0",
  width: 980,
  textAlign: "left",
};

export const SlideHow: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    <Fade>
      <h1 style={{ ...h1, fontSize: 44, marginBottom: 26 }}>How it works</h1>
      <div style={stepCard}>
        <div style={{ fontSize: 26, color: FG }}><b style={{ color: GREEN }}>1 · Fetch</b> — newest Solana pools from the CoinGecko API</div>
      </div>
      <div style={stepCard}>
        <div style={{ fontSize: 26, color: FG }}><b style={{ color: GREEN }}>2 · Score</b> — liquidity, 24h volume, traders, buy/sell balance, price spikes</div>
      </div>
      <div style={stepCard}>
        <div style={{ fontSize: 26, color: FG }}><b style={{ color: GREEN }}>3 · Enrich (Tier B)</b> — mint + freeze authority, GT score, holders; risky pools flip to AVOID</div>
      </div>
      <p style={{ ...sub, fontSize: 24, marginTop: 22 }}>→ a Markdown brief, ready to paste into Telegram or Discord</p>
    </Fade>
  </AbsoluteFill>
);

const verdict: React.CSSProperties = {
  borderRadius: 14,
  padding: "16px 26px",
  margin: "0 10px",
  minWidth: 220,
};

export const SlideResults: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    <Fade>
      <h1 style={{ ...h1, fontSize: 44, marginBottom: 8 }}>Live run — 10 Dec 2026</h1>
      <p style={{ ...sub, fontSize: 24, marginBottom: 26 }}>24 new pools screened · authority checks on (Analyst key)</p>
      <div style={{ display: "flex", flexDirection: "row" }}>
        <div style={{ ...verdict, backgroundColor: "#12261a", border: `2px solid ${GREEN}` }}>
          <div style={{ fontSize: 52, fontWeight: 800, color: GREEN }}>2</div>
          <div style={{ fontSize: 24, color: FG }}>PASS</div>
        </div>
        <div style={{ ...verdict, backgroundColor: "#2b2111", border: `2px solid ${AMBER}` }}>
          <div style={{ fontSize: 52, fontWeight: 800, color: AMBER }}>6</div>
          <div style={{ fontSize: 24, color: FG }}>WATCH</div>
        </div>
        <div style={{ ...verdict, backgroundColor: "#2d1618", border: `2px solid ${RED}` }}>
          <div style={{ fontSize: 52, fontWeight: 800, color: RED }}>16</div>
          <div style={{ fontSize: 24, color: FG }}>AVOID</div>
        </div>
      </div>
      <p style={{ ...sub, fontSize: 24, marginTop: 30 }}>
        AMC / SOL — score 100 · $73.3k liquidity · mint + freeze revoked<br />
        moots / SOL — score 88 · 157 traders · mint + freeze revoked
      </p>
    </Fade>
  </AbsoluteFill>
);

export const SlideRun: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    <Fade>
      <h1 style={{ ...h1, fontSize: 44 }}>Run it yourself</h1>
      <div style={{ ...stepCard, fontFamily: "'DejaVu Sans Mono', monospace", fontSize: 24, color: FG }}>
        $ python3 -m scout.run --pages 2 --enrich
      </div>
      <div style={{ ...stepCard, fontFamily: "'DejaVu Sans Mono', monospace", fontSize: 24, color: FG }}>
        $ python3 -m unittest discover -s tests &nbsp;→&nbsp; 6/6 OK
      </div>
      <p style={{ ...sub, fontSize: 26, marginTop: 30 }}>github.com/taufik52/coingecko-long-tail-scout</p>
      <p style={{ ...sub, fontSize: 22, marginTop: 14 }}>Data: CoinGecko API · Scores and verdicts are computed by this project, not by CoinGecko.</p>
    </Fade>
  </AbsoluteFill>
);
