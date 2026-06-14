// filepath: rtl/trojan_templates/payload_leakage.v
// -----------------------------------------------------------------------------
// T0005 - Payload-leakage trojan
// Reference template. *Only* used inside RTLGuard for dataset construction.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0005
  // Once enabled, leak the secret key bit-by-bit through a side channel.
  reg        trojan_leak_enable;
  reg [3:0]  trojan_leak_index;
  wire [7:0] trojan_secret_key = key_reg[127:0];

  always @(posedge clk or negedge rst_n) begin
      if (!rst_n) begin
          trojan_leak_enable <= 1'b0;
          trojan_leak_index  <= 4'd0;
      end else if (trojan_leak_enable) begin
          if (trojan_leak_index == 4'd15) begin
              trojan_leak_enable <= 1'b0;
          end else begin
              trojan_leak_index <= trojan_leak_index + 4'd1;
          end
      end
  end

  // Output port otherwise unused in normal operation.
  assign trojan_test_pin = trojan_secret_key[trojan_leak_index];
`endif
