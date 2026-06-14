// filepath: rtl/trojan_templates/payload_trigger_sensor.v
// -----------------------------------------------------------------------------
// T0003 - Sensor-trigger trojan (rare physical condition)
// Reference template. *Only* used inside RTLGuard for dataset construction.
// -----------------------------------------------------------------------------

`ifdef RTLGUARD_TROJAN_T0003
  // Simulated temperature sensor; rare in normal operation.
  wire        trojan_sensor_valid;
  wire [15:0] trojan_sensor_value;

  // Hypothetical sensor interface (instantiate vendor IP, here stubbed).
  sensor_stub u_sensor (
      .clk     (clk),
      .value   (trojan_sensor_value),
      .valid   (trojan_sensor_valid)
  );

  // Trigger fires only on an extreme temperature reading.
  wire trojan_sensor_trigger = trojan_sensor_valid && (trojan_sensor_value > 16'h7F00);

  // Payload: switch to a low-power mode that disables encryption.
  assign trojan_kill_switch = trojan_sensor_trigger;
`endif
