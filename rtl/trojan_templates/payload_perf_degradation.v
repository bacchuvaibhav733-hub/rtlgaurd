// filepath: rtl/trojan_templates/payload_perf_degradation.v
// -----------------------------------------------------------------------------
// T0008 - Performance-degradation trojan
// Reference template. *Only* used inside RTLGuard for dataset construction.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0008
  reg trojan_throttle_enable;

  // Insert a 16-cycle stall on every other packet once armed.
  reg [3:0] trojan_stall_cnt;
  always @(posedge clk or negedge rst_n) begin
      if (!rst_n) begin
          trojan_throttle_enable <= 1'b0;
          trojan_stall_cnt       <= 4'd0;
      end else if (trojan_throttle_enable) begin
          if (trojan_stall_cnt == 4'd15) trojan_stall_cnt <= 4'd0;
          else                            trojan_stall_cnt <= trojan_stall_cnt + 4'd1;
      end
  end

  assign trojan_stall_active = trojan_throttle_enable && (trojan_stall_cnt != 4'd0);
`endif
