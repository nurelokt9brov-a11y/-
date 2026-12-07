import React from "react";
import { AbsoluteFill } from "remotion";
import { Person } from "./Person";
import {
  Coach, Fish, Fisherman, HeroAcademy, HeroAquarium, HeroFinal, HeroStreet, Judge, Lifeguard, Machine,
  Manager, Ryder, RyderFinal, Sprinter, Starter, StudentA, StudentB, StudentC,
} from "./cast";
import { Doris } from "./props";

type Card = { name: string; role: string; notes: string[]; render: React.ReactNode; tint: string; scale?: number; clip?: boolean };

const FONT = "DejaVu Sans, Arial, sans-serif";

const CardView: React.FC<{ c: Card; w: number; h: number }> = ({ c, w, h }) => {
  const figH = h - 210;
  const narrow = w < 300;
  return (
    <div style={{ width: w, height: h, position: "relative", borderRadius: 26, overflow: "hidden", background: "#fffaf2", boxShadow: "0 10px 30px rgba(30,20,50,0.15)", border: "4px solid #1b1b25" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: figH, background: `radial-gradient(circle at 50% 35%, ${c.tint}55, ${c.tint}22 70%)` }} />
      <svg width={w} height={figH} viewBox={`${-w / 2} ${-figH + 20} ${w} ${figH}`} style={{ position: "absolute", left: 0, top: 0, overflow: c.clip ? "hidden" : "visible" }}>
        <g transform={`scale(${c.scale ?? 1})`}>{c.render}</g>
      </svg>
      <div style={{ position: "absolute", left: 22, right: 18, top: figH + 12, fontFamily: FONT, color: "#1b1b25" }}>
        <div style={{ fontSize: narrow ? 27 : 30, fontWeight: 800 }}>{c.name}</div>
        <div style={{ fontSize: narrow ? 17 : 19, fontWeight: 700, color: "#6b5b8a", marginTop: 2 }}>{c.role}</div>
        <div style={{ fontSize: narrow ? 15.5 : 17, lineHeight: 1.35, marginTop: 8 }}>
          {c.notes.map((n) => <div key={n}>• {n}</div>)}
        </div>
      </div>
    </div>
  );
};

const Sheet: React.FC<{ title: string; subtitle: string; cards: Card[]; cols: number; bg: string }> = ({ title, subtitle, cards, cols, bg }) => {
  const pad = 40;
  const gap = 26;
  const rows = Math.ceil(cards.length / cols);
  const w = (1920 - pad * 2 - gap * (cols - 1)) / cols;
  const h = (1080 - 150 - pad - gap * (rows - 1)) / rows;
  return (
    <AbsoluteFill style={{ background: bg, fontFamily: FONT }}>
      <div style={{ position: "absolute", left: pad, top: 28, color: "#fff" }}>
        <div style={{ fontSize: 50, fontWeight: 900, letterSpacing: 1, textShadow: "0 4px 0 #1b1b25" }}>{title}</div>
        <div style={{ fontSize: 22, opacity: 0.9, marginTop: 4 }}>{subtitle}</div>
      </div>
      <div style={{ position: "absolute", left: pad, top: 150, display: "grid", gridTemplateColumns: `repeat(${cols}, ${w}px)`, gap }}>
        {cards.map((c) => <CardView key={c.name} c={c} w={w} h={h} />)}
      </div>
    </AbsoluteFill>
  );
};

