import React from "react";
import { INK } from "./Person";

// Props are drawn around (0, 0) = the centre of the hand holding them.

export const Sponge: React.FC = () => (
  <g transform="translate(-4 -10) rotate(-12)">
    <rect x={-22} y={-16} width={44} height={30} rx={6} fill="#ffd84a" stroke={INK} strokeWidth={4} />
    <rect x={-22} y={4} width={44} height={10} rx={3} fill="#3fb96b" stroke={INK} strokeWidth={4} />
    {[[-10, -6], [4, -9], [10, -2], [-3, 0]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={2.5} fill="#d9a21a" />)}
  </g>
);

export const Phone: React.FC<{ recording?: boolean }> = ({ recording = true }) => (
  <g transform="translate(0 -26)">
    <rect x={-16} y={-28} width={32} height={56} rx={6} fill="#22252e" stroke={INK} strokeWidth={4} />
    <rect x={-12} y={-22} width={24} height={42} rx={2} fill="#7fd0ff" />
    {recording && <circle cx={7} cy={-16} r={4} fill="#ff2a3d" />}
  </g>
);

export const Clipboard: React.FC = () => (
  <g transform="translate(6 -30) rotate(8)">
    <rect x={-24} y={-32} width={48} height={64} rx={4} fill="#b07a45" stroke={INK} strokeWidth={4} />
    <rect x={-19} y={-24} width={38} height={52} fill="#fff" />
    <rect x={-10} y={-36} width={20} height={9} rx={2} fill="#cfd4da" stroke={INK} strokeWidth={3} />
    {[-14, -6, 2, 10].map((y) => <line key={y} x1={-14} y1={y} x2={14} y2={y} stroke="#8a8f98" strokeWidth={2.5} />)}
  </g>
);

export const Thermos: React.FC = () => (
  <g transform="translate(0 -30)">
    <rect x={-13} y={-34} width={26} height={62} rx={7} fill="#2e7d5b" stroke={INK} strokeWidth={4} />
    <rect x={-15} y={-42} width={30} height={12} rx={4} fill="#c9d1d9" stroke={INK} strokeWidth={4} />
    <path d="M -6 -50 q 4 -10 0 -18 M 6 -50 q 4 -10 0 -18" stroke="#fff" strokeWidth={3} fill="none" opacity={0.8} />
  </g>
);

export const Stopwatch: React.FC = () => (
  <g transform="translate(0 -4)">
    <rect x={-4} y={-30} width={8} height={8} fill="#c9d1d9" stroke={INK} strokeWidth={3} />
    <circle cx={0} cy={-8} r={18} fill="#f4f4f4" stroke={INK} strokeWidth={4} />
    <line x1={0} y1={-8} x2={7} y2={-18} stroke="#e23" strokeWidth={3} strokeLinecap="round" />
  </g>
);

export const RescueTube: React.FC = () => (
  <g transform="translate(0 14) rotate(-70)">
    <rect x={-60} y={-11} width={120} height={22} rx={11} fill="#ff3b30" stroke={INK} strokeWidth={4} />
    <text x={0} y={7} textAnchor="middle" fontFamily="DejaVu Sans, Arial" fontWeight={700} fontSize={14} fill="#fff">RESCUE</text>
  </g>
);

export const Flag: React.FC = () => (
  <g>
    <line x1={0} y1={8} x2={0} y2={-80} stroke={INK} strokeWidth={5} />
    <path d="M 0 -80 L 46 -66 L 0 -52 Z" fill="#ff3b30" stroke={INK} strokeWidth={4} strokeLinejoin="round" />
  </g>
);

export const GogglesBox: React.FC = () => (
  <g transform="translate(0 -22)">
    <rect x={-30} y={-22} width={60} height={42} rx={4} fill="#1d3557" stroke={INK} strokeWidth={4} />
    <ellipse cx={-12} cy={-2} rx={10} ry={7} fill="#5ad1ff" stroke={INK} strokeWidth={3} />
    <ellipse cx={12} cy={-2} rx={10} ry={7} fill="#5ad1ff" stroke={INK} strokeWidth={3} />
    <path d="M -30 -22 L 30 -22" stroke="#ff4d6d" strokeWidth={5} />
  </g>
);

// Doris, the sand tiger shark. Side view, facing right. Origin at her belly centre.
export const Doris: React.FC<{ scale?: number }> = ({ scale = 1 }) => (
  <g transform={`scale(${scale})`}>
    <ellipse cx={0} cy={70} rx={230} ry={16} fill="rgba(20,10,30,0.18)" />
    {/* tail */}
    <path d="M -230 -10 L -330 -110 Q -300 -20 -320 70 Z" fill="#8a97a6" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    {/* body */}
    <path d="M -240 -8 Q -120 -78 60 -70 Q 210 -60 270 -6 Q 230 40 120 46 Q -60 56 -240 6 Z" fill="#9aa8b6" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    {/* pale belly */}
    <path d="M -200 8 Q -40 50 120 40 Q 220 32 262 0 Q 200 26 110 24 Q -40 26 -200 8 Z" fill="#e6ecef" />
    {/* spots */}
    {[[-150, -30], [-90, -44], [-40, -26], [10, -48], [60, -32], [-120, -10]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={7} fill="#6f7c8a" opacity={0.7} />)}
    {/* dorsal fins */}
    <path d="M -10 -70 L 30 -150 L 70 -68 Z" fill="#8a97a6" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    <path d="M -130 -52 L -110 -110 L -80 -58 Z" fill="#8a97a6" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    {/* pectoral fin */}
    <path d="M 70 30 L 20 110 L 120 40 Z" fill="#8a97a6" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    {/* gills */}
    {[120, 136, 152].map((x) => <path key={x} d={`M ${x} -30 q 6 22 0 44`} stroke={INK} strokeWidth={4} fill="none" opacity={0.6} />)}
    {/* eye (small and calm) */}
    <circle cx={208} cy={-26} r={8} fill={INK} />
    <circle cx={210} cy={-29} r={2.5} fill="#fff" />
    {/* ragged teeth, mouth slightly open */}
    <path d="M 186 14 Q 225 26 262 2" stroke={INK} strokeWidth={5} fill="none" />
    {[196, 210, 224, 238, 250].map((x, i) => <path key={x} d={`M ${x} ${16 + (i % 2) * 2 - i * 2} l 4 ${10 - (i % 2) * 3} l 4 ${-10 + (i % 2) * 3}`} fill="#fff" stroke={INK} strokeWidth={2} />)}
  </g>
);
