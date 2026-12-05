import type { Look } from "./toon";

export const TOM: Look = { shirt: "#d9c9a4", vest: "#6b4a2c", lace: true, shirt2: "#b89a62", rope: true, patch: "#8a6a3a", collar: "#d9c9a4", pants: "#5a4a36", hair: "#6b4426", hairStyle: "messy", hat: "cap", hatColor: "#9c3a2a", hatBand: "#3a2a1c" };
export const OLD_TOM: Look = { ...TOM, hair: "#9a968e", beard: "#8f8b84", hatColor: "#7a3a2a" };
export const MOM: Look = { shirt: "#6f7f52", apron: "#e8dcc0", hat: "coif", hatColor: "#b5583e", hair: "#5a3a22", pants: "#4a3c2e", shirt2: "#4a3220", collar: "#efe6d2" };
export const DAD: Look = { shirt: "#8a7a5a", vest: "#4e5a3a", shirt2: "#3a2a1c", pants: "#4a3c2e", hair: "#4a3020", beard: "#4a3020", hat: "felt", hatColor: "#5a4630", collar: "#c9b99a", buttons: true };
export const SIS: Look = { shirt: "#c9a46a", apron: "#efe6d2", hair: "#7a4a26", hairStyle: "long", shirt2: "#7a4a26", collar: "#efe6d2" };
export const SIS2: Look = { shirt: "#a86a7a", hair: "#a8642e", hairStyle: "long", shirt2: "#5a3a2a", collar: "#efe6d2" };
export const BRO1: Look = { shirt: "#7a8a5a", hair: "#5a3a22", hairStyle: "messy", shirt2: "#4a3a2a", rope: true, patch: "#5a6a3a" };
export const BRO2: Look = { shirt: "#8a6a4a", hair: "#3a2a1a", hairStyle: "messy", hat: "hood", hatColor: "#6a5a42", shirt2: "#3a2a1a" };
export const BRO3: Look = { shirt: "#6a7a8a", hair: "#8a5a2e", hairStyle: "messy", shirt2: "#3a3a3a", rope: true };
export const BARBER: Look = { shirt: "#e8e0d0", apron: "#ffffff", hair: "#2a2020", mustache: "#2a2020", hat: "felt", hatColor: "#2f3a4a", pants: "#2f2a28", shirt2: "#2a2020" };
export const PRIEST: Look = { shirt: "#2a2a30", hair: "#6a5a4a", hairStyle: "bald", collar: "#f4f0e8", shirt2: "#8a6a2a", pants: "#2a2a30" };
export const MUSIC: Look = { shirt: "#b8443a", vest: "#2f4a3a", shirt2: "#2a1e14", hair: "#2a1e14", hat: "felt", hatColor: "#3a5a3a", mustache: "#2a1e14", buttons: true };
export const VILL: Look[] = [
  { shirt: "#c88a4a", apron: "#f0e6d0", hat: "coif", hatColor: "#e8dcc8", hair: "#3a2a1a", shirt2: "#5a3a22" },
  { shirt: "#5a7a9a", vest: "#7a5a3a", hair: "#8a5a2e", hat: "straw", hatColor: "#d8b860", shirt2: "#3a2a1a" },
  { shirt: "#9a5a7a", apron: "#e8dcc0", hat: "coif", hatColor: "#4a6a8a", hair: "#6a3a22", shirt2: "#3a2a1a" },
  { shirt: "#8a8a5a", hair: "#2a1e14", beard: "#2a1e14", hat: "hood", hatColor: "#7a3a2a", shirt2: "#3a2a1a" },
  { shirt: "#a8a090", vest: "#5a4a6a", hair: "#c8a060", hairStyle: "long", shirt2: "#4a3a2a" },
  { shirt: "#6a9a7a", hair: "#4a2a1a", hairStyle: "messy", hat: "felt", hatColor: "#8a6a3a", shirt2: "#3a2a1a", buttons: true },
];
