import React from "react";
import {
  AbsoluteFill,
  Easing,
  Sequence,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const fontFamily =
  'Inter, "Helvetica Neue", Arial, sans-serif';

const WALK_PERIOD = 1.15; // seconds per double step
const LINE_FRAMES = 75;

const LINES: { en: string; tr: string; clock: string }[] = [
  {
    en: "Monday, 8:47. Everyone goes quiet when I walk in.",
    tr: "Pazartesi 08.47. İçeri girince herkes susuyor.",
    clock: "08:47",
  },
  {
    en: "They think it's fear. It's not.",
    tr: "Bunun korku olduğunu sanıyorlar. Değil.",
    clock: "08:49",
  },
  {
    en: "It's because they know what I know.",
    tr: "Çünkü benim ne bildiğimi biliyorlar.",
    clock: "08:51",
  },
  {
    en: "Julian is in the corner office again. He thinks it's his.",
    tr: "Julian yine köşe odada. Kendi odası sanıyor.",
    clock: "08:54",
  },
  { en: "He'll find out Friday.", tr: "Cuma günü öğrenecek.", clock: "08:57" },
  {
    en: "Dad's meeting is at nine. Everything changes at nine.",
    tr: "Babamın toplantısı dokuzda. Her şey dokuzda değişecek.",
    clock: "08:59",
  },
];

export const TOTAL_FRAMES = LINES.length * LINE_FRAMES;

const rot = (a: number, x: number, y: number) => `rotate(${a} ${x} ${y})`;
const TAU = Math.PI * 2;

const Leg: React.FC<{ ph: number; near: boolean }> = ({ ph, near }) => {
  const p = (ph + (near ? 0 : 0.5)) % 1;
  const thigh = -22 * Math.cos(TAU * p);
  const shin = interpolate(
    p,
    [0, 0.45, 0.5, 0.62, 0.78, 0.92, 1],
    [2, 2, 8, 42, 26, 4, 2],
  );
  const col = near ? "#1c202a" : "#10121a";
  return (
    <g transform={rot(thigh, 188, 405)}>
      <rect x={177} y={398} width={24} height={84} rx={12} fill={col} />
      <g transform={rot(shin, 189, 480)}>
        <rect x={179} y={474} width={21} height={86} rx={10} fill={col} />
        <path
          d="M178 552 L216 552 Q223 562 214 566 L180 566 Z"
          fill={near ? "#0a0a0c" : "#070708"}
        />
        {near ? (
          <path
            d="M180 565 L214 565"
            stroke="#cfa95a"
            strokeWidth={1.2}
            opacity={0.7}
          />
        ) : null}
      </g>
    </g>
  );
};

const Arm: React.FC<{ ph: number; near: boolean }> = ({ ph, near }) => {
  const p = (ph + (near ? 0 : 0.5)) % 1;
  const upper = 16 * Math.cos(TAU * p);
  const fore = -3 - 21 * (0.5 - 0.5 * Math.cos(TAU * p));
  const sleeve = near ? "#2a303d" : "#14171e";
  return (
    <g transform={rot(upper, 190, 280)}>
      <rect x={182} y={274} width={16} height={66} rx={8} fill={sleeve} />
      <g transform={rot(fore, 190, 336)}>
        <rect x={183} y={330} width={15} height={58} rx={7} fill={sleeve} />
        {near ? (
          <>
            <rect
              x={182.5}
              y={372}
              width={16}
              height={6}
              rx={1}
              fill="#e9e4d6"
            />
            <rect x={182} y={378} width={17} height={7} rx={2} fill="#cfa95a" />
            <circle cx={190} cy={391} r={8} fill="#c79a7c" />
            <rect
              x={183}
              y={388}
              width={12}
              height={46}
              rx={1.5}
              fill="#6b1a26"
              stroke="#cfa95a"
              strokeWidth={1.2}
            />
          </>
        ) : (
          <circle cx={190} cy={390} r={8} fill="#7a5a47" />
        )}
      </g>
    </g>
  );
};

const Damian: React.FC<{ ph: number; frame: number }> = ({ ph, frame }) => {
  const bob = 5 + 5 * Math.cos(2 * TAU * ph);
  const nod = -0.1 - 0.9 * Math.cos(2 * TAU * ph);
  const blinkPhase = frame % 135;
  const lid = blinkPhase > 126 && blinkPhase < 132 ? 1 : 0;
  return (
    <g transform="translate(-22,0)">
      <g transform={`translate(0 ${bob})`}>
        <Arm ph={ph} near={false} />
        <Leg ph={ph} near={false} />
        <g transform={rot(1, 192, 412)}>
          <rect x={182} y={240} width={18} height={30} fill="#a97d62" />
          <path
            d="M185 246 Q189 252 186 260 M190 247 Q194 254 191 261"
            stroke="#1d1a24"
            strokeWidth={2}
            fill="none"
            strokeLinecap="round"
            opacity={0.7}
          />
          <path
            d="M162 272 Q190 250 216 272 L224 414 L168 414 Z"
            fill="#1b202c"
          />
          <path
            d="M166 276 Q190 254 214 274"
            fill="none"
            stroke="#3a4256"
            strokeWidth={2}
            opacity={0.7}
          />
          <path
            d="M162 272 Q168 340 168 414 L182 414 Q180 340 190 262 Z"
            fill="#171a22"
            opacity={0.7}
          />
          <polygon points="196,258 216,262 214,284 201,278" fill="#e9e4d6" />
          <polygon points="212,276 219,279 221,342 215,354 209,342" fill="#6b1a26" />
          <rect x={210} y={300} width={10} height={3} fill="#cfa95a" />
          <rect x={168} y={408} width={56} height={6} fill="#0f1218" />
          <g transform={rot(nod, 192, 246)}>
            <ellipse cx={184} cy={219} rx={5} ry={9} fill="#b98a6c" />
            <circle cx={184} cy={227} r={1.9} fill="#cfa95a" />
            <ellipse cx={192} cy={214} rx={25} ry={31} fill="#c79a7c" />
            <path d="M214 212 Q226 222 214 229 Z" fill="#c79a7c" />
            <path d="M170 226 Q172 254 198 256 Q216 254 219 232 Z" fill="#c79a7c" />
            <path
              d="M172 222 Q172 256 198 258 Q218 256 220 230 Q214 242 200 240 Q186 238 178 226 Z"
              fill="#1d1816"
              opacity={0.38}
            />
            <path
              d="M203 227 Q211 225 218 228 Q211 230 203 229 Z"
              fill="#1d1816"
              opacity={0.5}
            />
            <path
              d="M163 218 Q155 170 196 166 Q236 166 225 206 Q217 187 198 185 Q180 185 176 203 Q172 216 170 228 Q165 226 163 218 Z"
              fill="#14100f"
            />
            <path d="M178 172 Q202 158 230 182 Q212 172 194 176 Z" fill="#2a211c" />
            <path
              d="M198 205 L213 200"
              stroke="#14100f"
              strokeWidth={5.5}
              strokeLinecap="round"
            />
            <ellipse cx={204} cy={211} rx={4.5} ry={2.4} fill="#ece6d8" />
            <circle cx={206} cy={211} r={2.2} fill="#1a1412" />
            <rect
              x={198}
              y={207}
              width={13}
              height={9 * lid}
              fill="#c79a7c"
            />
            <path
              d="M205 237 Q212 238 219 231"
              fill="none"
              stroke="#6e4838"
              strokeWidth={2.4}
              strokeLinecap="round"
            />
          </g>
        </g>
        <Leg ph={ph} near />
        <Arm ph={ph} near />
      </g>
    </g>
  );
};

const Employee: React.FC<{
  x: number;
  shirt: string;
  skin: string;
  hair: string;
  dip: number;
}> = ({ x, shirt, skin, hair, dip }) => (
  <g transform={`translate(0 ${dip})`}>
    <rect x={x - 20} y={416} width={40} height={58} rx={14} fill={shirt} />
    <circle cx={x} cy={400} r={14} fill={skin} />
    <path
      d={`M${x - 14} 396 Q${x} 378 ${x + 16} 396 Q${x} 390 ${x - 14} 396 Z`}
      fill={hair}
    />
  </g>
);

const Desk: React.FC<{ x: number }> = ({ x }) => (
  <>
    <rect x={x} y={474} width={140} height={8} fill="#3a2f28" />
    <rect x={x + 4} y={482} width={132} height={20} fill="#1d1a1a" />
    <rect
      x={x + 62}
      y={428}
      width={58}
      height={42}
      rx={3}
      fill="#0e1626"
      stroke="#2a2f3b"
      strokeWidth={2}
    />
    <rect x={x + 66} y={432} width={50} height={34} fill="#3b5b8c" opacity={0.55} />
    <rect x={x + 87} y={470} width={8} height={6} fill="#2a2f3b" />
    <rect x={x + 144} y={410} width={6} height={92} fill="#1f2430" />
  </>
);

const Scene: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const t = frame / fps;
  const ph = (t / WALK_PERIOD) % 1;
  const far = (t * 60) % 360;
  const mid = (t * 130) % 360;
  const floor = (t * 209) % 360;
  const fg = (t * 287) % 1080;
  const flick = [74, 76, 80, 226].includes(frame % 240) ? 0.45 : 0.8;
  const dipA = 5 * Math.max(0, Math.sin(TAU * (t / 3.2))) ** 2;
  const dipB = 5 * Math.max(0, Math.sin(TAU * (t / 3.2 + 0.35))) ** 2;
  const push = interpolate(frame, [0, TOTAL_FRAMES], [1, 1.1]);

  return (
    <svg
      viewBox="0 0 360 640"
      width={1080}
      height={1920}
      style={{ position: "absolute", inset: 0 }}
    >
      <defs>
        <linearGradient id="floorg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1a1f2b" />
          <stop offset="1" stopColor="#0a0c11" />
        </linearGradient>
        <linearGradient id="glow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ece6d8" stopOpacity={0.22} />
          <stop offset="1" stopColor="#ece6d8" stopOpacity={0} />
        </linearGradient>

        <g id="far">
          <rect x={0} y={-80} width={360} height={130} fill="#0b0d12" />
          <rect x={0} y={50} width={360} height={450} fill="#131825" />
          <g opacity={flick}>
            <rect x={30} y={20} width={120} height={8} rx={2} fill="#ece6d8" />
            <rect x={210} y={20} width={120} height={8} rx={2} fill="#ece6d8" />
            <polygon points="30,28 150,28 190,200 -10,200" fill="url(#glow)" />
            <polygon points="210,28 330,28 370,200 170,200" fill="url(#glow)" />
          </g>
          <rect x={14} y={118} width={152} height={210} fill="#0d1220" stroke="#2a2f3b" strokeWidth={4} />
          <rect x={194} y={118} width={152} height={210} fill="#0d1220" stroke="#2a2f3b" strokeWidth={4} />
          <g fill="#07090e">
            <rect x={24} y={250} width={22} height={78} />
            <rect x={54} y={220} width={30} height={108} />
            <rect x={92} y={262} width={24} height={66} />
            <rect x={124} y={236} width={34} height={92} />
            <rect x={204} y={244} width={30} height={84} />
            <rect x={242} y={214} width={24} height={114} />
            <rect x={274} y={256} width={34} height={72} />
            <rect x={316} y={232} width={24} height={96} />
          </g>
          <g fill="#cfa95a" opacity={0.55}>
            <rect x={60} y={232} width={3} height={3} />
            <rect x={70} y={248} width={3} height={3} />
            <rect x={132} y={250} width={3} height={3} />
            <rect x={146} y={268} width={3} height={3} />
            <rect x={248} y={228} width={3} height={3} />
            <rect x={282} y={270} width={3} height={3} />
            <rect x={322} y={250} width={3} height={3} />
            <rect x={214} y={266} width={3} height={3} />
          </g>
          <circle cx={180} cy={190} r={13} fill="#0b0d12" stroke="#cfa95a" strokeWidth={2} />
          <line x1={180} y1={190} x2={180} y2={181} stroke="#ece6d8" strokeWidth={1.6} />
          <line x1={180} y1={190} x2={186} y2={193} stroke="#ece6d8" strokeWidth={1.6} />
          <rect x={0} y={470} width={360} height={30} fill="#0e1118" />
        </g>

        <g id="mid">
          <Employee x={62} shirt="#2b3140" skin="#8b6b57" hair="#1a1412" dip={dipA} />
          <Desk x={26} />
          <rect x={170} y={410} width={6} height={92} fill="#1f2430" />
          <Employee x={242} shirt="#3a2a30" skin="#b08868" hair="#3b2a1e" dip={dipB} />
          <Desk x={206} />
        </g>

        <g id="seams" stroke="#ece6d8" strokeOpacity={0.08} strokeWidth={2}>
          <line x1={0} y1={502} x2={0} y2={700} />
          <line x1={120} y1={502} x2={120} y2={700} />
          <line x1={240} y1={502} x2={240} y2={700} />
          <line x1={0} y1={560} x2={360} y2={560} strokeOpacity={0.05} />
          <line x1={0} y1={620} x2={360} y2={620} strokeOpacity={0.04} />
        </g>

        <g id="fg">
          <path d="M620 520 L662 520 L656 590 L626 590 Z" fill="#07080b" />
          <path d="M641 520 Q600 470 590 400 Q630 440 641 500 Z" fill="#0c2219" />
          <path d="M641 520 Q650 450 690 410 Q684 470 645 515 Z" fill="#0f2a1f" />
          <path d="M641 520 Q640 440 641 380 Q652 440 645 515 Z" fill="#0a1d15" />
          <path d="M641 520 Q590 500 560 470 Q605 480 641 508 Z" fill="#0c2219" />
          <path d="M641 520 Q690 500 722 468 Q676 484 641 508 Z" fill="#0f2a1f" />
        </g>
      </defs>

      <rect width={360} height={640} fill="#0b0d12" />
      <g transform={`translate(180 330) scale(${push}) translate(-180 -330)`}>
        <g transform="translate(0,-80)">
          <g transform={`translate(${-far} 0)`}>
            <use href="#far" />
            <use href="#far" x={360} />
          </g>
          <g transform={`translate(${-mid} 0)`}>
            <use href="#mid" />
            <use href="#mid" x={360} />
          </g>

          <rect x={0} y={500} width={360} height={240} fill="url(#floorg)" />
          <g transform={`translate(${-floor} 0)`}>
            <use href="#seams" />
            <use href="#seams" x={360} />
          </g>
          <rect x={0} y={500} width={360} height={3} fill="#2a2f3b" />
          <ellipse
            cx={175}
            cy={563}
            rx={62 * (1.0 + 0.08 * Math.cos(2 * TAU * ph))}
            ry={7}
            fill="#000"
            opacity={0.55}
          />

          <Damian ph={ph} frame={frame} />

          <g transform={`translate(${-fg} 0)`}>
            <use href="#fg" />
            <use href="#fg" x={1080} />
          </g>
        </g>
      </g>
      <rect width={360} height={640} fill="#000" opacity={0.1} />
    </svg>
  );
};

