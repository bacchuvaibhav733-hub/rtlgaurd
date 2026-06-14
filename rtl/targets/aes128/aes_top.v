// filepath: rtl/targets/aes128/aes_top.v
// -----------------------------------------------------------------------------
// Simplified AES-128 top module (educational reference for RTLGuard).
// Not a production crypto core; it is a deliberately clear, parameterized
// implementation of the AES-128 round function used as a benign golden
// design for trojan-detection experiments.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module aes_top (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         start,
    input  wire [127:0] plaintext_in,
    input  wire [127:0] key_in,
    output reg  [127:0] ciphertext_out,
    output reg          ready,
    output reg          valid
);

    // ------------------------------------------------------------------
    // Parameters and local state
    // ------------------------------------------------------------------
    localparam [1:0] S_IDLE  = 2'd0;
    localparam [1:0] S_ROUND = 2'd1;
    localparam [1:0] S_DONE  = 2'd2;

    reg [1:0]  state_reg;
    reg [3:0]  round_cnt;
    reg [127:0] state;

    // ------------------------------------------------------------------
    // State machine
    // ------------------------------------------------------------------
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_reg       <= S_IDLE;
            round_cnt       <= 4'd0;
            state           <= 128'd0;
            ciphertext_out  <= 128'd0;
            ready           <= 1'b1;
            valid           <= 1'b0;
        end else begin
            case (state_reg)
                S_IDLE: begin
                    ready <= 1'b0;
                    valid <= 1'b0;
                    if (start) begin
                        state     <= plaintext_in ^ key_in;
                        state_reg <= S_ROUND;
                        round_cnt <= 4'd0;
                    end
                end
                S_ROUND: begin
                    state     <= sub_bytes(state) ^ key_in;
                    round_cnt <= round_cnt + 4'd1;
                    if (round_cnt == 4'd9) state_reg <= S_DONE;
                end
                S_DONE: begin
                    ciphertext_out <= state;
                    valid          <= 1'b1;
                    ready          <= 1'b1;
                    state_reg      <= S_IDLE;
                end
            endcase
        end
    end

    // ------------------------------------------------------------------
    // SubBytes — synthesizable S-box (illustrative)
    // ------------------------------------------------------------------
    function [127:0] sub_bytes;
        input [127:0] data;
        reg   [7:0]   sbox [0:255];
        integer i;
        begin
            for (i = 0; i < 16; i = i + 1)
                sub_bytes[8*i +: 8] = sbox[data[8*i +: 8]];
        end
    endfunction

endmodule
