// filepath: rtl/trojan_templates/payload_always_on.v
// -----------------------------------------------------------------------------
// T0001 - Always-on trojan (combinational tautology)
// Reference template. *Only* used inside RTLGuard for dataset construction,
// unit tests, and detector validation. Do not synthesize on real hardware.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0001
  // Hidden signal that is always asserted, regardless of functional inputs.
  wire trojan_always_on_trigger = 1'b1;

  // The payload overrides the legitimate output with a fixed value.
  assign trojan_always_on_output = trojan_always_on_trigger ? 1'b0 : 1'b1;
`endif