const Subtitle: React.FC<{ en: string; tr: string }> = ({ en, tr }) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 8], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const exit = interpolate(frame, [LINE_FRAMES - 6, LINE_FRAMES], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        bottom: 250,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 14,
        textAlign: "center",
        opacity: enter * exit,
        translate: `0 ${interpolate(frame, [0, 8], [24, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        })}px`,
      }}
    >
      <div
        style={{
          fontFamily: "system-ui, sans-serif",
          fontWeight: 500,
          fontSize: 38,
          lineHeight: 1.25,
          color: "#ece6d8",
          textShadow: "0 3px 10px #000, 0 0 4px #000",
        }}
      >
        {en}
      </div>
      <div
        style={{
          fontFamily,
          fontWeight: 800,
          fontSize: 60,
          lineHeight: 1.05,
          color: "#ffd84d",
          letterSpacing: 1,
          textShadow: "0 4px 0 #000, 0 0 16px #000",
        }}
      >
        {tr.toLocaleUpperCase("tr-TR")}
      </div>
    </div>
  );
};

export const DamianOffice: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const idx = Math.min(LINES.length - 1, Math.floor(frame / LINE_FRAMES));

  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0d12" }}>
      <Scene frame={frame} fps={fps} />
      <div
        style={{
          position: "absolute",
          top: 150,
          left: 60,
          right: 60,
          display: "flex",
          justifyContent: "space-between",
          fontFamily,
          fontWeight: 700,
          fontSize: 40,
          letterSpacing: 6,
          textTransform: "uppercase",
          textShadow: "0 2px 10px #000",
        }}
      >
        <span style={{ color: "#cfa95a" }}>Voss Holdings</span>
        <span style={{ color: "#ece6d8", fontVariantNumeric: "tabular-nums" }}>
          {LINES[idx].clock}
        </span>
      </div>
      {LINES.map((l, i) => (
        <Sequence
          key={i}
          from={i * LINE_FRAMES}
          durationInFrames={LINE_FRAMES}
          layout="none"
        >
          <Subtitle en={l.en} tr={l.tr} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