export const MainCastSheet: React.FC = () => (
  <Sheet
    title="HOLD YOUR BREATH — главные герои"
    subtitle="STICKWORLD · герой и четверо чемпионов академии Blue Harbor"
    bg="linear-gradient(135deg, #1f4e8c, #2ec4b6)"
    cols={5}
    cards={[
      { name: "YOU (герой)", role: "16 лет · место 200 из 200", tint: "#2ec4b6", render: <HeroAcademy />, notes: ["худой, тихий, спокойный", "треснутые очки со скотчем", "держит дыхание 6:10", "ночью чистит аквариум"] },
      { name: "RYDER", role: "чемпион · главный буллер", tint: "#d62839", render: <Ryder />, notes: ["крупный, блондин с чёлкой", "красная форма, новые очки", "рекорд под водой 75 м", "снимает видео на телефон"] },
      { name: "THE SPRINTER", role: "чемпион · старт 0,6 с", tint: "#2a9d8f", render: <Sprinter />, notes: ["худой и резкий", "кудрявый, зелёная форма", "первым отпускает руку", "в раковине: «Dude, stop»"] },
      { name: "THE FISH", role: "чемпион · размах рук 2,10 м", tint: "#4cc9f0", render: <Fish />, scale: 0.92, notes: ["самый высокий", "длинные руки", "шапочка академии", "кидает полотенце в воду"] },
      { name: "THE MACHINE", role: "чемпион · 10 км в день", tint: "#6c757d", render: <Machine />, notes: ["самый широкий", "ёжик, не улыбается", "ни разу не пропустил", "наливает воду в раковину"] },
    ]}
  />
);

export const SupportingSheet: React.FC = () => (
  <Sheet
    title="HOLD YOUR BREATH — второстепенные"
    subtitle="взрослые, которые появляются в истории"
    bg="linear-gradient(135deg, #3d2c5e, #e76f51)"
    cols={6}
    cards={[
      { name: "COACH", role: "тренер академии", tint: "#1f4e8c", render: <Coach />, notes: ["кепка, усы, свисток", "не смотрит в глаза", "«тебе не место здесь»", "в финале смотрит прямо"] },
      { name: "MANAGER", role: "босс океанариума", tint: "#2a9d8f", render: <Manager />, notes: ["очки, галстук, бейдж", "звонит ночью", "«It's over, kid»", "боится страховой"] },
      { name: "FISHERMAN", role: "рыбак на пирсе", tint: "#f4c430", render: <Fisherman />, scale: 0.95, notes: ["жёлтый плащ, шапка", "белая борода", "термос + секундомер", "спас и молча страхует"] },
      { name: "JUDGE", role: "судья финала", tint: "#e63946", render: <Judge />, notes: ["поло, козырёк", "планшет, свисток", "перечитывает дважды", "«Valid.»"] },
      { name: "LIFEGUARD", role: "спасатель", tint: "#ff3b30", render: <Lifeguard />, notes: ["форма RESCUE", "спасательный круг", "бассейн и море", "откачивает Райдера"] },
      { name: "STARTER", role: "судья старта", tint: "#ff8c42", render: <Starter />, notes: ["оранжевый дождевик", "флаг старта", "смотрит на тучи", "всё равно даёт старт"] },
    ]}
  />
);

export const HeroOutfitsSheet: React.FC = () => (
  <Sheet
    title="ГЕРОЙ — образы по сценам"
    subtitle="один персонаж, четыре костюма"
    bg="linear-gradient(135deg, #0b2545, #13315c)"
    cols={5}
    cards={[
      { name: "АКАДЕМИЯ", role: "части 1–2, 7", tint: "#2ec4b6", render: <HeroAcademy />, notes: ["чёрные плавки", "очки на лбу", "спокойное лицо"] },
      { name: "ОКЕАНАРИУМ", role: "часть 3", tint: "#3a86ff", render: <HeroAquarium />, notes: ["тёмная футболка", "губка в руке", "ночная смена"] },
      { name: "ПОСЛЕ БУЛЛИНГА", role: "части 4–5", tint: "#6c757d", render: <HeroStreet expression="sad" />, notes: ["серое худи под дождём", "без очков — сломаны", "самая низкая точка"] },
      { name: "ФИНАЛ", role: "части 7–9", tint: "#2ec4b6", render: <HeroFinal />, notes: ["чёрный гидрокостюм", "очки со скотчем", "решительный взгляд"] },
      { name: "RYDER В КОНЦЕ", role: "часть 9", tint: "#c9ced6", render: <RyderFinal />, notes: ["в худи, пластырь", "коробка новых очков", "впервые грустный"] },
    ]}
  />
);

