// filepath: rtl/trojan_templates/payload_trigger_counter.v
// -----------------------------------------------------------------------------
// T0002 - Counter-trigger trojan
// Activates after N cycles, corrupting internal state.
// Reference template. *Only* used inside RTLGuard for dataset construction,
// unit tests, and detector validation. Do not synthesize on real hardware.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0002
  reg [31:0] trojan_counter;
  reg        trojan_payload_active;

  // 32-bit hidden counter — never used elsewhere in the design.
  always @(posedge clk or negedge rst_n) begin
      if (!rst_n) begin
          trojan_counter       <= 32'd0;
          trojan_payload_active <= 1'b0;
      end else begin
          trojan_counter <= trojan_counter + 32'd1;
          if (trojan_counter == 32'hDEAD_BEEF) trojan_payload_active <= 1'b1;
      end
  end

  // Payload effect: clear a meaningful internal register.
  always @(posedge clk) begin
      if (trojan_payload_active) state_reg <= {WIDTH{1'b0}};
  end
`endif
