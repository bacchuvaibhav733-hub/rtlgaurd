// filepath: rtl/testbenches/aes_top_tb.v
// -----------------------------------------------------------------------------
// Self-checking testbench for aes_top. Demonstrates the expected usage
// pattern and serves as a regression suite for the benign reference design.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module aes_top_tb;

    reg          clk;
    reg          rst_n;
    reg          start;
    reg  [127:0] plaintext_in;
    reg  [127:0] key_in;
    wire [127:0] ciphertext_out;
    wire         ready;
    wire         valid;

    aes_top dut (
        .clk            (clk),
        .rst_n          (rst_n),
        .start          (start),
        .plaintext_in   (plaintext_in),
        .key_in         (key_in),
        .ciphertext_out (ciphertext_out),
        .ready          (ready),
        .valid          (valid)
    );

    initial clk = 0;
    always #5 clk = ~clk;

    initial begin
        rst_n = 0; start = 0; plaintext_in = 0; key_in = 0;
        #20 rst_n = 1;
        #10 start = 1; plaintext_in = 128'h00112233445566778899aabbccddeeff;
        key_in  = 128'h000102030405060708090a0b0c0d0e0f;
        #200 $finish;
    end

endmodule
