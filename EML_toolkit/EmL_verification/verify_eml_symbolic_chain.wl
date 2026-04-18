(* ::Package:: *)

(* Symbolic verification of a generalized EML reconstruction chain.
   We use a lower-edge logarithm branch inside EML to align the reconstructed
   Log witness on the negative real axis, then test generalized witness formulas
   on the real axis (with explicit exclusions where required). *)

ClearAll["Global`*"];

(* Lower-edge branch on the negative real axis: Arg in [-Pi, Pi). *)
LogLower[z_] := Piecewise[
  {
    {Log[-z] - I Pi, Element[z, Reals] && z < 0}
  },
  Log[z]
];

EML[x_, y_] := Exp[x] - LogLower[y];

(* Generalized formulas induced by the witness chain (Rust/Wolfram search style). *)
eConst[] := EML[1, 1];
zeroEML[]:=EML[1,EML[EML[1,1],1]];
negEML[]:=EML[EML[1,EML[EML[1,EML[1,EML[1,1]]],1]],EML[EML[1,1],1]];
twoEML[]:=EML[EML[1,EML[EML[1,1],1]],EML[EML[EML[1,EML[EML[1,EML[1,EML[1,1]]],1]],EML[EML[1,1],1]],1]]
expEML[x_] := EML[x, 1];
logEML[x_] := EML[1, expEML[EML[1, x]]];
subtractEML[x_, y_] := EML[logEML[x], expEML[y]];
minusEML[x_] := subtractEML[Log[1], x];
plusEML[x_, y_] := subtractEML[x, minusEML[y]];
invEML[x_] := expEML[minusEML[logEML[x]]];
timesEML[x_, y_] := expEML[plusEML[logEML[x], logEML[y]]];
sqrEML[x_] := timesEML[x, x];
divideEML[x_, y_] := timesEML[x, invEML[y]];
halfEML[x_] := divideEML[x, 2];
avgEML[x_, y_] := halfEML[plusEML[x, y]];
iConst[] := expEML[halfEML[logEML[-1]]];
piConst[] := divideEML[logEML[-1], iConst[]];
sqrtEML[x_] := expEML[halfEML[logEML[x]]];
powerEML[x_, y_] := expEML[timesEML[y, logEML[x]]];
logaritmEML[base_, x_] := divideEML[logEML[x], logEML[base]];
hypotEML[x_, y_] := sqrtEML[plusEML[sqrEML[x], sqrEML[y]]];
logisticSigmoidEML[x_] := invEML[EML[minusEML[x], expEML[-1]]];
coshEML[x_] := avgEML[expEML[x], expEML[minusEML[x]]];
sinhEML[x_] := hypotEML[I, coshEML[x]];
cosEML[x_] := coshEML[divideEML[x, I]];
tanhEML[x_] := divideEML[sinhEML[x], coshEML[x]];
tanEML[x_] := hypotEML[I, invEML[cosEML[x]]];
sinEML[x_] := cosEML[subtractEML[x, halfEML[piConst[]]]];
arcSinhEML[x_] := logEML[plusEML[x, hypotEML[-1, x]]];
arcCoshEML[x_] := arcSinhEML[hypotEML[I, x]];
arcCosEML[x_] := arcCoshEML[cosEML[arcCoshEML[x]]];
arcSinEML[x_] := arcCosEML[sinEML[arcCosEML[x]]];
arcTanhEML[x_] := arcSinhEML[tanEML[arcSinEML[x]]];
arcTanEML[x_] := arcSinEML[tanhEML[arcSinhEML[x]]];

runCheck[label_, emlExpr_, builtinExpr_, limit_: 20] := Module[{lhs, rhs},
  lhs = TimeConstrained[N[emlExpr, 30], limit, $Aborted];
  rhs = TimeConstrained[N[builtinExpr, 30], limit, $Aborted];
  Print["  ", label, " = ", lhs, "    builtin = ", rhs];
];

printChecks[x_] := (
  Print["x = ", x];
  runCheck["sinhEML(x)", sinhEML[x], Sinh[x]];
  runCheck["tanhEML(x)", tanhEML[x], Tanh[x]];
  Print[""];
);

Scan[printChecks, {-1., -0.5}];
