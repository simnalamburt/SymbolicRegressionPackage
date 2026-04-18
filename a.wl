src = "/Users/simnalamburt/personal/SymbolicRegressionPackage/EML_toolkit/EmL_verification/verify_eml_symbolic_chain.wl";
defs = StringRiffle[Take[Import[src, "Lines"], 54], "\n"];
ToExpression[defs];

runCheck[label_, emlExpr_, builtinExpr_, limit_: 20] := Module[{lhs, rhs},
  lhs = TimeConstrained[N[emlExpr, 30], limit, $Aborted];
  rhs = TimeConstrained[N[builtinExpr, 30], limit, $Aborted];
  Print["  ", label, " = ", lhs, "    builtin = ", rhs];
];

printChecks[x_] := (
  Print["x = ", x];
  runCheck["sinhEML(x)", sinhEML[x], Sinh[x]];
  runCheck["tanhEML(x)", tanhEML[x], Tanh[x]];
  runCheck["arcTanEML(x)", arcTanEML[x], ArcTan[x], 60];
  runCheck["arcCosEML(x)", arcCosEML[x], ArcCos[x], 60];
  Print[""];
);

Scan[printChecks, {-1., -0.5}];
