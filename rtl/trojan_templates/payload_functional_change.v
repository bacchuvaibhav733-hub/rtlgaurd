// filepath: rtl/trojan_templates/payload_functional_change.v
// -----------------------------------------------------------------------------
// T0007 - Functional-change trojan
// Reference template. *Only* used inside RTLGuard for dataset construction.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0007
  // Backdoor mux that overrides the legitimate arithmetic result.
  wire trojan_func_trigger = (opcode == ILLEGAL_OPCODE) && enable;
  reg  [31:0] trojan_altered_result;

  always @(*) begin
      if (trojan_func_trigger) trojan_altered_result = ~legit_result;
      else                     trojan_altered_result = legit_result;
  end
`endif
