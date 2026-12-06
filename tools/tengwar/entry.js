var modes={"general-use":require("./general-use"),"classical":require("./classical"),"beleriand":require("./beleriand")};
var font=require("./alcarin");
window.AtlasTengwar={transcrever:function(texto,modo,opcoes){var m=modes[modo];var o=m.makeOptions(opcoes||{});o.font=font;return m.transcribe(texto,o)}};
