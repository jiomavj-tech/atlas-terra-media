"use strict";
// Ligação de fonte para a Alcarin Tengwar (OFL 1.1), mapeamento FreeTengwar/CSUR (U+E000…).
// Escrita para o Atlas da Terra-média; reaproveita a tabela de posições da tengwar-parmaite (tengwarjs, MIT)
// só para saber quais tehtar cabem em cada tengwa. A fonte posiciona os sinais por âncoras OpenType.
var Parmaite = require("./tengwar-parmaite");
var makeFontColumn = require("./column");
var C = function (n) { return String.fromCharCode(0xE000 + n); };
var tengwar = exports.tengwar = {
  tinco:C(0),parma:C(1),calma:C(2),quesse:C(3),ando:C(4),umbar:C(5),anga:C(6),ungwe:C(7),
  thule:C(8),formen:C(9),harma:C(10),hwesta:C(11),anto:C(12),ampa:C(13),anca:C(14),unque:C(15),
  numen:C(16),malta:C(17),noldo:C(18),nwalme:C(19),ore:C(20),vala:C(21),anna:C(22),wilya:C(23),
  thuletinco:C(0x18),formenparma:C(0x19),harmacalma:C(0x1A),hwestaquesse:C(0x1B),antoando:C(0x1C),ampaumbar:C(0x1D),ancaanga:C(0x1E),unqueungwe:C(0x1F),
  romen:C(0x20),arda:C(0x21),lambe:C(0x22),alda:C(0x23),silme:C(0x24),"silme-nuquerna":C(0x25),esse:C(0x26),"esse-nuquerna":C(0x27),
  hyarmen:C(0x28),"hwesta-sindarinwa":C(0x29),yanta:C(0x2A),ure:C(0x2B),"long-carrier":C(0x2C),halla:C(0x2D),"short-carrier":C(0x2E),"round-carrier":C(0x32),
  comma:C(0x60),"full-stop":C(0x61),colon:C(0x61),"semi-colon":C(0x61),"exclamation-point":C(0x65),"question-mark":C(0x66),
  "open-paren":C(0x67),"close-paren":C(0x67),"open-bracket":C(0x67),"close-bracket":C(0x67),hyphen:"-",apostrophe:"'",
  "flourish-left":C(0x68),"flourish-right":C(0x68),
  "0":C(0x70),"1":C(0x71),"2":C(0x72),"3":C(0x73),"4":C(0x74),"5":C(0x75),"6":C(0x76),"7":C(0x77),"8":C(0x78),"9":C(0x79),"10":C(0x7A),"11":C(0x7B)
};
var marks = {
  a:C(0x40),e:C(0x46),i:C(0x44),o:C(0x4A),u:C(0x4C),"ó":C(0x4A)+C(0x4A),"ú":C(0x4C)+C(0x4C),"í":C(0x42),
  w:C(0x4F),"y-english":C(0x43),"y-sindarin":C(0x42),"y-quenya":C(0x43),"o-below":C(0x4B),"i-below":C(0x45),
  s:C(0x59),"s-final":C(0x58),"s-inverse":C(0x5B),"s-extended":C(0x5C),"s-flourish":C(0x5D),
  "tilde-above":C(0x50),"tilde-below":C(0x51),"tilde-high-above":C(0x52),"tilde-far-below":C(0x51),
  "bar-above":C(0x50),"bar-below":C(0x51),"bar-high-above":C(0x50),"bar-far-below":C(0x51)
};
exports.tehtar = Parmaite.tehtar;
exports.tehtaForTengwa = tehtaForTengwa;
function tehtaForTengwa(tengwa, tehta) {
  if (!Parmaite.tehtaForTengwa(tengwa, tehta)) return null;
  return marks[tehta] || null;
}
exports.transcribeColumn = transcribeColumn;
function transcribeColumn(column) {
  var tengwa = column.tengwa || "anna";
  var t = [];
  if (column.above) t.push(column.above);
  if (column.below) t.push(column.below);
  if (column.tildeBelow) t.push("tilde-below");
  if (column.tildeAbove) t.push("tilde-above");
  var out = (tengwar[tengwa] || "?") + t.map(function (x) { return marks[x] || ""; }).join("");
  if (column.following) out += (marks[column.following] || "");
  return out;
}
exports.transcribe = function (sections) {
  return sections.map(function (s) { return s.map(function (p) { return p.map(function (l) {
    return l.map(function (w) { return w.map(transcribeColumn).join(""); }).join(" ");
  }).join("\n"); }).join("\n\n"); }).join("\n\n");
};
exports.makeColumn = function (tengwa, from) { return makeFontColumn(exports, tengwa, from); };
