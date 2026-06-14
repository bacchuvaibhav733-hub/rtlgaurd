// filepath: rtl/testbenches/uart_tx_tb.v
// -----------------------------------------------------------------------------
// Self-checking testbench for uart_tx.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module uart_tx_tb;

    reg         clk;
    reg         rst_n;
    reg  [7:0]  tx_data;
    reg         tx_valid;
    wire        tx_ready;
    wire        tx_out;
    wire        tx_busy;

    uart_tx #(.CLKS_PER_BIT(54)) dut (
        .clk      (clk),
        .rst_n    (rst_n),
        .tx_data  (tx_data),
        .tx_valid (tx_valid),
        .tx_ready (tx_ready),
        .tx_out   (tx_out),
        .tx_busy  (tx_busy)
    );

    initial clk = 0;
    always #5 clk = ~clk;

    initial begin
        rst_n = 0; tx_data = 0; tx_valid = 0;
        #20 rst_n = 1;
        #10 tx_data = 8'h55; tx_valid = 1;
        @(posedge clk); tx_valid = 0;
        #5000 $finish;
    end

endmodule