const HeadOnly: React.FC<{ e: any }> = ({ e }) => (
  <g transform="translate(0 311) scale(2.2)">
    <HeroAcademy expression={e} />
  </g>
);

export const HeroExpressionsSheet: React.FC = () => (
  <Sheet
    title="ГЕРОЙ — эмоции"
    subtitle="крупные планы для ключевых моментов"
    bg="linear-gradient(135deg, #2b2d42, #8d99ae)"
    cols={6}
    cards={[
      { clip: true, name: "CALM", role: "под водой", tint: "#2ec4b6", render: <HeadOnly e="calm" />, notes: ["глаза закрыты", "темнота — его дом"] },
      { clip: true, name: "NEUTRAL", role: "в академии", tint: "#adb5bd", render: <HeadOnly e="neutral" />, notes: ["молчит на насмешки"] },
      { clip: true, name: "SAD", role: "остановка, дождь", tint: "#6c757d", render: <HeadOnly e="sad" />, notes: ["нет льготы, нет работы"] },
      { clip: true, name: "DETERMINED", role: "«Fine.» и финал", tint: "#e76f51", render: <HeadOnly e="determined" />, notes: ["решил доказать"] },
      { clip: true, name: "SCARED", role: "срыв на тренировке", tint: "#9b5de5", render: <HeadOnly e="scared" />, notes: ["перед потерей сознания"] },
      { clip: true, name: "SMILE", role: "последний кадр", tint: "#f4c430", render: <HeadOnly e="smile" />, notes: ["впервые улыбается"] },
    ]}
  />
);

export const ExtrasSheet: React.FC = () => (
  <Sheet
    title="ЗРИТЕЛИ И ДОРИС"
    subtitle="массовка академии и главная звезда океанариума"
    bg="linear-gradient(135deg, #023e8a, #0096c7)"
    cols={4}
    cards={[
      { name: "STUDENT A", role: "снимает на телефон", tint: "#4cc9f0", render: <StudentA />, notes: ["смеётся в коридоре", "в финале опускает телефон"] },
      { name: "STUDENT B", role: "звуки пузырей", tint: "#f4a261", render: <StudentB />, notes: ["задирает в столовой", "плакат с рыбой"] },
      { name: "STUDENT C", role: "пугается", tint: "#9b5de5", render: <StudentC />, notes: ["видит 150 м под водой", "«как это возможно?»"] },
      { name: "DORIS", role: "песчаная тигровая акула · 2,5 м", tint: "#90e0ef", render: <g transform="translate(0 -170)"><Doris scale={0.62} /></g>, notes: ["спокойная, старше его работы", "имя дал герой", "проплывает у плеча"] },
    ]}
  />
);

export const AllCharactersLineup: React.FC = () => {
  const people: [React.ReactNode, number][] = [
    [<Coach key="c" />, -820], [<Manager key="m" />, -660], [<Machine key="ma" />, -480], [<Fish key="f" />, -300],
    [<HeroAcademy key="h" expression="smile" />, -120], [<Ryder key="r" />, 60], [<Sprinter key="s" />, 230],
    [<Fisherman key="fi" />, 390], [<Judge key="j" />, 540], [<Lifeguard key="l" />, 690], [<Starter key="st" />, 840],
  ];
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #2b3a67 0%, #ff9a5a 70%, #ffd29a 100%)" }}>
      <div style={{ position: "absolute", top: 40, width: "100%", textAlign: "center", fontFamily: FONT, color: "#fff", fontSize: 64, fontWeight: 900, textShadow: "0 6px 0 #1b1b25" }}>
        HOLD YOUR BREATH
      </div>
      <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center", fontFamily: FONT, color: "#fff", fontSize: 26 }}>STICKWORLD · весь состав</div>
      <svg width={1920} height={1080} viewBox="-960 -1000 1920 1080" style={{ position: "absolute", inset: 0 }}>
        <rect x={-960} y={-60} width={1920} height={200} fill="#6b5b73" />
        {people.map(([p, x], i) => <g key={i} transform={`translate(${x} -40) scale(0.95)`}>{p}</g>)}
      </svg>
    </AbsoluteFill>
  );
};

export { Person };
