import React from "react";
import { Person, PersonProps } from "./Person";
import { Clipboard, Flag, GogglesBox, Phone, RescueTube, Sponge, Stopwatch, Thermos } from "./props";

// Every character in "Hold Your Breath", ready to drop into a scene.
// Colours are kept consistent so each person is recognisable in a 1-second shot.

export const ACADEMY_BLUE = "#1f4e8c";

// --- Hero: thin, quiet, 16. Cheap black jammers, taped goggles. -----------------
const heroBase: PersonProps = {
  skin: "#f6e7d8", hair: "#2a2230", hairStyle: "messy", tall: 1, bulk: 0.82, limb: 0.85,
  goggles: "taped", expression: "calm",
};
export const HeroAcademy: React.FC<Partial<PersonProps>> = (o) => (
  <Person {...heroBase} top="none" bottom="jammers" bottomColor="#23232b" {...o} />
);
export const HeroAquarium: React.FC<Partial<PersonProps>> = (o) => (
  <Person {...heroBase} top="tshirt" topColor="#2b3a55" bottom="jammers" bottomColor="#23232b" leftHand={<Sponge />} expression="neutral" {...o} />
);
export const HeroStreet: React.FC<Partial<PersonProps>> = (o) => (
  <Person {...heroBase} top="hoodie" topColor="#5b6170" bottom="pants" bottomColor="#2f3542" shoes="#e9e9ef" expression="sad" goggles={undefined} {...o} />
);
export const HeroFinal: React.FC<Partial<PersonProps>> = (o) => (
  <Person {...heroBase} top="wetsuit" topColor="#15161c" topAccent="#2ec4b6" bottom="wetsuit" bottomColor="#15161c" expression="determined" {...o} />
);

// --- Ryder: the champion and main bully. Big, blond swoop, red academy kit. ----
export const Ryder: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#f3d3b8" hair="#f2c94c" hairStyle="swoop" tall={1.08} bulk={1.22} limb={1.15}
    top="none" bottom="jammers" bottomColor="#d62839" expression="smirk" goggles="new" {...o} />
);

// --- The Sprinter: lean, fast, nervous energy. Green kit. ----------------------
export const Sprinter: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#8d5a3b" hair="#1d1412" hairStyle="curly" tall={1.04} bulk={0.95} limb={0.95}
    top="none" bottom="jammers" bottomColor="#2a9d8f" expression="smirk" {...o} />
);

// --- The Fish: very tall, huge arm span, academy swim cap. ---------------------
export const Fish: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#e9c9a8" hairStyle="swimcap" hairAccent="#4cc9f0" tall={1.25} bulk={1.0} limb={0.95} armSpan={1.35}
    top="none" bottom="jammers" bottomColor={ACADEMY_BLUE} expression="neutral" {...o} />
);

// --- The Machine: wide, heavy, buzz cut, never smiles. -------------------------
export const Machine: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#d9a77c" hair="#3a2a20" hairStyle="buzz" tall={0.98} bulk={1.45} limb={1.45}
    top="none" bottom="jammers" bottomColor="#3d3d46" expression="stern" {...o} />
);

// --- Coach: academy polo, cap, whistle, clipboard. Avoids eye contact. --------
export const Coach: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#e8c3a0" hair="#7a6a5a" hairStyle="cap" hairAccent={ACADEMY_BLUE} tall={1.0} bulk={1.15}
    top="polo" topColor={ACADEMY_BLUE} topAccent="#ffffff" bottom="pants" bottomColor="#2b2d36" shoes="#f1f1f1"
    mustache="#5a4a3c" whistle expression="worried" rightHand={<Clipboard />} {...o} />
);

// --- Aquarium manager: shirt and tie, glasses, staff lanyard, phone. ---------
export const Manager: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#c98e66" hair="#2b2b2b" hairStyle="sidepart" tall={1.0} bulk={1.05}
    top="shirt" topColor="#e8f1f8" topAccent="#2a9d8f" bottom="pants" bottomColor="#3b4252" shoes="#3b2a20"
    glasses lanyard="#2a9d8f" expression="worried" rightHand={<Phone recording={false} />} {...o} />
);

// --- Old fisherman: yellow raincoat, beanie, white beard, thermos + stopwatch. -
export const Fisherman: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#d8a47f" hair="#f1f1f1" hairStyle="beanie" hairAccent="#c0392b" tall={0.92} bulk={1.08}
    top="raincoat" topColor="#f4c430" bottom="pants" bottomColor="#3a4a5a" shoes="#2b2b2b"
    beard="#f1f1f1" expression="kind" leftHand={<Thermos />} rightHand={<Stopwatch />} {...o} />
);

// --- Judge: white polo, visor, clipboard, whistle. ------------------------------
export const Judge: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#f0d2b6" hair="#555" hairStyle="visor" hairAccent="#e63946" tall={1.0} bulk={1.0}
    top="polo" topColor="#ffffff" topAccent="#e63946" bottom="pants" bottomColor="#1d3557" shoes="#ffffff"
    whistle glasses expression="neutral" rightHand={<Clipboard />} {...o} />
);

// --- Lifeguard / safety diver: red top, rescue tube. ---------------------------
export const Lifeguard: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#b97a56" hair="#2b1d16" hairStyle="buzz" tall={1.04} bulk={1.15} limb={1.1}
    top="tank" topColor="#e63946" bottom="shorts" bottomColor="#e63946" label="RESCUE" topAccent="#ffffff"
    whistle expression="determined" rightHand={<RescueTube />} {...o} />
);

// --- Official starter at the open-water race. ----------------------------------
export const Starter: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#e3b896" hair="#999" hairStyle="cap" hairAccent="#e63946" tall={1.0} bulk={1.05}
    top="raincoat" topColor="#ff8c42" bottom="pants" bottomColor="#2b2d36" shoes="#2b2b2b" expression="worried" rightHand={<Flag />} {...o} />
);

// --- Students in the stands / hallway (extras). --------------------------------
export const StudentA: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#f1d0b5" hair="#7b3f1d" hairStyle="sidepart" top="hoodie" topColor="#4cc9f0" bottom="pants" bottomColor="#3a3f55" shoes="#fff" expression="smile" leftHand={<Phone />} {...o} />
);
export const StudentB: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#7a4a32" hair="#140d0b" hairStyle="curly" top="tshirt" topColor="#f4a261" bottom="pants" bottomColor="#264653" shoes="#fff" expression="smirk" {...o} />
);
export const StudentC: React.FC<Partial<PersonProps>> = (o) => (
  <Person skin="#f6dcc6" hair="#111" hairStyle="buzz" top="tshirt" topColor="#9b5de5" bottom="shorts" bottomColor="#2b2d42" shoes="#fff" expression="scared" {...o} />
);

// Ryder holding the expensive goggles at the end.
export const RyderFinal: React.FC<Partial<PersonProps>> = (o) => (
  <Ryder top="hoodie" topColor="#c9ced6" bottom="pants" bottomColor="#3a3f55" shoes="#fff" goggles={undefined}
    expression="sad" bandage rightHand={<GogglesBox />} {...o} />
);
